"""Window-level tests for the Rename / Export dialog's third mode, "Move into
folders": the library root is remembered in the settings, the planned moves
run through redactor_common's runner, the rows follow the files, and File >
Undo Last Rename puts everything back (the log is redirected to a temporary
folder by conftest.py). Rename and Export keep working as before."""

import os
import sys
import zipfile

import pytest
from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox

from gui import app_settings

_app = QApplication.instance() or QApplication(sys.argv)


def _cbz(path, series, number, publisher="Image"):
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("001.jpg", b"p")
        zf.writestr(
            "ComicInfo.xml",
            f"<ComicInfo><Series>{series}</Series><Number>{number}</Number><Publisher>{publisher}</Publisher></ComicInfo>",
        )
    return str(path)


@pytest.fixture
def window(tmp_path, monkeypatch):
    monkeypatch.setattr(app_settings, "_settings_ini_path", lambda: str(tmp_path / "s.ini"))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.No)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: None)
    from gui import main_window as mw

    w = mw.MainWindow()
    w.mw = mw
    return w


def _choose(monkeypatch, mw, pattern, move_root=None):
    """Drive the dialog: pick the mode, type the pattern, accept."""

    def accept(dialog):
        if move_root is not None:
            dialog.move_radio.setChecked(True)
            monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *a, **k: move_root)
            dialog._choose_root()
        dialog.pattern_edit.setText(pattern)
        return dialog.DialogCode.Accepted

    monkeypatch.setattr(mw.RenamePatternDialog, "exec", accept)


def test_move_into_folders_moves_files_and_updates_rows(window, tmp_path, monkeypatch):
    root = tmp_path / "Library"
    root.mkdir()
    a = _cbz(tmp_path / "scene.one.cbz", "Saga", "1")
    b = _cbz(tmp_path / "scene.two.cbz", "Saga", "2", publisher="Other")
    window._load_paths([a, b])
    _choose(monkeypatch, window.mw, "%publisher%/%series%/%series% %number%", str(root))
    window.open_rename_dialog()

    first, second = root / "Image" / "Saga" / "Saga 1.cbz", root / "Other" / "Saga" / "Saga 2.cbz"
    assert first.exists() and second.exists() and not os.path.exists(a) and not os.path.exists(b)
    assert [book.path for book in window.books] == [str(first), str(second)]
    assert window.table.item(0, window._col_index["filename"]).text() == "Saga 1.cbz"
    assert app_settings.load_library_root() == str(root)


def test_the_library_root_is_remembered_by_the_next_dialog(window, tmp_path, monkeypatch):
    root = tmp_path / "Library"
    root.mkdir()
    window._load_paths([_cbz(tmp_path / "scene.one.cbz", "Saga", "1")])
    _choose(monkeypatch, window.mw, "%series%/%series% %number%", str(root))
    window.open_rename_dialog()

    seen = {}

    def peek(dialog):
        seen["root"] = dialog.library_root()
        return dialog.DialogCode.Rejected

    monkeypatch.setattr(window.mw.RenamePatternDialog, "exec", peek)
    window.open_rename_dialog()
    assert seen["root"] == str(root)


def test_move_is_logged_and_undo_puts_files_and_rows_back(window, tmp_path, monkeypatch):
    root = tmp_path / "Library"
    root.mkdir()
    a = _cbz(tmp_path / "scene.one.cbz", "Saga", "1")
    window._load_paths([a])
    _choose(monkeypatch, window.mw, "%series%/%series% %number%", str(root))
    window.open_rename_dialog()
    moved = root / "Saga" / "Saga 1.cbz"
    assert moved.exists()

    batch = window.mw._rename_log().last_batch()
    assert batch.label == "Move into Folders" and batch.renames == [(a, str(moved))]
    assert batch.root == str(root) and batch.created_dirs == [str(root / "Saga")]

    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes)
    window.undo_last_rename()
    assert os.path.exists(a) and not moved.exists()
    assert window.books[0].path == a
    assert window.table.item(0, window._col_index["filename"]).text() == "scene.one.cbz"


def test_a_move_never_overwrites_an_existing_file(window, tmp_path, monkeypatch):
    root = tmp_path / "Library"
    (root / "Saga").mkdir(parents=True)
    existing = _cbz(root / "Saga" / "Saga 1.cbz", "Saga", "1")
    before = open(existing, "rb").read()
    window._load_paths([_cbz(tmp_path / "scene.one.cbz", "Saga", "1")])
    _choose(monkeypatch, window.mw, "%series%/%series% %number%", str(root))
    window.open_rename_dialog()
    assert open(existing, "rb").read() == before
    assert window.books[0].path == str(root / "Saga" / "Saga 1 (2).cbz")


def test_plain_rename_does_not_use_the_move_runner(window, tmp_path, monkeypatch):
    a = _cbz(tmp_path / "scene.one.cbz", "Saga", "1")
    window._load_paths([a])
    called = []
    monkeypatch.setattr(window, "_move_into_folders", lambda planned: called.append(planned))
    _choose(monkeypatch, window.mw, "%series% %number%")
    window.open_rename_dialog()
    assert called == [] and os.path.exists(tmp_path / "Saga 1.cbz")
    assert window.books[0].path == str(tmp_path / "Saga 1.cbz")


def test_imprint_else_publisher_token_in_a_rename(window, tmp_path, monkeypatch):
    with_imprint = tmp_path / "a.cbz"
    without = tmp_path / "b.cbz"
    for path, imprint in ((with_imprint, "<Imprint>Vertigo</Imprint>"), (without, "")):
        with zipfile.ZipFile(path, "w") as zf:
            zf.writestr("001.jpg", b"p")
            zf.writestr(
                "ComicInfo.xml",
                f"<ComicInfo><Series>Saga</Series><Number>1</Number><Publisher>DC Comics</Publisher>{imprint}</ComicInfo>",
            )
    window._load_paths([str(with_imprint), str(without)])
    _choose(monkeypatch, window.mw, "%series% (%imprint_or_publisher%)")
    window.table.selectAll()
    window.open_rename_dialog()
    assert sorted(n for n in os.listdir(tmp_path) if n.endswith(".cbz")) == ["Saga (DC Comics).cbz", "Saga (Vertigo).cbz"]


# --- File > Move to Folder... (right-click menu too): plain move, names kept ---

def _pick_folder(monkeypatch, folder):
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *a, **k: folder)


def test_move_to_folder_moves_the_selected_files_and_undo_puts_them_back(window, tmp_path, monkeypatch):
    target = tmp_path / "Sorted"
    target.mkdir()
    a = _cbz(tmp_path / "one.cbz", "Saga", "1")
    b = _cbz(tmp_path / "two.cbz", "Saga", "2")
    c = _cbz(tmp_path / "three.cbz", "Saga", "3")
    window._load_paths([a, b, c])
    window._selected_rows = [0, 2]
    _pick_folder(monkeypatch, str(target))
    window.move_selected_to_folder()

    assert (target / "one.cbz").exists() and (target / "three.cbz").exists()
    assert os.path.exists(b) and not os.path.exists(a) and not os.path.exists(c)
    assert window.books[0].path == str(target / "one.cbz")
    assert app_settings.load_last_move_target() == str(target)

    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes)
    window.undo_last_rename()
    assert os.path.exists(a) and os.path.exists(c) and not (target / "one.cbz").exists()


def test_move_to_folder_never_overwrites_a_file_of_the_same_name(window, tmp_path, monkeypatch):
    target = tmp_path / "Sorted"
    target.mkdir()
    (target / "one.cbz").write_bytes(b"already here")
    a = _cbz(tmp_path / "one.cbz", "Saga", "1")
    window._load_paths([a])
    window._selected_rows = [0]
    _pick_folder(monkeypatch, str(target))
    window.move_selected_to_folder()

    assert os.path.exists(a) and (target / "one.cbz").read_bytes() == b"already here"
    assert window.books[0].path == a


def test_move_to_folder_does_nothing_when_the_folder_dialog_is_cancelled(window, tmp_path, monkeypatch):
    a = _cbz(tmp_path / "one.cbz", "Saga", "1")
    window._load_paths([a])
    window._selected_rows = [0]
    _pick_folder(monkeypatch, "")
    window.move_selected_to_folder()
    assert os.path.exists(a) and window.books[0].path == a


def test_move_to_folder_is_on_the_right_click_menu_only_with_a_selection(window, tmp_path):
    window._load_paths([_cbz(tmp_path / "one.cbz", "Saga", "1"), _cbz(tmp_path / "two.cbz", "Saga", "2")])
    action = window.actions_["move_to_folder"]
    window._selected_rows = [0, 1]
    assert action in window._context_menu_items(window.books)
    window._selected_rows = []
    assert action not in window._context_menu_items(window.books)


@pytest.mark.parametrize("export", [True, False])
def test_rename_and_export_never_replace_a_file_that_appeared_after_the_preview(window, tmp_path, monkeypatch, export):
    a = _cbz(tmp_path / "a.cbz", "Saga", "1")
    window._load_paths([a])
    taken = tmp_path / "taken.cbz"
    taken.write_bytes(b"someone else's file")

    class FakeDialog:
        class pattern_edit:
            text = staticmethod(lambda: "x")

        is_move_mode = staticmethod(lambda: False)
        is_export_mode = staticmethod(lambda: export)
        planned_renames = staticmethod(lambda: [(window.books[0], a, str(taken))])

    said = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **k: said.append(str(args[2])))
    window._run_rename_plan(FakeDialog, list(window.books))
    assert taken.read_bytes() == b"someone else's file"
    assert os.path.exists(a) and window.books[0].path == a
    assert any("already exists" in text for text in said)
