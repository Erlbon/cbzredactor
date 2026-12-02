"""Tests for gui/comicvine_browse_dialog.py -- the two-step Comic Vine browser.
Every network call is replaced at the name the dialog imports it under; the
covers are real images so the cover-hash preselection really runs."""

import io
import sys
import zipfile

import pytest
from PIL import Image
from PyQt6.QtWidgets import QApplication

import gui.comicvine_browse_dialog as dlg_mod
from core.cbz_file import CbzBook
from core.comicvine_browse import ComicVineIssue, ComicVineVolume
from core.comicvine_lookup import ComicVineIssueDetails, ComicVineLookupError
from gui.comicvine_browse_dialog import STEP_ISSUES, STEP_SERIES, ComicVineBrowseDialog

_app = QApplication.instance() or QApplication(sys.argv)


def _gradient(rising: bool) -> bytes:
    image = Image.new("RGB", (90, 120))
    for x in range(90):
        value = int(255 * x / 89)
        image.paste((value if rising else 255 - value,) * 3, (x, 0, x + 1, 120))
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


RISING, FALLING = _gradient(True), _gradient(False)  # opposite hashes: two different covers

VOLUMES = [
    # Both fit one page of issues (100), so selecting one fetches its whole list; the long-series path
    # (only the file's number) has its own test.
    ComicVineVolume(volume_id="1", name="Batman", start_year="2016", issue_count=40, publisher="DC Comics",
                    image_url="https://x/v1.png", detail_url="https://x/volume/1/"),
    ComicVineVolume(volume_id="2", name="Batman", start_year="2011", issue_count=9, publisher="DC Comics",
                    image_url="https://x/v2.png", detail_url="https://x/volume/2/"),
]
ISSUES = {
    "1": [ComicVineIssue(issue_id=str(100 + n), number=str(n), name=f"Story {n}", cover_date="2016-01-01",
                         image_url=f"https://x/i{n}.png", detail_url=f"https://x/issue/{100 + n}/")
          for n in (1, 2, 3, 5)],
    "2": [ComicVineIssue(issue_id="201", number="1", image_url="https://x/i201.png", detail_url="https://x/issue/201/")],
}
IMAGES = {"https://x/v1.png": FALLING, "https://x/v2.png": RISING}  # the file's cover is RISING


def _book(tmp_path, name="Batman 002 (2017).cbz", series="Batman", number="2") -> CbzBook:
    path = tmp_path / name
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("ComicInfo.xml", f"<ComicInfo><Series>{series}</Series><Number>{number}</Number></ComicInfo>")
        zf.writestr("001.png", RISING)
    return CbzBook(str(path))


def _run_now(mailbox, fn, args, on_done):
    """start_background, but at once on this thread (the tests read the result straight after)."""
    try:
        result, error = fn(*args), None
    except Exception as exc:  # noqa: BLE001
        result, error = None, exc
    on_done(result, error)


class _Later:
    """start_background that keeps each request until the test answers it with run()."""

    def __init__(self):
        self.jobs = []

    def __call__(self, mailbox, fn, args, on_done):
        self.jobs.append((fn, args, on_done))

    def run(self, name=None):
        """Answers the oldest waiting request (of function `name`, if given)."""
        for job in self.jobs:
            if name is None or job[0].__name__ == name:
                self.jobs.remove(job)
                _run_now(None, *job)
                return
        raise AssertionError(f"no waiting request {name}")

    def run_all(self):
        while self.jobs:
            self.run()


@pytest.fixture
def net(monkeypatch):
    calls = {"search": 0, "issues": []}

    def search_volumes(key, series, fetch=None, max_results=100):
        calls["search"] += 1
        return list(VOLUMES)

    def fetch_volume_issues(key, volume_id, fetch=None):
        calls["issues"].append(volume_id)
        return list(ISSUES[volume_id])

    def fetch_issues_numbered(key, volume_id, number, fetch=None):
        calls.setdefault("numbered", []).append((volume_id, number))
        return [issue for issue in ISSUES[volume_id] if issue.number == number]

    def download_image(url, fetch=None):
        if url not in IMAGES:
            raise ComicVineLookupError("no image")
        return IMAGES[url]

    def issue_details(key, detail_url, fetch=None):
        return ComicVineIssueDetails(volume_name="Batman", issue_number="2", name=f"details of {detail_url}")

    monkeypatch.setattr("gui.app_settings.load_comicvine_api_key", lambda: "KEY")
    monkeypatch.setattr(dlg_mod, "start_background", _run_now)
    monkeypatch.setattr(dlg_mod, "SELECTION_DELAY_MS", 0)
    monkeypatch.setattr(dlg_mod, "search_volumes", search_volumes)
    monkeypatch.setattr(dlg_mod, "fetch_volume_issues", fetch_volume_issues)
    monkeypatch.setattr(dlg_mod, "fetch_issues_numbered", fetch_issues_numbered)
    monkeypatch.setattr(dlg_mod, "download_image", download_image)
    monkeypatch.setattr(dlg_mod, "fetch_issue_details", issue_details)
    return calls


def _selected_series(dialog):
    return dialog._selected_volume()


def _select_volume(dialog, volume_id):
    for row in range(dialog.volume_table.rowCount()):
        if dialog.volume_table.item(row, 0).data(0x0100).volume_id == volume_id:
            dialog.volume_table.selectRow(row)
            return
    raise AssertionError(volume_id)


def test_the_volume_whose_cover_matches_is_preselected_but_not_applied(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    assert dialog.stack.currentIndex() == STEP_SERIES
    assert dialog.volume_table.rowCount() == 2
    # Name/year/count rank the 2016 volume first, but the 2011 volume has the same cover.
    assert dialog.volume_table.item(0, 0).data(0x0100).volume_id == "1"
    assert _selected_series(dialog).volume_id == "2"
    assert dialog.volume_table.item(1, 4).text() == "100%"
    assert "same cover" in dialog.match_label.text()
    assert dialog.accepted_metadata() == {}  # nothing applied by looking


def test_without_a_matching_cover_the_best_ranked_volume_is_selected(tmp_path, net, monkeypatch):
    monkeypatch.setitem(IMAGES, "https://x/v2.png", FALLING)
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    assert _selected_series(dialog).volume_id == "1"


def test_choosing_a_series_lists_its_issues_in_order_with_the_files_number_selected(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    dialog.browse_btn.click()  # choose the preselected series (volume 2... which has only #1)
    assert dialog.stack.currentIndex() == STEP_ISSUES
    assert net["issues"][-1] == "2"  # (the best-named series was looked at first, until the covers came in)
    assert dialog._selected_issue() is None
    assert "No issue #2 in this series. It has: 1." in dialog.info_label.text()

    dialog.back_btn.click()
    _select_volume(dialog, "1")
    dialog.browse_btn.click()
    assert [dialog.issue_table.item(r, 0).text() for r in range(4)] == ["1", "2", "3", "5"]
    assert dialog._selected_issue().number == "2"


def test_using_the_issue_applies_its_details_and_the_volumes_publisher(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    _select_volume(dialog, "1")
    dialog.browse_btn.click()
    dialog.use_btn.click()  # "Use This Issue"
    fields = dialog.accepted_metadata()[0]
    assert fields["publisher"] == "DC Comics"
    assert fields["title"] == "details of https://x/issue/102/"
    assert dialog.result() == dialog.DialogCode.Accepted  # the only file: done


def test_the_chosen_series_is_remembered_for_the_next_file_of_the_same_series(tmp_path, net):
    books = [_book(tmp_path, "Batman 002 (2017).cbz", number="2"), _book(tmp_path, "Batman 003 (2017).cbz", number="3")]
    dialog = ComicVineBrowseDialog(books)
    _select_volume(dialog, "1")
    dialog.browse_btn.click()
    dialog.use_btn.click()
    assert dialog._index == 1
    assert dialog.stack.currentIndex() == STEP_ISSUES  # straight to the issue, no second series search
    assert net["search"] == 1
    assert dialog._selected_issue().number == "3"
    dialog.use_btn.click()
    assert sorted(dialog.accepted_metadata()) == [0, 1]


def test_back_to_series_forgets_the_remembered_choice(tmp_path, net):
    books = [_book(tmp_path, "Batman 002 (2017).cbz"), _book(tmp_path, "Batman 003 (2017).cbz", number="3")]
    dialog = ComicVineBrowseDialog(books)
    _select_volume(dialog, "1")
    dialog.browse_btn.click()
    dialog.use_btn.click()
    dialog.back_btn.click()
    assert dialog.stack.currentIndex() == STEP_SERIES
    assert dialog._last_volume is None


def test_skip_moves_on_without_applying_and_the_last_skip_closes(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path, "a.cbz"), _book(tmp_path, "b.cbz")])
    dialog.skip_btn.click()
    assert dialog._index == 1 and dialog.result() != dialog.DialogCode.Accepted
    dialog.skip_btn.click()
    assert dialog.result() == dialog.DialogCode.Accepted
    assert dialog.accepted_metadata() == {}


def test_a_series_with_no_matches_says_so(tmp_path, net, monkeypatch):
    monkeypatch.setattr(dlg_mod, "search_volumes", lambda *a, **k: [])
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    assert dialog.volume_table.rowCount() == 0
    assert "no series matching" in dialog.info_label.text()


def test_an_api_error_is_shown_in_a_warning_not_raised(tmp_path, net, monkeypatch):
    shown = []
    monkeypatch.setattr(dlg_mod.QMessageBox, "warning", lambda *a, **k: shown.append(a[2]))

    def broken(*a, **k):
        raise ComicVineLookupError("Comic Vine error: Invalid API key")

    monkeypatch.setattr(dlg_mod, "search_volumes", broken)
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    assert shown and "Invalid API key" in shown[0]
    assert dialog.volume_table.rowCount() == 0


def test_nothing_waits_for_comic_vine_the_dialog_says_loading(tmp_path, net, monkeypatch):
    # 2026-11-19: every request used to run under a modal busy box with Cancel; a slow Comic Vine
    # looked like a freeze. Now the dialog opens at once and fills in as the answers come.
    later = _Later()
    monkeypatch.setattr(dlg_mod, "start_background", later)
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    assert "Searching" in dialog.info_label.text() and dialog.volume_table.rowCount() == 0
    assert not dialog.use_btn.isEnabled()
    later.run("search_volumes")
    assert dialog.volume_table.rowCount() == 2
    assert "Loading the issue list" in dialog.info_label.text()
    later.run_all()
    assert _selected_series(dialog).volume_id == "2"  # the look-alike cover, once it arrived
    assert "same cover" in dialog.match_label.text()


def test_a_late_answer_for_the_previous_file_is_never_shown_on_the_next(tmp_path, net, monkeypatch):
    # The "carried over to the next file" complaint: an answer must land on the file it was asked for.
    later = _Later()
    monkeypatch.setattr(dlg_mod, "start_background", later)
    books = [_book(tmp_path, "Batman 002 (2017).cbz"), _book(tmp_path, "Superman 001 (2017).cbz", series="Superman", number="1")]
    dialog = ComicVineBrowseDialog(books)
    dialog.skip_btn.click()  # on to Superman before Comic Vine answered the Batman search
    assert dialog._index == 1
    later.run("search_volumes")  # the Batman answer arrives late
    assert dialog.volume_table.rowCount() == 0
    assert dialog.series_edit.text() == "Superman"
    assert not dialog.use_btn.isEnabled()  # nothing from Batman can be applied to Superman
    assert dialog._volume_cache.get("batman")  # but it is kept for a later Batman file


def test_yes_moves_on_at_once_and_the_last_file_waits_for_the_details(tmp_path, net, monkeypatch):
    books = [_book(tmp_path, "Batman 002 (2017).cbz"), _book(tmp_path, "Batman 003 (2017).cbz", number="3")]
    dialog = ComicVineBrowseDialog(books)
    later = _Later()
    monkeypatch.setattr(dlg_mod, "start_background", later)
    _select_volume(dialog, "1")
    dialog.use_btn.click()
    assert dialog._index == 1  # no waiting for the details of file 1
    dialog.use_btn.click()  # file 2 (straight to its issue: the series is remembered)
    assert dialog.result() != dialog.DialogCode.Accepted  # still waiting for the two answers
    assert "Waiting for Comic Vine" in dialog.step_label.text()
    later.run_all()
    assert dialog.result() == dialog.DialogCode.Accepted
    assert sorted(dialog.accepted_metadata()) == [0, 1]


def test_a_failed_detail_fetch_is_reported_and_that_file_left_alone(tmp_path, net, monkeypatch):
    shown = []
    monkeypatch.setattr(dlg_mod.QMessageBox, "warning", lambda *a, **k: shown.append(a[2]))

    def broken(*a, **k):
        raise ComicVineLookupError("timed out")

    monkeypatch.setattr(dlg_mod, "fetch_issue_details", broken)
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    _select_volume(dialog, "1")
    dialog.use_btn.click()
    assert dialog.result() == dialog.DialogCode.Accepted
    assert dialog.accepted_metadata() == {}
    assert shown and "timed out" in shown[0]


def test_back_on_the_series_list_goes_to_the_previous_file_and_says_what_it_uses(tmp_path, net):
    books = [_book(tmp_path, "Batman 002 (2017).cbz"), _book(tmp_path, "Superman 001 (2017).cbz", series="Superman", number="1")]
    dialog = ComicVineBrowseDialog(books)
    assert not dialog.back_btn.isEnabled()  # nothing before the first file
    _select_volume(dialog, "1")
    dialog.use_btn.click()  # ▶ for Batman
    assert dialog._index == 1 and dialog.stack.currentIndex() == STEP_SERIES
    assert dialog.back_btn.isEnabled()
    dialog.back_btn.click()  # ◀◀ from the series list: the previous file
    assert dialog._index == 0
    assert "already using Batman #2" in dialog.header.text()
    dialog.skip_btn.click()  # ▶▶ keeps that answer
    assert sorted(dialog.accepted_metadata()) == [0]


def test_back_use_forward_are_one_spaced_group_and_stop_cancel_sit_apart(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    layout = dialog.layout().itemAt(dialog.layout().count() - 1).layout()
    items = [layout.itemAt(i) for i in range(layout.count())]
    names = [it.widget().accessibleName() if it.widget() else ("gap" if it.spacerItem().sizeHint().width() else "stretch")
             for it in items]
    assert names == ["stretch", "◀◀", "gap", "▶", "gap", "▶|", "gap", "▶▶", "stretch", "■", "gap", "✕"]
    assert not dialog.use_btn.icon().isNull() and dialog.use_btn.text() == ""


def test_only_use_auto_and_cancel_are_coloured(tmp_path, net):
    def centre_colour(button, x=None):
        image = button.icon().pixmap(64, 64).toImage()
        return image.pixelColor(x if x is not None else image.width() // 2, image.height() // 2).name()

    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    assert centre_colour(dialog.use_btn) == dlg_mod.USE_COLOUR.name()
    assert centre_colour(dialog.auto_btn, 20) == dlg_mod.USE_COLOUR.name()  # in the ▶ of ▶|
    assert centre_colour(dialog.cancel_btn) == dlg_mod.DISCARD_COLOUR.name()
    text = dialog.finish_btn.palette().color(dialog.finish_btn.palette().ColorRole.ButtonText).name()
    assert centre_colour(dialog.finish_btn) == text


def test_cancel_while_waiting_discards_everything(tmp_path, net, monkeypatch):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    later = _Later()
    monkeypatch.setattr(dlg_mod, "start_background", later)
    _select_volume(dialog, "1")
    dialog.use_btn.click()
    dialog.cancel_btn.click()
    later.run_all()  # the answer arrives after the window closed
    assert dialog.result() == dialog.DialogCode.Rejected
    assert dialog.accepted_metadata() == {}


def test_editing_the_series_and_searching_again_shows_the_new_results(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    dialog.series_edit.setText("Detective Comics")
    dialog.search_btn.click()
    assert net["search"] == 2
    assert dialog.volume_table.rowCount() == 2


def test_stop_keeps_the_yes_answers_and_leaves_the_current_file_alone(tmp_path, net):
    books = [_book(tmp_path, "Batman 002 (2017).cbz"), _book(tmp_path, "Batman 003 (2017).cbz", number="3"),
             _book(tmp_path, "Batman 004 (2017).cbz", number="4")]
    dialog = ComicVineBrowseDialog(books)
    _select_volume(dialog, "1")
    dialog.browse_btn.click()  # to the issue step
    dialog.use_btn.click()  # Yes for file 1, on to file 2
    dialog.finish_btn.click()  # Stop here
    assert dialog.result() == dialog.DialogCode.Accepted
    assert sorted(dialog.accepted_metadata()) == [0]


def test_selecting_a_series_shows_the_issue_with_the_files_number_without_choosing_it(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])  # the file is #2
    _select_volume(dialog, "1")
    assert dialog.stack.currentIndex() == STEP_SERIES  # still choosing the series
    assert "Batman #2" in dialog.info_label.text()
    _select_volume(dialog, "2")  # this series only has #1
    assert "No issue #2" in dialog.info_label.text()
    assert net["issues"].count("1") == 1  # fetched once, then cached


def test_yes_applies_straight_from_the_series_list_when_the_series_has_the_number(tmp_path, net):
    dialog = ComicVineBrowseDialog([_book(tmp_path)])  # the file is #2
    _select_volume(dialog, "2")  # this series only has #1
    assert not dialog.use_btn.isEnabled()  # nothing to say Yes to; Browse Issues is still there
    _select_volume(dialog, "1")
    assert dialog.use_btn.isEnabled()
    dialog.use_btn.click()
    assert dialog.stack.currentIndex() == STEP_SERIES  # never went to the issue list
    assert dialog.accepted_metadata()[0]["publisher"] == "DC Comics"
    assert dialog.result() == dialog.DialogCode.Accepted


def test_a_one_shot_without_a_number_applies_straight_from_the_series_list(tmp_path, net, monkeypatch):
    one_shot = ComicVineVolume(volume_id="7", name="Batman: The Killing Joke", start_year="1988", issue_count=1,
                               publisher="DC Comics", image_url="https://x/v7.png", detail_url="https://x/volume/7/")
    monkeypatch.setattr(dlg_mod, "search_volumes", lambda key, series, fetch=None, max_results=100: [one_shot])
    monkeypatch.setitem(ISSUES, "7", [ComicVineIssue(issue_id="701", number="1", image_url="https://x/i701.png",
                                                     detail_url="https://x/issue/701/")])
    book = _book(tmp_path, name="Batman - The Killing Joke (1988).cbz", series="", number="")
    dialog = ComicVineBrowseDialog([book])
    assert dialog.number_edit.text() == ""
    assert dialog._series_issue is not None  # the series' only issue, found without a number
    assert dialog.use_btn.isEnabled()
    dialog.use_btn.click()
    assert dialog.stack.currentIndex() == STEP_SERIES  # never went to the issue list
    assert dialog.accepted_metadata()[0]["title"] == "details of https://x/issue/701/"

    dialog = ComicVineBrowseDialog([_book(tmp_path, name="Batman - The Killing Joke (1988).cbz", series="", number="")])
    dialog.browse_btn.click()
    assert dialog._selected_issue().issue_id == "701"  # and the issue list has it selected


def test_a_long_series_fetches_only_the_files_issue_until_browse_issues(tmp_path, net, monkeypatch):
    long = ComicVineVolume(volume_id="8", name="2000 AD", start_year="1977", issue_count=2510,
                           publisher="Rebellion", image_url="https://x/v8.png", detail_url="https://x/volume/8/")
    prog = ComicVineIssue(issue_id="802", number="2001", image_url="https://x/i802.png",
                          detail_url="https://x/issue/802/")
    numbered = []
    monkeypatch.setattr(dlg_mod, "search_volumes", lambda key, series, fetch=None, max_results=100: [long])
    monkeypatch.setitem(ISSUES, "8", [ComicVineIssue(issue_id="801", number="1"), prog])

    def fetch_numbered(key, volume_id, number, fetch=None):
        numbered.append((volume_id, number))
        return [i for i in ISSUES[volume_id] if i.number == number]

    monkeypatch.setattr(dlg_mod, "fetch_issues_numbered", fetch_numbered)
    dialog = ComicVineBrowseDialog([_book(tmp_path, name="2000 AD 2001 (2016).cbz", series="2000 AD", number="2001")])
    assert numbered == [("8", "2001")]
    assert net["issues"] == []  # the 26-page list is not fetched just to look
    assert dialog._series_issue is prog and dialog.use_btn.isEnabled()

    dialog.number_edit.setText("9999")
    dialog._render_volume()
    assert "no issue numbered 9999" in dialog.info_label.text()
    assert net["issues"] == []

    dialog.browse_btn.click()  # the issue list does need them all
    assert net["issues"] == ["8"]


def test_the_series_and_issue_tables_sort_by_header_numerically(tmp_path, net):
    from PyQt6.QtCore import Qt
    dialog = ComicVineBrowseDialog([_book(tmp_path)])
    ranked = [dialog.volume_table.item(r, 2).text() for r in range(2)]
    dialog.volume_table.sortByColumn(2, Qt.SortOrder.AscendingOrder)
    assert [dialog.volume_table.item(r, 2).text() for r in range(2)] == ["9", "40"]  # not "40" first
    dialog.volume_table.sortByColumn(2, Qt.SortOrder.DescendingOrder)
    assert [dialog.volume_table.item(r, 2).text() for r in range(2)] == ["40", "9"]
    # a new search goes back to the ranked order
    dialog.volume_table.sortByColumn(2, Qt.SortOrder.AscendingOrder)
    dialog._search_volumes()
    assert [dialog.volume_table.item(r, 2).text() for r in range(2)] == ranked
    # the issue table too: 10 sorts after 9
    _select_volume(dialog, "1")
    dialog.browse_btn.click()
    dialog.issue_table.sortByColumn(0, Qt.SortOrder.DescendingOrder)
    assert [dialog.issue_table.item(r, 0).text() for r in range(4)] == ["5", "3", "2", "1"]
    assert dialog._selected_issue() is not None  # the file's issue stays selected through the sort


def _batman_books(tmp_path, *numbers, year="2017"):
    return [_book(tmp_path, f"Batman {int(n):03d} ({year}).cbz", number=n) for n in numbers]


@pytest.fixture
def auto_now(monkeypatch):
    monkeypatch.setattr(dlg_mod, "AUTO_DELAY_MS", 0)


def test_auto_uses_the_chosen_series_for_every_following_file(tmp_path, net, auto_now):
    dialog = ComicVineBrowseDialog(_batman_books(tmp_path, "1", "2", "3", "5"))
    _select_volume(dialog, "1")
    assert dialog.auto_btn.isEnabled()
    dialog.auto_btn.click()
    assert dialog.result() == dialog.DialogCode.Accepted  # ran to the end by itself
    assert sorted(dialog.accepted_metadata()) == [0, 1, 2, 3]
    assert dialog.accepted_metadata()[3]["title"] == "details of https://x/issue/105/"
    assert net["search"] == 1  # one series search for the whole run


def test_auto_stops_at_a_number_the_series_does_not_have(tmp_path, net, auto_now):
    dialog = ComicVineBrowseDialog(_batman_books(tmp_path, "1", "2", "4", "5"))
    _select_volume(dialog, "1")
    dialog.auto_btn.click()
    assert dialog._index == 2 and not dialog._auto
    assert "Auto stopped" in dialog.step_label.text() and "no issue #4" in dialog.step_label.text()
    assert sorted(dialog.accepted_metadata()) == [0, 1]
    dialog.skip_btn.click()  # by hand past it; Auto does not carry on unasked
    assert dialog._index == 3 and sorted(dialog.accepted_metadata()) == [0, 1]
    dialog.auto_btn.click()  # Auto again: here the last file, so not offered
    assert not dialog.auto_btn.isEnabled()


def test_auto_stops_at_a_file_of_another_series(tmp_path, net, auto_now):
    books = _batman_books(tmp_path, "1", "2") + [_book(tmp_path, "Superman 001 (2017).cbz", series="Superman", number="1")]
    dialog = ComicVineBrowseDialog(books)
    _select_volume(dialog, "1")
    dialog.auto_btn.click()
    assert dialog._index == 2 and dialog.stack.currentIndex() == STEP_SERIES
    assert "another series" in dialog.step_label.text()
    assert sorted(dialog.accepted_metadata()) == [0, 1]


def test_auto_stops_when_the_files_year_is_far_from_the_issues(tmp_path, net, auto_now):
    books = _batman_books(tmp_path, "1", "2") + _batman_books(tmp_path, "3", year="1990")
    dialog = ComicVineBrowseDialog(books)
    _select_volume(dialog, "1")
    dialog.auto_btn.click()
    assert dialog._index == 2 and "the file says 1990" in dialog.step_label.text()


def test_auto_waits_for_the_previous_details_and_can_be_paused(tmp_path, net, auto_now, monkeypatch):
    later = _Later()
    dialog = ComicVineBrowseDialog(_batman_books(tmp_path, "1", "2", "3"))
    _select_volume(dialog, "1")
    monkeypatch.setattr(dlg_mod, "start_background", later)
    dialog.auto_btn.click()
    assert dialog._index == 1 and dialog._auto  # file 1 used; file 2 waits for file 1's details
    assert dialog.auto_btn.accessibleName() == "Pause Auto"
    assert dialog.auto_btn.icon().cacheKey() == dialog._pause_icon.cacheKey()
    later.run("issue_details")  # they arrive: file 2 goes
    assert dialog._index == 2
    dialog.auto_btn.click()  # pause
    later.run_all()
    assert dialog._index == 2 and not dialog._auto
    assert sorted(dialog.accepted_metadata()) == [0, 1]
    assert dialog.result() != dialog.DialogCode.Accepted


def test_a_matching_publisher_ranks_a_volume_higher():
    from core.comicvine_browse import rank_volumes, score_volume

    dc = ComicVineVolume(volume_id="1", name="Batman", start_year="2016", issue_count=140, publisher="DC Comics")
    other = ComicVineVolume(volume_id="9", name="Batman", start_year="2016", issue_count=140, publisher="Panini")
    assert [v.volume_id for v in rank_volumes([other, dc], "Batman", "1", "2016", publisher_hint="DC")] == ["1", "9"]
    assert score_volume(dc, "Batman", "1", "2016", publisher_hint="DC Comics") == score_volume(dc, "Batman", "1", "2016") + 20
    assert score_volume(other, "Batman", "1", "2016", publisher_hint="DC") == score_volume(other, "Batman", "1", "2016")
    assert score_volume(dc, "Batman", "1", "2016", publisher_hint="") == score_volume(dc, "Batman", "1", "2016")


def test_the_dialog_prefills_the_publisher_and_ranks_by_it(tmp_path, net):
    book = _book(tmp_path)
    book.metadata.publisher = "DC Comics"
    dialog = ComicVineBrowseDialog([book])
    assert dialog.publisher_edit.text() == "DC Comics"


def test_a_tpb_with_the_first_issues_cover_keeps_the_ranked_look_alike(tmp_path, net, monkeypatch):
    singles = ComicVineVolume(volume_id="1", name="3 Guns", start_year="2013", issue_count=6, publisher="Boom",
                              image_url="https://x/s.png")
    collected = ComicVineVolume(volume_id="2", name="3 Guns", start_year="2014", issue_count=2, publisher="Boom",
                                image_url="https://x/c.png")
    monkeypatch.setattr(dlg_mod, "search_volumes", lambda key, series, fetch=None, max_results=100: [singles, collected])
    monkeypatch.setitem(IMAGES, "https://x/s.png", RISING)  # both covers look like the file's
    monkeypatch.setitem(IMAGES, "https://x/c.png", RISING)
    monkeypatch.setitem(ISSUES, "1", [])
    monkeypatch.setitem(ISSUES, "2", [])
    # The single issues' cover scans a hair closer (99% against 97%) -- it must not win on that.
    closeness = {"https://x/s.png": 0.99, "https://x/c.png": 0.97}
    monkeypatch.setattr(ComicVineBrowseDialog, "_hash_for", lambda self, url: url)
    monkeypatch.setattr(dlg_mod, "similarity", lambda local, url: closeness.get(url, 0.0) if local else 0.0)
    book = _book(tmp_path, name="3 Guns TPB (Boom, 2014-10).cbz", series="", number="")
    dialog = ComicVineBrowseDialog([book])
    assert dialog.series_edit.text() == "3 Guns" and dialog.number_edit.text() == "1"
    assert dialog.year_edit.text() == "2014" and dialog.publisher_edit.text() == "Boom"
    assert dialog.volume_table.item(0, 0).data(0x0100).volume_id == "2"  # ranked first: started with the TPB
    assert _selected_series(dialog).volume_id == "2"

    # A single issue with the same two look-alikes takes the closer cover, as before.
    dialog = ComicVineBrowseDialog([_book(tmp_path, name="3 Guns 001 (Boom, 2013-08).cbz", series="", number="")])
    assert _selected_series(dialog).volume_id == "1"


def test_use_series_only_copies_the_series_but_not_the_issues_own_fields(tmp_path, net, monkeypatch):
    def issue_details(key, detail_url, fetch=None):
        return ComicVineIssueDetails(volume_name="Batman", issue_number="5", name="Story 5", cover_date="2016-05-01",
                                     summary="what happens in #5", writer="Tom King", characters="Batman",
                                     web="https://x/issue/105/")

    asked = []
    monkeypatch.setattr(dlg_mod, "fetch_issue_details",
                        lambda key, url, fetch=None: asked.append(url) or issue_details(key, url))
    dialog = ComicVineBrowseDialog([_book(tmp_path, name="Batman 006 (2016).cbz", number="6")])
    _select_volume(dialog, "1")  # has 1, 2, 3, 5: no #6 yet
    assert not dialog.use_btn.isEnabled() and dialog.series_btn.isEnabled()
    dialog.series_btn.click()
    assert asked == ["https://x/issue/105/"]  # copied from #5, the newest before #6
    fields = dialog.accepted_metadata()[0]
    assert fields["series"] == "Batman" and fields["volume"] == "2016" and fields["publisher"] == "DC Comics"
    assert fields["writer"] == "Tom King" and fields["characters"] == "Batman"
    for issue_only in ("number", "title", "year", "month", "day", "summary", "web"):
        assert issue_only not in fields, issue_only
    assert dialog.result() == dialog.DialogCode.Accepted


def test_use_series_only_from_the_issue_list_and_from_a_series_without_issues(tmp_path, net, monkeypatch):
    dialog = ComicVineBrowseDialog([_book(tmp_path, name="Batman 006 (2016).cbz", number="6"),
                                    _book(tmp_path, name="Batman 007 (2016).cbz", number="7")])
    _select_volume(dialog, "1")
    dialog.browse_btn.click()
    assert dialog.series_btn.isEnabled()
    dialog.series_btn.click()
    assert dialog._index == 1  # on to the next file
    assert dialog.stack.currentIndex() == STEP_ISSUES  # the same series again: straight to its issues
    dialog.back_btn.click()  # to the series list
    dialog.back_btn.click()  # back to the first file: it says what it uses
    assert "Batman (series only, from #5)" in dialog.header.text()

    monkeypatch.setitem(ISSUES, "2", [])
    dialog = ComicVineBrowseDialog([_book(tmp_path, name="Batman 006 (2016).cbz", number="6")])
    _select_volume(dialog, "2")
    dialog.series_btn.click()
    assert dialog.accepted_metadata()[0] == {"series": "Batman", "volume": "2011", "publisher": "DC Comics"}
