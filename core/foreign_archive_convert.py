"""
core/foreign_archive_convert.py

Read-only support for comic archive formats other than CBZ (a plain
ZIP): CBR (RAR), CBT (tar), CB7 (7-Zip). None of these is ever written
back to in its own format -- each is converted to a real .cbz once, up
front, and every edit from then on happens on that CBZ. See
docs/DEVELOPING.md "Conversion" for the full rationale (RAR5/7z compression
is proprietary/can't be safely round-tripped the way ZIP can; tar
*could* technically be rewritten, but comic readers and ComicInfo.xml
tooling all expect a ZIP-based container regardless, so there's no
reason to special-case it as writable).

Dependencies, per format:
- **CBR** needs the optional `rarfile` package, which itself shells
  out to a real unrar/unar/bsdtar-compatible binary on PATH -- none of
  which ships with this tool. Fails with a clear, actionable error on
  a machine without one, rather than a cryptic traceback.
- **CBT** needs nothing extra -- Python's stdlib `tarfile`.
- **CB7** needs the optional `py7zr` package -- unlike CBR, this is a
  normal pip-installable dependency with no separate binary required.

Originally just core/cbr_convert.py (CBR only); generalized here
2026-09-14 once CBT/CB7 needed the same treatment, since duplicating
the "extract to a temp dir, then zip it up" logic three times wasn't
worth it for what's really one shared shape.

Each format extracts to a temporary directory first (rather than
reading bytes into memory) -- lets zipfile stream straight from disk
via ZipFile.write() instead of holding a whole comic's worth of page
images in memory at once, and gives CBT a clean place to apply
tarfile's own path-traversal protection (see _extract_cbt) uniformly
before anything touches a real path.
"""

from __future__ import annotations

import os
import shutil
import tarfile
import tempfile
import threading
import time
import zipfile
import zlib
from collections import deque
from dataclasses import fields
from typing import Callable, Optional

from core.archive_sniff import (
    CONTAINER_RAR,
    CONTAINER_TAR,
    CONTAINER_UNKNOWN,
    CONTAINER_ZIP,
    EXPECTED_CONTAINER,
    detect_container,
)

from core.cbz_file import (
    IMAGE_EXTENSIONS,
    STORED_EXTENSIONS,
    PageResizer,
    ResizeCancelled,
    ResizeSummary,
    _is_image,
    resize_zip,
)
from core.comicinfo import ComicInfoMetadata, serialize_comicinfo_xml
from core.cover_hash import MATCH_THRESHOLD, cover_hash, similarity
from core.epub_comic import NotAComicEpub, opf_metadata, read_epub_comic
from core.image_resize import ResizeOptions
from core.zip_rewrite import CbzError, NewEntry, write_new_archive

# ".epub": a comic someone made into an EPUB (core/epub_comic.py) -- its pictures become the CBZ's pages;
# an ordinary book EPUB is refused and left alone (user, 2026-12-02).
FOREIGN_ARCHIVE_EXTENSIONS = (".cbr", ".cbt", ".cb7", ".epub")
EPUB_EXTENSION = ".epub"

# STORED_EXTENSIONS (page formats stored, not deflated again) lives in core/cbz_file.py,
# shared with Resize; re-exported here.

_CHUNK = 1024 * 1024
_REPORT_INTERVAL = 0.1  # seconds between progress callbacks


class ForeignArchiveConversionError(Exception):
    """Raised when a CBR/CBT/CB7 file can't be converted -- either the
    archive itself is bad, or a needed optional dependency/binary is
    missing on this machine."""


class ConversionCancelled(ForeignArchiveConversionError):
    """The caller's should_cancel() asked to stop. Nothing is left behind: no
    half-written .cbz (it is only ever written under a temporary name and
    renamed into place once complete and verified) and no extracted files."""


# progress(done_bytes, total_bytes, stage): total_bytes is 0 when the archive's
# size could not be learned up front (show a busy indicator instead of a bar).
ProgressCallback = Callable[[int, int, str], None]


class _Progress:
    """Byte-level progress over the three passes of a conversion (extract,
    pack into the zip, check the result), plus the cancel check. Safe to call
    from the worker thread; callbacks are throttled."""

    STAGES = ("Extracting", "Packing", "Checking")

    def __init__(self, callback: Optional[ProgressCallback], should_cancel: Optional[Callable[[], bool]]):
        self._callback = callback
        self._should_cancel = should_cancel
        self.expected = 0  # uncompressed bytes the archive holds (0: unknown)
        self._last = 0.0
        self._stage = -1

    @property
    def active(self) -> bool:
        return self._callback is not None or self._should_cancel is not None

    def check(self) -> None:
        if self._should_cancel is not None and self._should_cancel():
            raise ConversionCancelled("Conversion cancelled.")

    def report(self, stage: int, done: int, label: str = "") -> None:
        if self._callback is None:
            return
        now = time.monotonic()
        if stage == self._stage and now - self._last < _REPORT_INTERVAL:
            return
        self._stage, self._last = stage, now
        label = label or self.STAGES[stage]
        if self.expected <= 0:
            self._callback(0, 0, label)
            return
        total = len(self.STAGES) * self.expected
        self._callback(stage * self.expected + min(done, self.expected), total, label)


def convert_to_cbz(
    source_path: str,
    output_path: Optional[str] = None,
    progress: Optional[ProgressCallback] = None,
    should_cancel: Optional[Callable[[], bool]] = None,
    resize: Optional[ResizeOptions] = None,
    resize_summary: Optional[ResizeSummary] = None,
) -> str:
    """Converts a comic archive to a .cbz at `output_path` (default: same
    name/location with a .cbz extension) -- the original file is left
    untouched; deleting it afterward (if the caller wants that) is the
    caller's own explicit, separate step, not something this function
    ever does itself. Returns the path written.

    The method comes from what the file really contains
    (core/archive_sniff.py), falling back to the extension only when
    the content isn't recognized: a ".cbr" that's really a ZIP is simply
    copied under the new name, never unpacked and repacked.

    Refuses to overwrite an existing file at `output_path`, and checks
    the written CBZ opens and holds as many page images as were
    extracted -- a caller may delete the original on the strength of
    this function returning normally.

    Raises ForeignArchiveConversionError, with a specific and
    actionable message for each way this can fail, rather than letting
    a raw rarfile/tarfile/py7zr/zipfile exception surface unexplained.

    `progress(done, total, stage)` and `should_cancel()` are optional and meant
    for a worker thread behind a progress dialog: progress is in bytes over
    extract / pack / check, and cancelling raises ConversionCancelled after
    removing every temporary file (the .cbz only appears, whole and verified,
    at the very end). Extracting a CBR with an external RAR tool is one call
    that cannot be interrupted (nor can py7zr's), so a cancel there takes
    effect when the extraction ends; tar stops between files.

    With `resize` (a ResizeOptions) the pages are resized in the SAME pass --
    extract, then each page is resized as it is packed (core/image_resize.py's
    rules, on a thread pool), then one check -- instead of converting and
    rewriting the whole archive a second time. `resize_summary`, when given, is
    filled in with what the resize did.
    """
    report = _Progress(progress, should_cancel)
    ext = os.path.splitext(source_path)[1].lower()
    if ext == EPUB_EXTENSION:
        # A ZIP inside, but never copied as one: its pages are XHTML wrapped around the pictures.
        return _convert_epub(source_path, output_path, report, resize, resize_summary)
    container = detect_container(source_path)
    if container == CONTAINER_UNKNOWN:
        if ext not in FOREIGN_ARCHIVE_EXTENSIONS:
            raise ForeignArchiveConversionError(f"Unsupported archive format: {ext}")
        container = EXPECTED_CONTAINER[ext]

    if output_path is None:
        output_path = os.path.splitext(source_path)[0] + ".cbz"
    if os.path.normcase(os.path.abspath(output_path)) == os.path.normcase(os.path.abspath(source_path)):
        raise ForeignArchiveConversionError(
            "The file is already named .cbz but isn't a ZIP inside -- rename it "
            "to its real format first (see relabel_mislabeled_cbz())."
        )
    if os.path.exists(output_path):
        raise ForeignArchiveConversionError(
            f"{os.path.basename(output_path)} already exists -- not overwriting it."
        )

    if container == CONTAINER_ZIP and resize is not None:
        _resize_copy(source_path, output_path, resize, report, resize_summary)
        return output_path

    if container == CONTAINER_ZIP:
        report.expected = _file_size(source_path)
        _verify_cbz(source_path, None, report, stage=0)
        # Copy to a temp name first: a copy cut short (disk full) must
        # never leave a truncated file under the final .cbz name.
        tmp_copy = output_path + ".tmp_convert"
        try:
            _copy_file(source_path, tmp_copy, report)
            report.check()
            os.replace(tmp_copy, output_path)
        except (OSError, ForeignArchiveConversionError) as exc:
            try:
                os.remove(tmp_copy)
            except OSError:
                pass
            if isinstance(exc, ForeignArchiveConversionError):
                raise
            raise ForeignArchiveConversionError(f"Could not write CBZ file: {exc}") from exc
        return output_path

    tmp_output = output_path + ".tmp_convert"
    # The page count the new CBZ must reach comes from the archive's own member list, not from the
    # extracted folder: two names that differ only in case ("A.jpg", "a.jpg") land on one file on
    # Windows and macOS, and a count taken afterwards would never notice the lost page.
    member_pages = _member_page_count(container, source_path)
    with tempfile.TemporaryDirectory(prefix="cbzredactor_convert_") as tmp_dir:
        # Extracted exactly once, straight to disk; the pages are then
        # streamed from there into the zip (see _write_zip).
        _run_extraction(container, source_path, tmp_dir, report)
        report.check()

        extracted_pages = sum(
            1 for _root, _dirs, files in os.walk(tmp_dir) for name in files if _is_page_name(name)
        )
        if member_pages is not None and member_pages != extracted_pages:
            raise ForeignArchiveConversionError(
                f"Not converted: the archive lists {member_pages} page(s) but only {extracted_pages} could be "
                "unpacked (two pages whose names differ only in capitals, or an unsafe name, overwrite each "
                "other on this system). The original is untouched."
            )

        try:
            summary = _write_zip(tmp_dir, tmp_output, report, resize)
            if resize_summary is not None and summary is not None:
                _copy_summary(summary, resize_summary)
            _verify_cbz(tmp_output, extracted_pages, report)
            report.check()
            os.replace(tmp_output, output_path)
        except (OSError, zipfile.BadZipFile, ForeignArchiveConversionError) as exc:
            try:
                os.remove(tmp_output)
            except OSError:
                pass
            if isinstance(exc, ForeignArchiveConversionError):
                raise
            raise ForeignArchiveConversionError(f"Could not write CBZ file: {exc}") from exc

    return output_path


# ComicInfo's LanguageISO is the two-letter code; calibre's metadata.opf often has the three-letter one.
_LANGUAGE_2 = {"deu": "de", "ger": "de", "eng": "en", "fra": "fr", "fre": "fr", "spa": "es", "ita": "it",
               "nld": "nl", "dut": "nl", "nor": "no", "nob": "no", "swe": "sv", "dan": "da", "fin": "fi",
               "jpn": "ja", "por": "pt", "pol": "pl"}


def _epub_metadata(source_path: str, embedded: dict) -> dict:
    """The EPUB's own metadata, gaps filled from calibre's metadata.opf in the same folder (a calibre
    library keeps one per book: ISBN, the real date, the summary). The EPUB's own fields win: its
    series is the one it was made under."""
    fields_found = dict(embedded)
    sidecar = os.path.join(os.path.dirname(source_path), "metadata.opf")
    try:
        if os.path.isfile(sidecar) and os.path.getsize(sidecar) <= 1024 * 1024:
            with open(sidecar, "rb") as handle:
                for key, value in opf_metadata(handle.read()).items():
                    fields_found.setdefault(key, value)
    except (OSError, NotAComicEpub):
        pass  # a broken sidecar costs only its fields
    if "language_iso" in fields_found:
        fields_found["language_iso"] = _LANGUAGE_2.get(fields_found["language_iso"], fields_found["language_iso"])
    return fields_found


def _convert_epub(source_path: str, output_path: Optional[str], report: "_Progress",
                  resize: Optional[ResizeOptions], resize_summary: Optional[ResizeSummary]) -> str:
    """A comic EPUB to a CBZ: its pictures, in reading order and unchanged, as 001.png, 002.png...,
    and a ComicInfo.xml from its metadata. An ordinary book EPUB is refused (core/epub_comic.py).
    The cover: when the EPUB keeps one apart from the pages and it is page 1 again (calibre does
    this, often at a higher resolution than the pages), it takes page 1's place; any other cover
    goes in front as a page of its own."""
    if output_path is None:
        output_path = os.path.splitext(source_path)[0] + ".cbz"
    if os.path.exists(output_path):
        raise ForeignArchiveConversionError(f"{os.path.basename(output_path)} already exists -- not overwriting it.")
    try:
        comic = read_epub_comic(source_path)
    except NotAComicEpub as exc:
        raise ForeignArchiveConversionError(f"Not converted: {exc} The original is untouched.") from exc
    except (OSError, zipfile.BadZipFile) as exc:
        raise ForeignArchiveConversionError(f"Could not read EPUB file: {_describe(exc)}") from exc

    tmp_output = output_path + ".tmp_convert"
    try:
        with zipfile.ZipFile(source_path) as zf, \
                tempfile.TemporaryDirectory(prefix="cbzredactor_convert_") as tmp_dir:
            pages = list(comic.pages)
            if comic.cover:
                same = similarity(cover_hash(zf.read(comic.cover)), cover_hash(zf.read(pages[0])))
                if same >= MATCH_THRESHOLD:
                    pages[0] = comic.cover
                else:
                    pages.insert(0, comic.cover)
            report.expected = sum(zf.getinfo(name).file_size for name in pages)
            done = 0
            for number, name in enumerate(pages, 1):
                report.check()
                ext = os.path.splitext(name)[1].lower()
                with zf.open(name) as src, open(os.path.join(tmp_dir, f"{number:03d}{ext}"), "wb") as dst:
                    while True:
                        chunk = src.read(_CHUNK)
                        if not chunk:
                            break
                        dst.write(chunk)
                        done += len(chunk)
                        report.report(0, done)
            metadata = _epub_metadata(source_path, comic.metadata)
            if metadata:
                info = ComicInfoMetadata(**metadata)
                with open(os.path.join(tmp_dir, "ComicInfo.xml"), "wb") as handle:
                    handle.write(serialize_comicinfo_xml(info))
            summary = _write_zip(tmp_dir, tmp_output, report, resize)
            if resize_summary is not None and summary is not None:
                _copy_summary(summary, resize_summary)
            _verify_cbz(tmp_output, len(pages), report)
            report.check()
            os.replace(tmp_output, output_path)
    except (OSError, zipfile.BadZipFile, ForeignArchiveConversionError) as exc:
        _remove_quietly(tmp_output)
        if isinstance(exc, ForeignArchiveConversionError):
            raise
        raise ForeignArchiveConversionError(f"Could not write CBZ file: {exc}") from exc
    return output_path


def _copy_summary(source: ResizeSummary, target: ResizeSummary) -> None:
    for f in fields(ResizeSummary):
        setattr(target, f.name, getattr(source, f.name))


def _resize_copy(source_path: str, output_path: str, resize: ResizeOptions, report: "_Progress",
                 resize_summary: Optional[ResizeSummary]) -> None:
    """A mislabeled .cbz (already a ZIP) that is also to be resized: one rewrite of the
    source into the new file, never a copy followed by a rewrite."""
    report.expected = _file_size(source_path)
    _verify_cbz(source_path, None, report, stage=0)
    with zipfile.ZipFile(source_path) as zf:
        expected_pages = sum(1 for n in zf.namelist() if _is_page_name(n))
    tmp_output = output_path + ".tmp_convert"

    def on_entry(done: int, total: int) -> None:
        report.report(1, int(report.expected * done / max(total, 1)), "Resizing")

    try:
        summary = resize_zip(
            source_path, tmp_output, resize, progress=on_entry,
            should_cancel=lambda: report._should_cancel is not None and report._should_cancel(),
            temp_suffix=".tmp_resize", error_prefix="Could not write CBZ file",
        )
        _verify_cbz(tmp_output, expected_pages, report)
        report.check()
        os.replace(tmp_output, output_path)
    except ResizeCancelled as exc:
        _remove_quietly(tmp_output)
        raise ConversionCancelled("Conversion cancelled.") from exc
    except (OSError, zipfile.BadZipFile, CbzError, ForeignArchiveConversionError) as exc:
        _remove_quietly(tmp_output)
        if isinstance(exc, ForeignArchiveConversionError):
            raise
        raise ForeignArchiveConversionError(f"Could not write CBZ file: {exc}") from exc
    if resize_summary is not None:
        _copy_summary(summary, resize_summary)


def _remove_quietly(path: str) -> None:
    try:
        os.remove(path)
    except OSError:
        pass


def _file_size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def _copy_file(source: str, target: str, report: "_Progress") -> None:
    """shutil.copy2() in chunks, so progress and Cancel work on a big file."""
    with open(source, "rb") as src, open(target, "wb") as dst:
        done = 0
        while True:
            report.check()
            chunk = src.read(_CHUNK)
            if not chunk:
                break
            dst.write(chunk)
            done += len(chunk)
            report.report(1, done, "Copying")
    shutil.copystat(source, target)


def _write_zip(
    tmp_dir: str, tmp_output: str, report: "_Progress", resize: Optional[ResizeOptions] = None
) -> Optional[ResizeSummary]:
    """Packs everything under `tmp_dir` into a new zip, streaming each file in
    chunks (never a whole page in memory) and storing already-compressed page
    images instead of deflating them again.

    With `resize`, each page image is resized on its way in (a bounded window of
    pages in flight on a thread pool, written in order) and the ResizeSummary is
    returned; everything else is packed as it is."""
    files: list[tuple[str, str]] = []
    for root, _dirs, names in os.walk(tmp_dir):
        for name in names:
            full_path = os.path.join(root, name)
            files.append((full_path, os.path.relpath(full_path, tmp_dir).replace(os.sep, "/")))
    # os.walk order is filesystem order (unsorted on Linux): sort so the pages
    # land in the zip in name order, whatever the platform.
    files.sort(key=lambda item: item[1])

    resizer = (
        PageResizer(resize, [arc for _full, arc in files if _is_image(arc)]) if resize is not None else None
    )
    pending: deque = deque()  # (arcname, finish, source size) of pages being resized, oldest first
    # Progress is source bytes: a passed-through file counts what was written, a
    # resized page its source size (its new bytes are taken back out).
    resized = {"in": 0, "out": 0}

    def compress_for(arcname: str) -> int:
        return (
            zipfile.ZIP_STORED if os.path.splitext(arcname)[1].lower() in STORED_EXTENSIONS
            else zipfile.ZIP_DEFLATED
        )

    # The current time stamps every entry (date_time None): a source archive's
    # entries can predate 1980, which ZIP can't hold (tar often defaults to the
    # epoch), and per-page timestamps aren't meaningful for a comic anyway.
    def finish_resized() -> NewEntry:
        arcname, finish, size = pending.popleft()
        new_name, data, compress_type = finish()
        name = new_name or arcname
        resized["in"] += size
        resized["out"] += len(data)
        return NewEntry(name, data, compress_type if compress_type is not None else compress_for(name))

    def entries():
        for full_path, arcname in files:
            report.check()
            size = os.path.getsize(full_path)
            if resizer is not None and _is_image(arcname):
                with open(full_path, "rb") as src:
                    original = src.read()
                pending.append((arcname, resizer.submit(arcname, original), size))
                while len(pending) >= resizer.window:
                    yield finish_resized()
                    report.check()
                continue
            yield NewEntry(arcname, compress_type=compress_for(arcname), source_path=full_path)
            if resizer is not None:
                resizer.passed_through(size)
        while pending:
            report.check()
            yield finish_resized()

    def progress(written: int, _total: int) -> None:
        report.report(1, written - resized["out"] + resized["in"], "Resizing" if resized["in"] else "")

    try:
        # redactor_common's write_new_archive: the one zip writer (streams each
        # file in chunks; cancel is report.check(), raised from entries()).
        write_new_archive(tmp_output, entries(), byte_progress=progress)
    finally:
        if resizer is not None:
            resizer.close()
    return resizer.summary if resizer is not None else None


def relabel_mislabeled_cbz(path: str) -> str:
    """A ".cbz" that's really a RAR/7z/tar: renames it to the extension
    its content actually is ("book.cbz" -> "book.cbr"), so it can then be
    converted normally to a real "book.cbz". Returns the new path.
    Raises ForeignArchiveConversionError if the content is unrecognized
    or the new name is taken."""
    container = detect_container(path)
    new_ext = {v: k for k, v in EXPECTED_CONTAINER.items()}.get(container)
    if container in (CONTAINER_ZIP, CONTAINER_UNKNOWN) or new_ext is None:
        raise ForeignArchiveConversionError("Can't tell what format this file really is.")
    new_path = os.path.splitext(path)[0] + new_ext
    if os.path.exists(new_path):
        raise ForeignArchiveConversionError(
            f"{os.path.basename(new_path)} already exists -- can't rename the mislabeled file to it."
        )
    try:
        os.rename(path, new_path)
    except OSError as exc:
        raise ForeignArchiveConversionError(f"Could not rename mislabeled file: {exc}") from exc
    return new_path


def _is_page_name(name: str) -> bool:
    return os.path.splitext(name)[1].lower() in IMAGE_EXTENSIONS


def _verify_cbz(
    path: str, expected_pages: Optional[int], report: Optional["_Progress"] = None, stage: int = 2
) -> None:
    """The ZIP at `path` opens, its entries pass CRC checks, and (when
    `expected_pages` is given) it holds exactly that many page images."""
    try:
        with zipfile.ZipFile(path, "r") as zf:
            bad = None
            done = 0
            for info in zf.infolist():
                if report is not None:
                    report.check()
                try:
                    with zf.open(info) as member:
                        while True:
                            chunk = member.read(_CHUNK)
                            if not chunk:
                                break
                            done += len(chunk)
                            if report is not None:
                                report.report(stage, done, "Checking")
                except zipfile.BadZipFile:
                    bad = info.filename
                    break
            pages = sum(1 for n in zf.namelist() if _is_page_name(n))
    except (zipfile.BadZipFile, OSError, zlib.error) as exc:
        raise ForeignArchiveConversionError(f"Converted CBZ failed its check: {exc}") from exc
    if bad is not None:
        raise ForeignArchiveConversionError(f"Converted CBZ failed its check: corrupt entry {bad}")
    if expected_pages is not None and pages != expected_pages:
        raise ForeignArchiveConversionError(
            f"Converted CBZ failed its check: {pages} page(s) written, {expected_pages} extracted"
        )


def _escapes_folder(name: str) -> bool:
    parts = name.replace("\\", "/").split("/")
    return name.startswith(("/", "\\")) or ".." in parts or (len(name) > 1 and name[1] == ":")


def _member_page_count(container: str, path: str) -> Optional[int]:
    """Page images the archive itself lists (files only), or None when the list cannot be read here
    (the extraction then reports the real problem)."""
    try:
        if container == CONTAINER_RAR:
            import rarfile

            with rarfile.RarFile(path) as rf:
                return sum(1 for i in rf.infolist() if not i.is_dir() and _is_page_name(i.filename))
        if container == CONTAINER_TAR:
            with tarfile.open(path, "r:*") as tf:
                # Names outside the folder ("../x.jpg", absolute) are never unpacked, on purpose.
                return sum(
                    1 for m in tf
                    if m.isfile() and _is_page_name(m.name) and not _escapes_folder(m.name)
                )
        import py7zr

        with py7zr.SevenZipFile(path, "r") as zf:
            return sum(1 for f in zf.list() if not f.is_directory and _is_page_name(f.filename))
    except Exception:
        return None


def _describe(exc: BaseException) -> str:
    return str(exc) or type(exc).__name__


def _tree_bytes(directory: str) -> int:
    """Bytes of every file under `directory` (what extraction has written so far)."""
    total = 0
    for root, _dirs, files in os.walk(directory):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


def _run_extraction(container: str, path: str, dest_dir: str, report: "_Progress") -> None:
    """Extracts `path` into `dest_dir` once. With a progress callback or cancel
    check, the extraction runs on a helper thread while this one reports how
    many bytes have landed in `dest_dir` (the libraries only offer one blocking
    call), so a huge archive shows live progress instead of silence."""
    if container == CONTAINER_RAR:
        extract = _extract_cbr
    elif container == CONTAINER_TAR:
        extract = _extract_cbt
    else:  # CONTAINER_7Z
        extract = _extract_cb7

    if not report.active:
        extract(path, dest_dir)
        return
    report.check()
    outcome: dict = {}

    def work() -> None:
        try:
            extract(path, dest_dir, report)
        except BaseException as exc:  # re-raised below, on the caller's thread
            outcome["error"] = exc

    thread = threading.Thread(target=work, name="convert-extract", daemon=True)
    thread.start()
    while thread.is_alive():
        thread.join(_REPORT_INTERVAL)
        report.report(0, _tree_bytes(dest_dir))
    if "error" in outcome:
        raise outcome["error"]


def _extract_cbr(path: str, dest_dir: str, report: Optional["_Progress"] = None) -> None:
    try:
        import rarfile
    except ImportError as exc:
        raise ForeignArchiveConversionError(
            "CBR support needs the optional 'rarfile' package, which "
            "isn't installed. Run: pip install rarfile"
        ) from exc
    try:
        with rarfile.RarFile(path) as rf:
            if report is not None:
                try:
                    report.expected = sum(i.file_size for i in rf.infolist() if not i.is_dir())
                except Exception:
                    report.expected = 0
            rf.extractall(dest_dir)
    except rarfile.RarCannotExec as exc:
        raise ForeignArchiveConversionError(
            "The program needs another program to read CBR (RAR) files: unrar, unar, "
            "bsdtar or 7z. None was found on PATH. Install WinRAR or 7-Zip, add its "
            "folder to PATH, and try again. The original file was not changed."
        ) from exc
    except ForeignArchiveConversionError:
        raise
    except rarfile.Error as exc:
        raise ForeignArchiveConversionError(f"Could not read CBR file: {exc}") from exc
    except Exception as exc:
        # Plain OSError (disk full, an entry name Windows can't hold) and
        # anything the library doesn't wrap: fail this file, not the batch.
        raise ForeignArchiveConversionError(f"Could not extract CBR file: {_describe(exc)}") from exc


def _extract_cbt(path: str, dest_dir: str, report: Optional["_Progress"] = None) -> None:
    try:
        with tarfile.open(path, "r:*") as tf:
            if report is not None:
                report.expected = _file_size(path)  # exact for a plain tar, an estimate if compressed
            # "data" filter (Python 3.12+) rejects path-traversal
            # members (e.g. "../../evil"), absolute paths, symlinks
            # escaping dest_dir, and device files -- exactly what a
            # hostile .cbt could otherwise use to write outside
            # dest_dir. Falls back to no filter on Python 3.10/3.11,
            # which never had this option; the app still requires an
            # OS-level unpack anyway, same residual risk any tar
            # extraction on those versions already carries.
            if hasattr(tarfile, "data_filter"):
                tf.extractall(dest_dir, members=_checked_members(tf, report), filter="data")
            else:
                _extract_tar_safely(tf, dest_dir, report)
    except ConversionCancelled:
        raise
    except tarfile.TarError as exc:
        raise ForeignArchiveConversionError(f"Could not read CBT file: {exc}") from exc
    except Exception as exc:
        raise ForeignArchiveConversionError(f"Could not extract CBT file: {_describe(exc)}") from exc


def _checked_members(tf: tarfile.TarFile, report: Optional["_Progress"]):
    """The archive's members one at a time, so Cancel is honoured between files."""
    for member in tf:
        if report is not None:
            report.check()
        yield member


def _extract_tar_safely(tf: tarfile.TarFile, dest_dir: str, report: Optional["_Progress"] = None) -> None:
    """Stand-in for extractall(filter="data") on Python < 3.12: only
    regular files and folders whose resolved path stays under dest_dir
    are extracted; links, devices and "../" or absolute names are
    skipped (a hostile .cbt could otherwise write anywhere)."""
    root = os.path.realpath(dest_dir)

    def safe_members():
        for member in _checked_members(tf, report):
            if not (member.isfile() or member.isdir()):
                continue
            target = os.path.realpath(os.path.join(root, member.name))
            if target != root and not target.startswith(root + os.sep):
                continue
            yield member

    tf.extractall(dest_dir, members=safe_members())


def _extract_cb7(path: str, dest_dir: str, report: Optional["_Progress"] = None) -> None:
    try:
        import py7zr
    except ImportError as exc:
        raise ForeignArchiveConversionError(
            "CB7 support needs the optional 'py7zr' package, which "
            "isn't installed. Run: pip install py7zr"
        ) from exc
    try:
        with py7zr.SevenZipFile(path, "r") as zf:
            if report is not None:
                try:
                    report.expected = sum(int(f.uncompressed or 0) for f in zf.list() if not f.is_directory)
                except Exception:
                    report.expected = 0
            zf.extractall(path=dest_dir)
    except ConversionCancelled:
        raise
    except py7zr.exceptions.PasswordRequired as exc:
        raise ForeignArchiveConversionError(
            "This CB7 file is password-protected -- extract it with a "
            "password-aware tool first, then open the result."
        ) from exc
    except py7zr.exceptions.ArchiveError as exc:
        raise ForeignArchiveConversionError(f"Could not read CB7 file: {exc}") from exc
    except Exception as exc:
        # lzma.LZMAError, OSError, ... -- not py7zr's own error classes.
        raise ForeignArchiveConversionError(f"Could not extract CB7 file: {_describe(exc)}") from exc
