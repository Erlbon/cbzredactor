"""Tests for core/epub_comic.py and the EPUB path of core/foreign_archive_convert.py: a comic made
into an EPUB (calibre's layout: one XHTML page per picture, a separate titlepage cover) becomes a
CBZ; an ordinary book EPUB is refused. The EPUBs are built here, in tmp_path."""

import io
import zipfile

import pytest
from PIL import Image

from core.archive_sniff import CONTAINER_ZIP, extension_label
from core.cbz_file import CbzBook
from core.epub_comic import NotAComicEpub, read_epub_comic
from core.foreign_archive_convert import FOREIGN_ARCHIVE_EXTENSIONS, ForeignArchiveConversionError, convert_to_cbz


def _picture(shade: int, size=(60, 80), fmt="PNG") -> bytes:
    image = Image.new("RGB", size)
    for x in range(size[0]):  # a gradient, so each picture has a hash of its own
        value = (shade + x * 4) % 256
        image.paste((value, 255 - value, shade), (x, 0, x + 1, size[1]))
    out = io.BytesIO()
    image.save(out, format=fmt)
    return out.getvalue()


def _page(img: str, text: str = "") -> str:
    return (f'<?xml version="1.0" encoding="utf-8"?><html xmlns="http://www.w3.org/1999/xhtml"><head>'
            f'<title>Page</title></head><body><div><img src="{img}" alt="comic page"/></div>{text}</body></html>')


def _epub(path, pages: list[str], pictures: dict[str, bytes], cover: str = "", opf_meta: str = "") -> str:
    """pages: XHTML bodies in reading order; cover: the cover picture's name (a calibre titlepage)."""
    manifest, spine = [], []
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("mimetype", "application/epub+zip")
        zf.writestr("META-INF/container.xml",
                    '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:'
                    'container"><rootfiles><rootfile full-path="OEBPS/content.opf" '
                    'media-type="application/oebps-package+xml"/></rootfiles></container>')
        guide = ""
        if cover:
            zf.writestr("OEBPS/titlepage.xhtml",
                        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:xlink="http://www.w3.org/1999/xlink">'
                        f'<body><svg><image xlink:href="{cover}"/></svg></body></html>')
            manifest.append('<item id="titlepage" href="titlepage.xhtml" media-type="application/xhtml+xml"/>')
            spine.append('<itemref idref="titlepage"/>')
            guide = '<guide><reference type="cover" href="titlepage.xhtml" title="Cover"/></guide>'
        for number, body in enumerate(pages, 1):
            zf.writestr(f"OEBPS/page_{number}.xhtml", body)
            manifest.append(f'<item id="p{number}" href="page_{number}.xhtml" media-type="application/xhtml+xml"/>')
            spine.append(f'<itemref idref="p{number}"/>')
        for name, data in pictures.items():
            zf.writestr(f"OEBPS/{name}", data)
        zf.writestr("OEBPS/content.opf",
                    '<?xml version="1.0" encoding="UTF-8"?><package xmlns="http://www.idpf.org/2007/opf" version="2.0">'
                    '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">'
                    f'{opf_meta}</metadata><manifest>{"".join(manifest)}</manifest>'
                    f'<spine>{"".join(spine)}</spine>{guide}</package>')
    return str(path)


def _comic(tmp_path, count=5, **kw) -> str:
    pictures = {f"{n}_0.png": _picture(n * 40) for n in range(count)}
    return _epub(tmp_path / "Comic 01.epub", [_page(f"{n}_0.png") for n in range(count)], pictures, **kw)


def _novel(tmp_path) -> str:
    text = "<p>" + "It was a dark and stormy night, and the rain fell in torrents. " * 30 + "</p>"
    pages = [f'<html><body><h1>Chapter {n}</h1>{text}</body></html>' for n in range(1, 10)]
    pages.insert(0, _page("cover.jpg"))
    return _epub(tmp_path / "Novel.epub", pages, {"cover.jpg": _picture(10, fmt="JPEG")})


def test_a_comic_epub_gives_its_pictures_in_reading_order(tmp_path):
    comic = read_epub_comic(_comic(tmp_path, count=12))
    assert comic.pages == [f"OEBPS/{n}_0.png" for n in range(12)]  # reading order, not name order (10 after 9)


def test_an_ordinary_book_is_refused_and_nothing_is_written(tmp_path):
    path = _novel(tmp_path)
    with pytest.raises(NotAComicEpub, match="book, not a comic"):
        read_epub_comic(path)
    with pytest.raises(ForeignArchiveConversionError, match="Epub Redactor"):
        convert_to_cbz(path)
    assert not (tmp_path / "Novel.cbz").exists()


def test_conversion_writes_numbered_pages_and_comicinfo(tmp_path):
    meta = ('<dc:title>Comic 01 (GER)</dc:title><dc:creator opf:role="aut">Carlo Zen, Chika Tojo</dc:creator>'
            '<dc:publisher>Egmont</dc:publisher><dc:date>0101-01-01T00:00:00+00:00</dc:date>'
            '<dc:language>de</dc:language><meta name="calibre:series" content="Tanya the Evil"/>'
            '<meta name="calibre:series_index" content="3.0"/>')
    out = convert_to_cbz(_comic(tmp_path, opf_meta=meta))
    book = CbzBook(out)
    assert book.page_names == ["001.png", "002.png", "003.png", "004.png", "005.png"]
    m = book.metadata
    assert (m.series, m.number, m.publisher, m.writer, m.language_iso) == (
        "Tanya the Evil", "3", "Egmont", "Carlo Zen, Chika Tojo", "de")
    assert m.year == ""  # calibre's 0101-01-01 means "no date"
    with zipfile.ZipFile(out) as zf:
        assert not [n for n in zf.namelist() if n.endswith((".xhtml", ".opf", ".css"))]
    assert (tmp_path / "Comic 01.epub").exists()  # the original is the caller's to remove


def test_calibres_metadata_opf_beside_it_fills_the_gaps(tmp_path):
    path = _comic(tmp_path, opf_meta='<dc:publisher>Egmont</dc:publisher>')
    (tmp_path / "metadata.opf").write_text(
        '<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf"><metadata '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">'
        '<dc:date>2016-12-10T05:00:00+00:00</dc:date><dc:publisher>Egmont Manga</dc:publisher>'
        '<dc:description>&lt;div&gt;&lt;p&gt;Ein Büroangestellter.&lt;/p&gt;&lt;/div&gt;</dc:description>'
        '<dc:identifier opf:scheme="ISBN">978-3-7704-9794-2</dc:identifier><dc:language>deu</dc:language>'
        '</metadata></package>', encoding="utf-8")
    m = CbzBook(convert_to_cbz(path)).metadata
    assert m.publisher == "Egmont"  # the EPUB's own wins
    assert (m.year, m.month, m.day) == ("2016", "12", "10")
    assert m.summary == "Ein Büroangestellter."
    assert m.gtin == "9783770497942"
    assert m.language_iso == "de"


def test_a_cover_that_repeats_page_one_takes_its_place(tmp_path):
    pictures = {f"{n}_0.png": _picture(n * 40) for n in range(4)}
    big = io.BytesIO()  # page 1 again, at twice the size (calibre's cover is the sharper copy)
    Image.open(io.BytesIO(pictures["0_0.png"])).resize((120, 160)).save(big, format="JPEG")
    pictures["cover.jpeg"] = big.getvalue()
    path = _epub(tmp_path / "C.epub", [_page(f"{n}_0.png") for n in range(4)], pictures, cover="cover.jpeg")
    book = CbzBook(convert_to_cbz(path))
    assert book.page_names == ["001.jpeg", "002.png", "003.png", "004.png"]  # 4 pages, not 5


def test_a_cover_of_its_own_goes_in_front(tmp_path):
    pictures = {f"{n}_0.png": _picture(n * 40 + 20) for n in range(3)}
    pictures["cover.png"] = _flat()  # nothing like page 1
    path = _epub(tmp_path / "C.epub", [_page(f"{n}_0.png") for n in range(3)], pictures, cover="cover.png")
    assert CbzBook(convert_to_cbz(path)).page_names == ["001.png", "002.png", "003.png", "004.png"]


def _flat() -> bytes:
    """A picture unlike the gradients: a flat dark half over a light one."""
    image = Image.new("RGB", (60, 80), (250, 250, 250))
    image.paste((5, 5, 5), (0, 0, 60, 40))
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


def test_an_epub_that_declares_entities_is_refused(tmp_path):
    path = tmp_path / "Bomb.epub"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("META-INF/container.xml",
                    '<?xml version="1.0"?><!DOCTYPE c [<!ENTITY a "aaaa">]><container>&a;</container>')
    with pytest.raises(NotAComicEpub, match="entities"):
        read_epub_comic(str(path))


def test_epub_is_offered_for_conversion_and_labelled_plainly(tmp_path):
    assert ".epub" in FOREIGN_ARCHIVE_EXTENSIONS
    assert extension_label("x.epub", CONTAINER_ZIP) == "EPUB"
    assert CbzBook(_comic(tmp_path)).needs_conversion  # listed read-only until converted, never edited in place
