"""
core/filename_guess.py

Series/number/year guesses for the online lookup dialogs (Comic Vine,
GCD, Bedetheque), used to seed a search when a book has no Series set
yet. The lookup dialogs let the user review and correct the guess
before searching, so a wrong guess costs nothing beyond an unhelpful
default.

Since 2026-09-28 this is a thin layer over core/scene_name.py's full
filename parser. The old guesser here only stripped the last extension
and trailing brackets, so every name ending in a converter's
".webp.cbz" (CbxConverter) came out with no issue number at all -- GCD
and Bedetheque can't search without one.
"""

from __future__ import annotations

import os
import re
from typing import Optional

from core.collection_names import FileName, number_key, parse_file_name
from core.scene_name import parse_filename

_TPB_WORD_RE = re.compile(r"\bTPB\b", re.IGNORECASE)
_TRAILING_TPB_RE = re.compile(r"\s+TPB$", re.IGNORECASE)


def _library_name(path: str) -> Optional[FileName]:
    """The name read as the collection's own convention -- "3 Guns TPB v02 (Boom, 2015-10).cbz" --
    when it has that convention's "(Publisher, YYYY-MM)" bracket; else None (a scene name)."""
    parsed = parse_file_name(os.path.basename(path))
    return parsed if parsed.date_form.startswith("publisher+") and parsed.series else None


def _lookup_number(number: str) -> str:
    """The number the lookup sources use: "001" -> "1"; a collected edition is numbered by its volume,
    so "TPB" -> "1", "TPB v02" / "TPB - v03" -> "2" / "3", "Vol. 10" -> "10"."""
    key = number_key(number)
    if key.startswith("tpb") or key.startswith("TPB"):
        parts = key.split()
        return parts[1] if len(parts) > 1 else "1"
    vol = re.match(r"^vol\.?\s*0*(\d+)$", key, re.IGNORECASE)
    return vol.group(1) if vol else key


def guess_series_and_number(path: str, existing_series: str = "", existing_number: str = "") -> tuple[str, str]:
    """Returns (series, number) -- `existing_series`/`existing_number`
    (typically a book's already-set ComicInfo.xml fields) win outright
    when Series is non-blank; otherwise falls back to parsing `path`'s
    filename. A collected volume with no issue number ("Saga v01")
    returns the volume number, which is how the lookup sources number
    collected editions; so does a TPB ("3 Guns TPB v02": "3 Guns", "2";
    a first TPB is "1"). "TPB" itself is never part of the series name:
    the sources do not use it."""
    if existing_series.strip():
        return _TRAILING_TPB_RE.sub("", existing_series.strip()), existing_number.strip()
    library = _library_name(path)
    if library is not None:
        return library.series, _lookup_number(library.number) if library.number else ""
    parsed = parse_filename(path)
    series, number = parsed.series, parsed.number or (parsed.volume if len(parsed.volume) < 4 else "")
    if _TRAILING_TPB_RE.search(series):
        series = _TRAILING_TPB_RE.sub("", series)
        number = number or "1"
    elif not number and _TPB_WORD_RE.search(os.path.basename(path)):
        number = "1"  # "Batman - Year One (2005) (TPB)": a collection with no volume number is the first
    return series, number


def guess_year(path: str, existing_year: str = "") -> str:
    """Returns a best-guess 4-digit publication year as a soft ranking
    hint for online lookups (see core/comicvine_lookup.py's scoring) --
    never written into ComicInfo.xml automatically by this function.
    `existing_year` (typically a book's already-set ComicInfo.xml
    field) wins outright when set; otherwise the issue's own year from
    the filename ("(Boom, 2014-10)" too), falling back to the series'
    start year ("Batman (2016) 045")."""
    if existing_year.strip():
        return existing_year.strip()
    library = _library_name(path)
    if library is not None and library.year:
        return library.year
    parsed = parse_filename(path)
    return parsed.year or (parsed.volume if len(parsed.volume) == 4 else "")


def guess_publisher(path: str, existing_publisher: str = "") -> str:
    """The publisher: ComicInfo's when set, else the one in a "(Boom, 2014-10)" name, else ""."""
    if existing_publisher.strip():
        return existing_publisher.strip()
    library = _library_name(path)
    return library.publisher if library is not None else ""


def guess_is_tpb(path: str, existing_series: str = "", existing_format: str = "") -> bool:
    """True when the book is a collected edition: "TPB" in its name (as the number, or a "(TPB)"
    bracket), at the end of ComicInfo's Series, or as ComicInfo's Format; or a scene name with a
    volume and no issue number ("Saga v01 (2012) (Digital)", "Invincible Vol 01 - Family Matters"),
    which is how new collected editions arrive."""
    if _TPB_WORD_RE.search(existing_format or "") or _TRAILING_TPB_RE.search((existing_series or "").strip()):
        return True
    if _TPB_WORD_RE.search(os.path.basename(path)):
        return True
    if _library_name(path) is not None:
        return False  # the collection's own names always write "TPB"
    parsed = parse_filename(path)
    return not parsed.number and bool(parsed.volume) and len(parsed.volume) < 4
