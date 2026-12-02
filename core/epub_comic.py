"""
core/epub_comic.py

Comics that someone has made into EPUB files (calibre's "comic to EPUB"
conversion is the usual source): every page of the book is one small
XHTML page showing one picture. This reads such an EPUB as a comic --
its pictures in reading order, and what the EPUB's metadata says --
so core/foreign_archive_convert.py can turn it into a real CBZ.

An ordinary EPUB (a novel) is refused with NotAComicEpub: the books
belong in Epub Redactor, never in a CBZ. The test is the content, not
the size: at least COMIC_SHARE of the reading order must be picture
pages (a picture, and at most PICTURE_PAGE_TEXT characters of text).

Read only. Pure logic over a zipfile; the pictures' bytes are copied
unchanged (no re-encoding).

XML: container.xml and the OPF go through ElementTree with any
<!ENTITY ...> refused first; the XHTML pages go through the forgiving
html.parser (they often use HTML entities such as &nbsp; that a strict
XML parser rejects), which never expands an entity it does not know.
"""

from __future__ import annotations

import html
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Optional
from urllib.parse import unquote

COMIC_SHARE = 0.9
PICTURE_PAGE_TEXT = 100  # characters of visible text a picture page may still hold (a page number, a credit)
MAX_XML_BYTES = 8 * 1024 * 1024  # an OPF or page larger than this is not a comic's

_IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".avif", ".jxl")
_ENTITY_RE = re.compile(rb"<!\s*ENTITY", re.IGNORECASE)
_PLACEHOLDER_DATE_RE = re.compile(r"^0*1(01)?-01-01")  # calibre's "no date": 0101-01-01


class NotAComicEpub(Exception):
    """The EPUB cannot be read as a comic; the message says why, in words for the user."""


@dataclass
class EpubComic:
    pages: list[str]  # zip member names of the pictures, in reading order
    cover: Optional[str] = None  # the cover picture, when the EPUB names one apart from the pages
    metadata: dict = field(default_factory=dict)  # ComicInfoMetadata field -> value


def _xml(data: bytes, what: str) -> ET.Element:
    if len(data) > MAX_XML_BYTES or _ENTITY_RE.search(data):
        raise NotAComicEpub(f"Its {what} is not plain XML (too large, or it declares entities).")
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise NotAComicEpub(f"Its {what} could not be read: {exc}") from exc


def _local(tag) -> str:
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _member(zf: zipfile.ZipFile, name: str) -> Optional[bytes]:
    try:
        info = zf.getinfo(name)
    except KeyError:
        return None
    if info.file_size > MAX_XML_BYTES:
        return None
    return zf.read(info)


class _PageReader(HTMLParser):
    """The pictures (<img src>, SVG <image href>) and the visible text of one XHTML page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.images: list[str] = []
        self.text: list[str] = []
        self._skip = 0  # inside <head>, <style>, <script>, <title>

    def handle_starttag(self, tag, attrs):
        tag = tag.lower().rsplit(":", 1)[-1]
        if tag in ("head", "style", "script", "title"):
            self._skip += 1
        values = {key.lower(): value for key, value in attrs if value}
        if tag == "img" and values.get("src"):
            self.images.append(values["src"])
        elif tag == "image":
            href = values.get("xlink:href") or values.get("href")
            if href:
                self.images.append(href)

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag.lower().rsplit(":", 1)[-1] in ("head", "style", "script", "title") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)


def _resolve(base_dir: str, href: str) -> str:
    href = unquote(href.split("#", 1)[0].split("?", 1)[0])
    return posixpath.normpath(posixpath.join(base_dir, href)) if base_dir else posixpath.normpath(href)


def read_epub_comic(path: str) -> EpubComic:
    """Reads the EPUB at `path` as a comic. Raises NotAComicEpub (an ordinary book, or not an EPUB at
    all), or OSError / zipfile.BadZipFile for a file that cannot be opened."""
    with zipfile.ZipFile(path) as zf:
        container = _member(zf, "META-INF/container.xml")
        if container is None:
            raise NotAComicEpub("It has no META-INF/container.xml, so it is not an EPUB.")
        opf_path = ""
        for element in _xml(container, "container.xml").iter():
            if _local(element.tag) == "rootfile" and element.get("full-path"):
                opf_path = element.get("full-path")
                break
        opf_data = _member(zf, opf_path) if opf_path else None
        if opf_data is None:
            raise NotAComicEpub("Its package file (the .opf the container names) is missing.")
        opf = _xml(opf_data, "package file")
        base = posixpath.dirname(opf_path)

        manifest: dict[str, tuple[str, str, str]] = {}  # id -> (member name, media type, properties)
        spine: list[str] = []
        guide_cover = ""
        meta_cover_id = ""
        for element in opf.iter():
            tag = _local(element.tag)
            if tag == "item" and element.get("id") and element.get("href"):
                manifest[element.get("id")] = (_resolve(base, element.get("href")), element.get("media-type", ""),
                                               element.get("properties", ""))
            elif tag == "itemref" and element.get("idref") and element.get("linear", "yes") != "no":
                spine.append(element.get("idref"))
            elif tag == "reference" and element.get("type") == "cover" and element.get("href"):
                guide_cover = _resolve(base, element.get("href"))
            elif tag == "meta" and element.get("name") == "cover":
                meta_cover_id = element.get("content", "")

        documents = [manifest[idref][0] for idref in spine if idref in manifest]
        if not documents:
            raise NotAComicEpub("Its reading order (the spine) is empty.")

        pages: list[str] = []
        cover: Optional[str] = None
        picture_pages = 0
        names = set(zf.namelist())
        for doc in documents:
            if doc.lower().endswith(_IMAGE_EXTENSIONS):  # a spine entry that is a picture itself
                if doc in names:
                    pages.append(doc)
                    picture_pages += 1
                continue
            data = _member(zf, doc)
            if data is None:
                continue
            reader = _PageReader()
            reader.feed(data.decode("utf-8", errors="replace"))
            reader.close()
            text = " ".join("".join(reader.text).split())
            images = [image for image in (_resolve(posixpath.dirname(doc), src) for src in reader.images)
                      if image in names and image.lower().endswith(_IMAGE_EXTENSIONS)]
            if images and len(text) <= PICTURE_PAGE_TEXT:
                picture_pages += 1
            if doc == guide_cover and len(images) == 1 and not pages:
                cover = images[0]  # the cover page: kept apart, the caller decides if it repeats page 1
                continue
            pages.extend(image for image in images if image not in pages)

        if picture_pages < COMIC_SHARE * len(documents) or not pages:
            raise NotAComicEpub(
                f"It reads as a book, not a comic: only {picture_pages} of its {len(documents)} pages are "
                "pictures. Books belong in Epub Redactor."
            )
        if cover is None and meta_cover_id in manifest:
            candidate = manifest[meta_cover_id][0]
            if candidate in names and candidate not in pages and candidate.lower().endswith(_IMAGE_EXTENSIONS):
                cover = candidate
        return EpubComic(pages=pages, cover=cover, metadata=_metadata(opf))


def opf_metadata(data: bytes) -> dict:
    """The ComicInfo fields in an OPF file's bytes: an EPUB's own, or calibre's metadata.opf beside it."""
    return _metadata(_xml(data, "metadata file"))


def _metadata(opf: ET.Element) -> dict:
    """ComicInfo fields from the OPF: series and number (calibre's), publisher, date, authors (as Writer:
    an EPUB does not say who drew it), language, summary and ISBN. Only what is there."""
    found: dict[str, str] = {}
    creators: list[str] = []
    for element in opf.iter():
        tag = _local(element.tag)
        text = (element.text or "").strip()
        attrs = {_local(key): value for key, value in element.attrib.items()}
        if tag == "creator" and text and attrs.get("role", "aut") in ("aut", "") and text not in creators:
            creators.append(text)
        elif tag == "publisher" and text:
            found.setdefault("publisher", text)
        elif tag == "date" and text and not _PLACEHOLDER_DATE_RE.match(text):
            match = re.match(r"^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", text)
            if match and "year" not in found:
                found["year"] = match.group(1)
                if match.group(2) and int(match.group(2)):
                    found["month"] = str(int(match.group(2)))
                if match.group(3) and int(match.group(3)):
                    found["day"] = str(int(match.group(3)))
        elif tag == "language" and text:
            found.setdefault("language_iso", text.split("-")[0].lower())
        elif tag == "description" and text:
            found.setdefault("summary", _plain(text))
        elif tag == "identifier" and text and attrs.get("scheme", "").upper() == "ISBN":
            found.setdefault("gtin", text.replace("-", ""))
        elif tag == "meta" and attrs.get("name") == "calibre:series" and attrs.get("content"):
            found["series"] = attrs["content"].strip()
        elif tag == "meta" and attrs.get("name") == "calibre:series_index" and attrs.get("content"):
            number = attrs["content"].strip()
            found["number"] = number[:-2] if number.endswith(".0") else number
    if creators:
        found["writer"] = ", ".join(creators)
    return {key: value for key, value in found.items() if value}


def _plain(description: str) -> str:
    """An OPF description is often HTML: its text, with paragraphs kept apart."""
    text = re.sub(r"(?i)<\s*(br|/p|/div)\s*/?>", "\n", description)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())
