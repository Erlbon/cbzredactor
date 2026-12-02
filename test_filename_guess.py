"""Tests for core/filename_guess.py -- pure string logic, no CbzBook
or Qt involved."""

from core.filename_guess import guess_series_and_number, guess_year


def test_existing_series_wins_outright():
    series, number = guess_series_and_number("/x/Some File.cbz", "Amazing Test Comics", "5")
    assert (series, number) == ("Amazing Test Comics", "5")


def test_falls_back_to_filename_with_space_separator():
    series, number = guess_series_and_number("/x/Amazing Test Comics 012.cbz", "", "")
    assert (series, number) == ("Amazing Test Comics", "12")


def test_falls_back_to_filename_with_hash_number():
    series, number = guess_series_and_number("/x/Amazing Test Comics #12.cbz", "", "")
    assert (series, number) == ("Amazing Test Comics", "12")


def test_falls_back_to_filename_with_underscore_separator():
    series, number = guess_series_and_number("/x/Amazing_Test_Comics_012.cbz", "", "")
    assert (series, number) == ("Amazing Test Comics", "12")


def test_no_number_found_returns_whole_stem_as_series():
    series, number = guess_series_and_number("/x/Just A Title.cbz", "", "")
    assert (series, number) == ("Just A Title", "")


# Real-world scene/scanlation release naming -- these trailing bracketed
# groups (year, release group, format tags) are common and, unstripped,
# previously defeated number extraction entirely (nothing followed the
# number but bracketed junk, and the end-anchored pattern requires the
# number to actually be at the end). This mattered most for GCD, whose
# search requires both series AND number to search at all.

def test_strips_single_trailing_year_annotation():
    series, number = guess_series_and_number("/x/Watchmen 001 (1986).cbz", "", "")
    assert (series, number) == ("Watchmen", "1")


def test_strips_multiple_trailing_bracket_groups():
    series, number = guess_series_and_number(
        "/x/Batman 001 (2016) (Digital) (Empire).cbz", "", ""
    )
    assert (series, number) == ("Batman", "1")


def test_strips_trailing_groups_with_hash_number():
    series, number = guess_series_and_number(
        "/x/Amazing Spider-Man #005 (2018).cbz", "", ""
    )
    assert (series, number) == ("Amazing Spider-Man", "5")


def test_hyphen_inside_series_name_not_mistaken_for_separator():
    series, number = guess_series_and_number("/x/The Boys - 001 (2019).cbz", "", "")
    assert (series, number) == ("The Boys", "1")


def test_volume_prefix_treated_as_number():
    series, number = guess_series_and_number(
        "/x/Saga v01 (2012) (Digital-Empire).cbz", "", ""
    )
    assert (series, number) == ("Saga", "1")


def test_bracket_groups_stripped_even_with_no_number_found():
    series, number = guess_series_and_number("/x/Batman Beyond (2022) (Complete).cbz", "", "")
    assert (series, number) == ("Batman Beyond", "")


# guess_year() -- a soft ranking hint for online lookups (see
# core/comicvine_lookup.py), not written into ComicInfo.xml.

def test_guess_year_existing_value_wins_outright():
    assert guess_year("/x/Watchmen 001 (1986).cbz", "1999") == "1999"


def test_guess_year_reads_trailing_bracket_annotation():
    assert guess_year("/x/Watchmen 001 (1986).cbz", "") == "1986"


def test_guess_year_picks_leftmost_plausible_group():
    # "(2016)" is the year; "(Digital)"/"(Empire)" aren't 4-digit at all.
    assert guess_year("/x/Batman 001 (2016) (Digital) (Empire).cbz", "") == "2016"


def test_guess_year_ignores_implausible_numbers():
    assert guess_year("/x/Saga (9999) (Complete).cbz", "") == ""


def test_guess_year_returns_empty_when_no_annotation_present():
    assert guess_year("/x/Just A Title.cbz", "") == ""


# --- the collection's own names: "{series} {number} ({publisher}, {year}-{month}).cbz" ---

from core.filename_guess import guess_is_tpb, guess_publisher  # noqa: E402


def test_library_names_give_series_number_year_and_publisher():
    path = "3 Guns 001 (Boom, 2013-08).webp.cbz"
    assert guess_series_and_number(path) == ("3 Guns", "1")
    assert guess_year(path) == "2013"
    assert guess_publisher(path) == "Boom"
    assert guess_publisher(path, "BOOM! Studios") == "BOOM! Studios"  # ComicInfo wins
    assert not guess_is_tpb(path)


def test_tpb_names_drop_tpb_from_the_series_and_number_by_volume():
    cases = {
        "3 Guns TPB (Boom, 2014-10).webp.cbz": ("3 Guns", "1"),
        "3 Guns TPB v02 (Boom, 2015-10).cbz": ("3 Guns", "2"),
        "Zombie Tramp v3 TPB - v03 - Sleazy Rider (ALE, 2015-05).cbz": ("Zombie Tramp", "3"),
        "From the World of Minor Threats - The Brood TPB (Dark Horse Comics, 2025-07).cbz":
            ("From the World of Minor Threats - The Brood", "1"),
        "The Unwritten Vol. 10 (Vertigo, 2014-12).cbz": ("The Unwritten", "10"),
        "3 Guns TPB (2014).cbz": ("3 Guns", "1"),  # a scene-style name too
    }
    for path, expected in cases.items():
        assert guess_series_and_number(path) == expected, path
    assert guess_year("3 Guns TPB v02 (Boom, 2015-10).cbz") == "2015"
    assert guess_is_tpb("3 Guns TPB v02 (Boom, 2015-10).cbz")
    assert guess_is_tpb("Saga v01 (2012) (TPB).cbz")
    assert guess_is_tpb("x.cbz", "", "TPB")  # ComicInfo's Format
    assert guess_series_and_number("x.cbz", "3 Guns TPB", "2") == ("3 Guns", "2")  # ComicInfo's Series
    assert guess_is_tpb("x.cbz", "3 Guns TPB")


def test_new_scene_named_collections_are_tpbs_numbered_by_volume():
    """New downloads are what gets looked up, so their scene names matter most."""
    cases = {
        "Saga v01 (2012) (Digital) (Empire).cbz": ("Saga", "1"),
        "Saga - Volume 1 (2012) (Digital).cbz": ("Saga", "1"),
        "Invincible Vol 01 - Family Matters (2005) (digital-Empire).cbz": ("Invincible", "1"),
        "The Walking Dead v032 - Rest in Peace (2019) (Digital).cbr": ("The Walking Dead", "32"),
        "Batman - Year One (2005) (TPB) (Digital) (Zone-Empire).cbr": ("Batman - Year One", "1"),
        "Batman - Year One TPB (2005) (digital).cbz": ("Batman - Year One", "1"),
    }
    for path, expected in cases.items():
        assert guess_series_and_number(path) == expected, path
        assert guess_is_tpb(path), path
    for single in ("Batman v2 012 (2012) (digital).cbz", "Batman (2016) 045 (digital).cbz",
                   "Batman 045 (2018) (digital).cbz", "Batman - The Killing Joke (1988).cbz"):
        assert not guess_is_tpb(single), single
