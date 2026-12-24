"""
gui/main_window.py

The main window: a collapsible metadata side panel (gui/metadata_panel.py,
scrollable ComicInfo.xml form + cover thumbnail) on the left, and a table
of loaded CBZ files on the right -- same 2-pane layout convention as the
sibling Redactor tools, built on redactor_common.gui.collapsible_splitter.

The table's columns are field-name-based (redactor_common.core.
table_settings), not index-based -- drag a header to reorder, right-click
a header for a show/hide checklist or "Add/Remove Columns...", and both
order and visibility persist across restarts via gui/app_settings.py.
"""

from __future__ import annotations

import copy
import os
import zipfile
import threading
import time

from PyQt6.QtCore import QSize, Qt, QTimer
from PyQt6.QtGui import QColor, QIcon, QImage, QKeySequence
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QHeaderView,
    QInputDialog,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QSizePolicy,
    QSplitter,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from redactor_common.core.table_settings import is_column_visible, merge_column_order, sanitize_hidden_fields
from redactor_common.core.save_report import SaveReport, append_save_log, files_still_dirty, nothing_to_save_reason
from redactor_common.gui import crash_dialog
from redactor_common.gui.column_order import apply_column_order, visual_column_keys
from redactor_common.core.path_column import PATH_KEY, PATH_LABEL, folder_of, migrate_saved_columns, natural_sort_key
from redactor_common.gui.path_column import PathTableWidgetItem, install_cell_copy
from core.app_paths import asset_path
from redactor_common.gui.async_icon_cache import AsyncIconCache, IdentityWeakDict
from redactor_common.gui.async_preview import AsyncPreviewLoader
from redactor_common.gui.table_columns import make_columns_resizable
from redactor_common.gui.background_call import call_in_background
from redactor_common.gui.visible_rows import VisibleRowsWatcher
from redactor_common.core.rename_pattern import unique_path, validate_filename_stem
from redactor_common.core.folder_discovery import find_by_extension
from redactor_common.core.folder_refresh import find_new_files_in_loaded_folders
from redactor_common.core.temp_names import is_app_temp_name
from redactor_common.core.undo import UndoManager
from redactor_common.gui.about_dialog import AboutDialog, ChangelogDialog, CreditsDialog
from redactor_common.gui.action_factory import make_action
from redactor_common.gui.case_conversion_dialog import CaseConversionDialog
from redactor_common.gui.auto_numbering_dialog import AutoNumberingDialog
from redactor_common.gui.quick_series_number import prompt_and_generate_series_numbers
from redactor_common.gui.collapsible_splitter import SplitterPaneCollapser
from redactor_common.gui.colors import (
    DIRTY_COLOR, ERROR_COLOR, HIGHLIGHT_TEXT_COLOR, SAVE_FAILED_COLOR, TABLE_SELECTION_STYLESHEET,
)
from redactor_common.gui.column_menu import show_column_header_context_menu
from redactor_common.gui.column_settings_dialog import ColumnSettingsDialog
from redactor_common.gui.command_palette import add_command_palette
from redactor_common.gui.context_menu import show_table_context_menu
from redactor_common.gui.convert_offer import YES as CONVERT_OFFER_YES
from redactor_common.gui.convert_offer import offer_conversion
from redactor_common.gui.manage_list_dialog import ManageListDialog
from redactor_common.core import labels
from redactor_common.gui.menu_builder import MenuAction, Separator, Submenu
from redactor_common.gui.overwrite_review_dialog import resolve_overwrite_conflicts
from redactor_common.gui.parse_filename_dialog import ParseFilenameDialog
from redactor_common.core.move_plan import PlannedMove, execute_move
from redactor_common.gui.move_runner import run_planned_moves
from redactor_common.gui.folder_options import (
    add_include_subfolders_checkbox, attach_include_subfolders, include_subfolders_slot,
)
from redactor_common.gui.progress import ProgressReporter, run_busy, run_with_progress
from redactor_common.gui.redact_dialog import (
    RecipeEditorDialog,
    RedactResultsDialog,
)
from redactor_common.gui.redact_dialog import run_redact as run_redact_dialog
from redactor_common.core.rename_log import RenameLog
from redactor_common.gui.rename_undo import undo_last_rename
from core.app_paths import base_dir
from redactor_common.gui.rename_pattern_dialog import RenamePatternDialog
from redactor_common.gui.rename_single_file import rename_single_file as prompt_rename_single_file
from redactor_common.gui.search_replace_dialog import FILENAME_FIELD_KEY, SearchReplaceDialog
from redactor_common.gui import standard_shortcuts as shortcuts
from redactor_common.gui.standard_menus import (
    AppMenu,
    StandardMenuSpec,
    build_standard_menu_bar,
    get_action_registry,
    remove_or_delete_action,
    look_up_submenu,
    set_apply_count,
    standard_edit_items,
    standard_file_items,
    standard_help_items,
    standard_tools_items,
    standard_view_items,
)
from redactor_common.gui.zoom_toolbar import TableZoomController
from redactor_common.core.version import REDACTOR_COMMON_REPO_URL, REDACTOR_COMMON_VERSION

from core.foreign_archive_convert import (
    FOREIGN_ARCHIVE_EXTENSIONS,
    ConversionCancelled,
    ForeignArchiveConversionError,
    convert_to_cbz,
)
from gui.conversion_progress import ConversionRun
from core import conversion_originals
from redactor_common.core.conversion_policy import (
    ON_OPEN_ASK, ON_OPEN_AUTO, ON_OPEN_NEVER, ORIGINALS_KEEP, ORIGINALS_QUARANTINE, ORIGINALS_RECYCLE,
)
from core.archive_sniff import extension_label
from core.page_cache import LruCache
from core.cbz_file import CbzBook, CbzError, ResizeCancelled, path_needs_conversion
from core.comicinfo import TAG_TO_ATTR
from core import crash_log, history
from core.comicinfo_check import SCAN_ISSUES, check_book, scan_status
from core.foreign_archive_convert import relabel_mislabeled_cbz
from redactor_common.gui.remove_or_delete import DELETE, REMOVE, ask_remove_or_delete
from redactor_common.core.trash import TrashError, move_to_trash, trash_with_retries
from core.image_resize import ResizeOptions
from core.page_dimensions import SIZE_LOW, SIZE_OK, SIZE_OVERSIZED, PageSizeStats
from core.scan_quality_tag import LOW_RES_TAG, add_tag, has_tag, remove_tag
from core.scene_name import parse_filename, proposed_fields
from core.redact_steps import (
    FILENAME_FIELD_KEYS,
    FINALIZE_LABEL,
    CbzCtx,
    RedactEnv,
    build_catalogue,
    pin_patterns,
    recipe_for_run,
    recipe_from_setting,
    recipe_to_setting,
    reload_book,
    run_catalogue,
    save_stage,
)
from core.credit_pages import KnownCreditPages, credit_matches, scan_book
from core.duplicates import BookFacts, find_duplicates, fingerprint_book
from core.version import APP_NAME, APP_REPO_URL, APP_VERSION
from core import app_paths
from redactor_common.gui.update_controller import UpdateController
from gui import app_settings
from gui.bedetheque_lookup_dialog import BedethequeLookupDialog
from gui.manga_lookup_dialog import MangaLookupDialog
from gui.comicvine_browse_dialog import ComicVineBrowseDialog
from gui.gcd_lookup_dialog import GcdLookupDialog
from gui.page_size_scanner import PageSizeScanner
from gui.settings_adapter import CbzSettingsAdapter
from redactor_common.gui.settings_bundle_dialogs import export_settings as run_export_settings
from redactor_common.gui.settings_bundle_dialogs import import_settings as run_import_settings
from gui.convert_resize_dialog import ConvertResizeDialog
from gui.resize_dialog import ResizeImagesDialog
from gui.metadata_panel import (
    CREDIT_FIELDS,
    IDENTITY_FIELDS,
    PUBLICATION_FIELDS,
    STORY_FIELDS,
    ComicInfoPanel,
)

# attr -> human label, for the "this would overwrite existing data"
# conflict prompt (see MainWindow._resolve_overwrite_conflicts) --
# shared by every metadata-writing path (lookups, bulk edit, Parse
# Filename) -- AND for building the full column list just below, so
# every field the form can edit is also available as a table column
# (hidden by default -- see DEFAULT_HIDDEN_COLUMNS), matching
# ComicRack's own "everything is an optional column" convention. Built
# from the same (label, attr) pairs the metadata form itself uses, plus
# the handful of fields those groups don't cover, so this never drifts
# out of sync with what the form actually calls each field.
_FIELD_LABELS: dict[str, str] = {
    attr: label
    for label, attr in [*IDENTITY_FIELDS, *STORY_FIELDS, *CREDIT_FIELDS, *PUBLICATION_FIELDS]
}
_FIELD_LABELS.update(
    {
        "summary": "Summary",
        "notes": "Notes",
        "review": "Review",
        "age_rating": "Age Rating",
        "manga": "Manga",
        "black_and_white": "Black & White",
        "community_rating": "Community Rating",
    }
)



def _make_rename_log(path: str) -> RenameLog:
    """Every RenameLog this app makes: its on_move hook lets the History's entries follow a renamed
    or moved file (core/history.note_moves; nothing while history is off)."""
    return RenameLog(path, on_move=history.note_moves)


def _rename_log() -> RenameLog:
    """The persistent log behind File > Undo Last Rename (redactor_common's
    core/rename_log.py), next to this app's settings."""
    return _make_rename_log(os.path.join(str(base_dir()), "cbzredactor_rename_log.json"))

def _collection_scan_path() -> str:
    """Collection > Scan Collection Folder...'s zipped CSV, next to the
    settings (core/collection_scan.py)."""
    from core.collection_scan import SCAN_FILE_NAME
    return os.path.join(str(base_dir()), SCAN_FILE_NAME)


def _field_label(attr: str) -> str:
    return _FIELD_LABELS.get(attr, attr.replace("_", " ").title())


# Fields genuinely numeric per the ComicInfo schema itself -- get
# Auto-Numbering's direct-write treatment. Everything else in
# _FIELD_LABELS is still offered, just prefixed onto its existing
# value instead (same conservative default video's own NUMERIC_FIELDS
# used: not every field that CAN hold a number should be overwritten
# by one).
_AUTO_NUMBER_NUMERIC_FIELDS: frozenset[str] = frozenset(
    {"number", "count", "volume", "alternate_number", "alternate_count", "story_arc_number"}
)


# Table columns, field-key based -- see redactor_common.core.table_settings's
# own docstring for why (a persisted index-based preference silently
# breaks the moment a column is added/removed/reordered in code).
# "filename"/"pages"/"status" are synthetic (derived, not a literal
# ComicInfo field); everything else is every field _FIELD_LABELS knows
# about, i.e. every field the side panel can edit.
COLUMN_SPECS: list[tuple[str, str]] = (
    [("filename", "Filename"), (PATH_KEY, PATH_LABEL), ("ext", "Ext")]  # the shared Path column right after Filename
    + list(_FIELD_LABELS.items())
    + [("pages", "Pages"), ("size", "Size"), ("credit", "Credit Pages"), ("filesize", "File Size"), ("status", "Status")]
)
# Measured from the archive itself, never ComicInfo fields -- sort
# numerically, never by their display text.
_NUMERIC_SYNTHETIC_COLUMNS = frozenset({"pages", "size", "credit", "filesize"})

# Size column cell colors, one per core.page_dimensions band. Solid
# light tints with dark text (HIGHLIGHT_TEXT_COLOR) so they read the
# same in light and dark themes; deliberately stronger than
# DIRTY_COLOR's soft amber so low-res yellow isn't mistaken for
# "unsaved change".
SIZE_CATEGORY_COLORS = {
    SIZE_LOW: QColor("#fde047"),  # yellow
    SIZE_OK: QColor("#86efac"),  # green
    SIZE_OVERSIZED: QColor("#fdba74"),  # orange
}

# Text color for a row that's listed but not editable until converted
# (see CbzBook.needs_conversion) -- mid grey reads as "inactive" on both
# light and dark backgrounds.
UNCONVERTED_TEXT_COLOR = QColor("#8a8a8a")
# Credit Pages column: a book with a known scanner credit page.
CREDIT_PAGE_COLOR = QColor("#fca5a5")
NEEDS_CONVERSION_STATUS = "Needs conversion"

# What to do with files needing conversion when they're loaded -- see
# MainWindow._prompt_convert_foreign_archives().
FOREIGN_CONVERT = "convert"
FOREIGN_UNCONVERTED = "unconverted"
FOREIGN_SKIP = "skip"
# The answers of MainWindow._confirm_convert().
CONVERT_NOW = "convert"
CONVERT_DRY_RUN = "dry-run"
_COLUMN_LABELS: dict[str, str] = dict(COLUMN_SPECS)
_ALL_COLUMN_KEYS: list[str] = [key for key, _ in COLUMN_SPECS]
PROTECTED_COLUMNS = frozenset({"filename"})  # the one column you always need to tell rows apart

# What a brand-new install shows by default -- everything else (every
# other ComicInfo field) is available but starts hidden, same
# "exhaustive but mostly tucked away" shape as ComicRack's own column
# chooser. Only applied on a genuinely first run -- see
# gui/app_settings.py's has_hidden_columns_preference(); once the user
# has touched column visibility at all (via the header menu or Settings
# > Add/Remove Columns...), their own saved choice always wins, even if
# that choice is "show everything".
_DEFAULT_VISIBLE_COLUMNS = frozenset({"filename", PATH_KEY, "ext", "title", "series", "number", "pages", "size", "credit", "status"})
DEFAULT_HIDDEN_COLUMNS: frozenset[str] = frozenset(_ALL_COLUMN_KEYS) - _DEFAULT_VISIBLE_COLUMNS

# Metadata fields offered as %placeholder% tokens in Rename/Export and
# Parse Filename -- every field the side panel can edit, same as
# COLUMN_SPECS just above, built from the same _FIELD_LABELS dict so
# all three (columns, panel fields, filename placeholders) never drift
# out of sync with each other. Used to be a curated 7-field subset
# (Series/Number/Title/Volume/Year/Publisher/Writer only) until the
# user pointed out a field with real metadata -- Genre, Story Arc,
# whatever -- couldn't be represented in a filename pattern just
# because it wasn't on that original short list.
FILENAME_PLACEHOLDERS: list[tuple[str, str]] = list(_FIELD_LABELS.items())
# Fields Parse Filename should extract/coerce as numbers (see
# ParseFilenameDialog) rather than leaving as free-text strings. Note:
# PageCount isn't here (or in _FIELD_LABELS at all) -- it's never
# hand-edited, always recomputed from the archive's actual image count
# at save time (see ComicInfoPanel.apply_to_metadata()'s docstring).
NUMERIC_FILENAME_FIELDS = {
    "number", "count", "volume", "alternate_number", "alternate_count",
    "year", "month", "day", "community_rating",
}
# Rename / Export / Move only (Parse Filename could not write it back to any field): the imprint when the file has one,
# else the publisher ("Vertigo" rather than "DC Comics").
IMPRINT_OR_PUBLISHER_KEY = "imprint_or_publisher"
RENAME_PLACEHOLDERS: list[tuple[str, str]] = FILENAME_PLACEHOLDERS + [(IMPRINT_OR_PUBLISHER_KEY, "Imprint, else Publisher")]

DEFAULT_RENAME_PATTERN = "%series% %number% - %title%"

LOAD_PROGRESS_THRESHOLD = 3
SAVE_PROGRESS_THRESHOLD = 3
# 1, not 3 like the others -- resizing actually decodes/re-encodes
# every oversized page, so even a single large file is worth a
# cancellable progress dialog, unlike a routine metadata save.
RESIZE_PROGRESS_THRESHOLD = 1


def _existing_conversion(path: str) -> str | None:
    """The .cbz that converting `path` would write, if it is already there (an earlier
    conversion), else None. A file that already is a .cbz has no such sibling."""
    if os.path.splitext(path)[1].lower() == ".cbz":
        return None
    target = os.path.splitext(path)[0] + ".cbz"
    return target if os.path.isfile(target) else None


_MACRO_MODE_WORDS = {"rename": "Rename", "export": "Export", "move": "Move"}


def _rename_macro_summary(state: dict) -> str:
    """One line for a macro slot: "Rename: %series% %number%", or "" for an empty slot."""
    if not state:
        return ""
    return f"{_MACRO_MODE_WORDS.get(state.get('mode', 'rename'), 'Rename')}: {state.get('pattern', '')}"


def _rename_macro_labels() -> list[str]:
    return [_rename_macro_summary(state) for state in app_settings.load_rename_macros()]


def _add_review_checkbox(dialog) -> QCheckBox | None:
    """A "Review changes before applying" tick box at the bottom of a lookup dialog, just above
    its button row. Remembered; read back with `.isChecked()` after the dialog closes."""
    layout = dialog.layout() if hasattr(dialog, "layout") else None
    if not isinstance(layout, QVBoxLayout):
        return None
    check = QCheckBox("Review changes before applying (opens a page to tick the fields to apply)")
    check.setChecked(app_settings.load_review_lookup_changes())
    check.toggled.connect(app_settings.save_review_lookup_changes)
    layout.insertWidget(max(layout.count() - 1, 0), check)
    return check


def _trash_retrying(path: str, attempts: int = 8, delay: float = 0.25) -> None:
    """move_to_trash(), tried again for a moment on failure (redactor_common's
    trash_with_retries: plain shell path, a file already gone counts as done): the app's
    own background cover and page-size scans (or a virus scanner) may hold the file open
    for an instant, which fails the move on Windows. A real, lasting failure still raises
    TrashError. This module's move_to_trash and time.sleep are looked up per call, so
    tests can replace them."""
    trash_with_retries(
        lambda p: move_to_trash(p), attempts=attempts, delay=delay, sleep=lambda s: time.sleep(s),
    )(path)
# Slim strip, not zero -- keeps the panel's own toggle button reachable
# (same convention as epubredactor's TAG_PANEL_COLLAPSED_WIDTH). Not
# 32 (redactor_common's own doc-comment default): ComicInfoPanel's
# cover box has its own explicit minimum height/width (see
# metadata_panel.py), which a QSplitter's minimum-size clamping
# enforces regardless of what's requested here -- setting this any
# smaller than that real floor would make SplitterPaneCollapser.
# is_collapsed() permanently disagree with the pane's actual achieved
# width, leaving the toggle button stuck unable to expand it back.
PANEL_COLLAPSED_WIDTH = 70

# Action keys this file used before the menu skeleton renamed them, kept as
# aliases in MainWindow.actions_ so existing callers and tests keep working.
LEGACY_ACTION_KEYS = {
    "load_files": "open_files",
    "load_folder": "open_folder",
    "remove_files": "remove_from_list",
    "rename_files": "rename_export_move",
    "apply_bulk_edit": "apply",
    "case_conversion": "change_case",
    "auto_numbering": "auto_number",
    "save_all_changed": "save_all",
}

# Table cover thumbnails (page 1, in the Filename cell) -- same size as
# epubredactor's table covers.
COVER_ICON_SIZE = QSize(24, 32)


def resource_path(*parts: str) -> str:
    """Resolves a bundled read-only resource (icon, README, ...) whether
    running from source or frozen -- see core.app_paths.asset_path()."""
    return asset_path(*parts)

def comic_files_in_folder(folder: str, recursive: bool = False) -> list[str]:
    """Every archive this app opens (.cbz, plus CBR/CBT/CB7 offered for
    conversion) inside `folder`, sorted; the folder's subfolders too when
    `recursive` (File > Include Subfolders). Shared by Open Folder and
    Refresh List so the two can't disagree. redactor_common's
    find_by_extension does the walk; the family's own temp and backup
    files (a "x.redact-orig.cbz" left by an interrupted Redact) are not
    listed."""
    return find_by_extension(
        [folder], (".cbz",) + FOREIGN_ARCHIVE_EXTENSIONS, recursive=recursive, skip=is_app_temp_name,
    )


def _file_size_bytes(path: str) -> int | None:
    try:
        return os.path.getsize(path)
    except OSError:
        return None


def _format_file_size(path: str) -> str:
    size = _file_size_bytes(path)
    if size is None:
        return ""
    if size >= 1024 ** 3:
        return f"{size / 1024 ** 3:.2f} GB"
    if size >= 1024 ** 2:
        return f"{size / 1024 ** 2:.1f} MB"
    return f"{size / 1024:.0f} KB"


# Decoded preview pages kept for the page turner (each at most 900x1350).
PAGE_CACHE_SIZE = 5

# Nothing selected + Apply writes to every loaded file; above this many, ask first.
APPLY_ALL_CONFIRM_ABOVE = 10


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1100, 720)

        self.books: list[CbzBook] = []
        self._conversion_run: ConversionRun | None = None  # set while a batch of conversions runs
        self._selected_rows: list[int] = []
        self.undo_manager: UndoManager[CbzBook] = UndoManager()
        # Selected file's cover: read + decoded off the GUI thread, see
        # _show_book_in_panel(). Decoded no larger than this (2x a wide
        # side panel, for high-DPI screens).
        self._cover_preview = AsyncPreviewLoader(QSize(900, 1350), parent=self)
        self._cover_preview.image_ready.connect(self._on_cover_preview_ready)
        # The panel's page turner: pages other than the cover are read (that one
        # entry only) and decoded on demand on a worker thread, never preloaded;
        # the last few decoded pages stay in a small LRU so turning back is instant.
        self._page_preview = AsyncPreviewLoader(QSize(900, 1350), debounce_ms=60, parent=self)
        self._page_preview.image_ready.connect(self._on_page_preview_ready)
        self._page_cache: LruCache = LruCache(PAGE_CACHE_SIZE)
        self._paged_book: CbzBook | None = None  # whose pages the panel is turning through
        # Table cover thumbnails, loaded lazily: only rows actually on
        # screen (plus a small buffer) ever read or decode a cover, off
        # the GUI thread -- redactor_common's VisibleRowsWatcher +
        # AsyncIconCache, the mechanism that took epub's 15k-book table
        # rebuild from ~126s to ~2.6s. A cover's version is (path,
        # mtime), stat'ed only for visible rows; _cover_source remembers
        # the last one requested so a rebuild can reuse cached icons
        # without touching the disk.
        self._cover_icons = AsyncIconCache(COVER_ICON_SIZE, parent=self)
        self._cover_icons.icon_ready.connect(self._on_cover_icon_ready)
        self._cover_source = IdentityWeakDict()
        # Size column: page dimensions measured in the background for
        # visible rows, same lazy scheme as the covers above (and the
        # same (path, mtime) version key, kept in _size_source).
        self._page_sizes = PageSizeScanner(parent=self)
        self._page_sizes.stats_ready.connect(self._on_page_sizes_ready)
        self._size_source = IdentityWeakDict()
        # Credit Pages column: the first/last pages fingerprinted in the
        # background by the same lazy machinery (core/credit_pages.py),
        # compared against the learned pages at display time -- so
        # learning or forgetting a page never needs a rescan.
        self._known_credits = KnownCreditPages(app_settings.credit_pages_path())
        self._credit_scanner = PageSizeScanner(parent=self, scan=scan_book)
        self._credit_scanner.stats_ready.connect(self._on_credit_scan_ready)
        # Find Duplicates: cover + story-page fingerprints per book
        # (core/duplicates.py), cached the same way, so a second run over
        # the same files is instant.
        self._dupe_fingerprints = PageSizeScanner(parent=self, scan=fingerprint_book)
        # Click-to-sort state (see _on_header_clicked) -- not persisted
        # across restarts, same as every other app in the family not
        # remembering a sort order (only column order/widths/visibility
        # are). Reset (not restored) any time the list is rebuilt from
        # a different source (Load/Refresh/Clear).
        self._sort_key: str | None = None
        self._sort_ascending: bool = True

        self._migrate_path_column()
        self._column_keys = merge_column_order(app_settings.load_column_order(), _ALL_COLUMN_KEYS)
        self._col_index = {key: i for i, key in enumerate(self._column_keys)}

        self.table = QTableWidget(0, len(self._column_keys))
        self.table.setHorizontalHeaderLabels([_COLUMN_LABELS[key] for key in self._column_keys])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setIconSize(COVER_ICON_SIZE)
        self._visible_rows = VisibleRowsWatcher(self.table, self._load_lazy_cells_for_rows)
        # Multi-select (ctrl/shift-click, same as Explorer) -- needed for
        # both bulk metadata editing (see ComicInfoPanel.set_bulk_mode())
        # and looking up several files via one API search in one go.
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self._on_selection_changed)
        self.table.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.table.setStyleSheet(TABLE_SELECTION_STYLESHEET)  # current-cell focus outline
        install_cell_copy(self.table)  # Ctrl+C: the current column of the selected rows (full path for Path)
        self._setup_column_persistence()

        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_table_context_menu)
        self.table.horizontalHeader().setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.horizontalHeader().customContextMenuRequested.connect(self._show_header_context_menu)

        self.panel = ComicInfoPanel(
            field_order_store=(app_settings.load_panel_field_order, app_settings.save_panel_field_order))
        self.panel.set_enabled(False)
        self.panel.fieldsChanged.connect(self._on_fields_changed)
        self.panel.pageRequested.connect(self._on_page_requested)
        self.panel.collapseToggleRequested.connect(self._toggle_panel)
        self._sync_panel_visible_fields()

        self.zoom = TableZoomController(self.table, parent=self)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        # Side panel on the left, table on the right -- matches
        # epubredactor's and videoredactor's own layout (both put their
        # tag_panel/cover+metadata panel first, table second).
        self.splitter.addWidget(self.panel)
        self.splitter.addWidget(self.table)
        self.splitter.setSizes([340, 760])
        self._panel_collapser = SplitterPaneCollapser(
            self.splitter, pane_index=0, collapsed_width=PANEL_COLLAPSED_WIDTH, default_width=340
        )
        self.setCentralWidget(self.splitter)

        self.setStatusBar(QStatusBar())
        # Help > Check for Updates and the opt-in daily check (redactor_common's gui/update_controller.py).
        self.updates = UpdateController(self, APP_NAME, APP_VERSION, APP_REPO_URL, app_paths.updates_json_path())
        self._build_menu()
        self._build_toolbar()
        self._update_status()
        self.updates.start_auto_check()  # nothing unless switched on in Preferences > Updates

    # ------------------------------------------------------------------
    # Menu
    # ------------------------------------------------------------------

    def _build_menu(self) -> None:
        """The shared menu skeleton (redactor_common's gui/standard_menus.py):
        File, Edit, View, Metadata, Repair, Tools, Help. The shared actions
        come from the standard_*_items() helpers with their canonical labels
        and shortcuts; Metadata and Repair are this app's own menus, and the
        former Collection menu is a submenu of Tools (whole-library, cbz-only)."""
        # Quick, direct rename of the one selected file -- matches Explorer's
        # F2 exactly. Distinct from Rename / Export / Move (the pattern-based
        # batch tool): see rename_selected_file().
        file_items = standard_file_items(
            open_files=self.load_files_dialog,
            open_folder=self.load_folder_dialog,
            include_subfolders=include_subfolders_slot(),
            save_as=self.save_current_as,
            save_all=self.save_all_changed,
            rename_file=self.rename_selected_file,
            undo_last_rename=self.undo_last_rename,
            rename_export_move=self.open_rename_dialog,
            remove_from_list=self.remove_selected,
            delete_files=self.delete_files,
            clear_list=self.clear_list,
            # No explicit shortcut -- Alt+F4 already closes this (or any)
            # plain QMainWindow at the OS level, independent of anything bound here.
            exit_slot=self.close,
            extra_open=[MenuAction(
                "preview", "Pre&view…", self.open_page_reader, shortcut="Ctrl+Shift+P",
                tooltip="Page through the selected comic in a separate window (read-only)",
            )],
            export_settings=self.export_settings,
            import_settings=self.import_settings,
            extra_rename=[MenuAction(
                "move_to_folder", "Move &to Folder…", self.move_selected_to_folder, shortcut="Ctrl+Shift+M",
                tooltip="Move the selected files into a folder you pick (File > Undo Last Rename puts them back)",
            ), Submenu("Rename / Export / Move Macros", [
                MenuAction(
                    f"rename_macro_{slot + 1}", f"{slot + 1}: (empty)",
                    lambda _checked=False, n=slot: self.run_rename_macro(n), shortcut=f"Ctrl+Shift+{slot + 1}",
                )
                for slot in range(app_settings.RENAME_MACRO_SLOTS)
            ])],
        )
        edit_items = standard_edit_items(
            undo=self.undo_last_action,
            redo=self.redo_last_action,
            apply=self._apply_bulk_edit,
            # One click: the recipe's conversion/cleanup/lookup/fix steps on the
            # selected files (or all loaded, if none selected), saved in place with
            # each original in the Recycle Bin. See redact_files().
            redact=self.redact_files,
            edit_redact_recipe=self.edit_redact_recipe,
            search_replace=self.open_search_replace_dialog,
            change_case=self.open_case_conversion_dialog,
            auto_number=self.open_auto_numbering_dialog,
        )
        view_items = standard_view_items(
            show_metadata_panel=self._set_panel_shown,
            zoom_in=self.zoom.zoom_in,
            zoom_out=self.zoom.zoom_out,
            reset_zoom=self.zoom.zoom_reset,
            refresh_list=self.refresh_list,
        )
        metadata_items = [
            MenuAction(
                "parse_filename", labels.PARSE_FILENAME, self.open_parse_filename_dialog,
                shortcut=shortcuts.PARSE_FILENAME,
            ),
            MenuAction("read_filename_tags", "Read Filename &Tags", self.read_filename_tags),
            Separator(),
            look_up_submenu([
                MenuAction("comicvine_lookup", "Comic &Vine…", self.open_comicvine_lookup_dialog),
                MenuAction("gcd_lookup", "&Grand Comics Database…", self.open_gcd_lookup_dialog),
                MenuAction("gcd_local_lookup", "GCD &Local Database…", self.open_gcd_local_lookup_dialog),
                MenuAction("comicrack_lookup", "Comic&Rack Library…", self.open_comicrack_lookup_dialog),
                MenuAction("bedetheque_lookup", "&Bedetheque…", self.open_bedetheque_lookup_dialog),
                MenuAction("manga_lookup", "&Manga (AniList + MangaUpdates)…", self.open_manga_lookup_dialog),
            ]),
            Separator(),
            # Act on the current selection (enabled by _update_selection_actions);
            # the right-click menu reuses these same two actions.
            MenuAction("credit_pages", "&Credit Pages…", self._credit_pages_for_selection, enabled=False),
            MenuAction("number_issues", "&Number Issues…", self._number_issues_for_selection, enabled=False),
        ]
        repair_items = [
            MenuAction("validate", labels.VALIDATE_AND_FIX, self.open_validate_fix_dialog),
            MenuAction("resize_images", "Resi&ze Images…", self.open_resize_images_dialog),
            MenuAction("tag_low_res", "&Tag Low-Res Scans", self.tag_low_res_scans),
            MenuAction("remove_credit_pages", "Remove Credit &Pages…", self.open_remove_credit_pages_dialog),
            MenuAction("clean_contents", "Clean Up Archive C&ontents…", self.open_clean_contents_dialog),
            MenuAction("convert_foreign", "Convert to &CBZ…", self.convert_foreign_archives_dialog),
            Separator(),
            MenuAction("find_duplicates", labels.FIND_DUPLICATES, self.open_find_duplicates_dialog),
        ]
        tools_items = standard_tools_items(
            preferences=self.open_preferences_dialog,
            api_keys=self.open_api_keys_dialog,
            app_settings=[
                Separator(),
                MenuAction("known_credit_pages", "Known Cre&dit Pages…", self.open_known_credit_pages_dialog),
                Separator(),
                MenuAction("gcd_local_settings", "GCD &Local Database…", self.open_gcd_local_settings_dialog),
                MenuAction(
                    "comicrack_settings", "Comic&Rack Library Database…", self.open_comicrack_settings_dialog
                ),
                Separator(),
                # Whole-library concept (cbz only), so a submenu here rather
                # than a top-level menu of its own.
                Submenu("C&ollection", [
                    MenuAction("scan_collection", "&Scan Collection Folder…", self.scan_collection_folder),
                    MenuAction("collection_report", "Collection &Report…", self.open_collection_report),
                    MenuAction("compare_with_gcd", "&Compare Library with GCD…", self.compare_library_with_gcd),
                ]),
            ],
            columns=self.open_column_settings_dialog,
            genres=self.open_genre_settings_dialog,
            languages=self.open_language_settings_dialog,
            history=self.open_history_dialog,
        )
        help_items = standard_help_items(
            APP_NAME, self.open_changelog_dialog, self.open_credits_dialog, self.open_about_dialog,
            updates_slot=self.updates.check_now,
        )
        # Saving is always "all changed files" here (Save All, Ctrl+S):
        # the helper's separate selected-only Save entry is left out.
        file_items = [i for i in file_items if not (isinstance(i, MenuAction) and i.key == "save")]
        spec = StandardMenuSpec(
            file=file_items, edit=edit_items, view=view_items,
            app_menus=[AppMenu(labels.MENU_METADATA, metadata_items), AppMenu(labels.MENU_REPAIR, repair_items)],
            tools=tools_items, help=help_items,
            # The Delete key asks Remove from List or Delete Files (Erlend, 2026-11-26): Remove from
            # List alone left the file on disk, which is not what most people expect from Delete.
            hidden=[remove_or_delete_action(self.on_delete_key)],
        )
        build_standard_menu_bar(self, spec)
        registry = get_action_registry(self)
        registry["delete_files"].setText("&Delete Files (Recycle Bin)…")
        registry["delete_files"].setToolTip("Send the selected comics' files to the Recycle Bin (Shift+Delete)")
        attach_include_subfolders(
            registry["include_subfolders"], load=app_settings.load_include_subfolders, save=app_settings.save_include_subfolders,
        )
        self.actions_ = {key: registry[key] for key in registry.keys()}
        # Save All: Ctrl+S (the key everybody presses; owner, 2026-11-04) and Ctrl+Shift+A (family key).
        self.actions_["save_all"].setShortcuts([QKeySequence(shortcuts.SAVE), QKeySequence(shortcuts.SAVE_ALL)])
        self._refresh_macro_actions()
        add_command_palette(self, registry)  # Ctrl+K / View > Command Palette: every menu action, searchable
        # Keys this file (and its tests) used before the skeleton renamed them.
        for old, new in LEGACY_ACTION_KEYS.items():
            self.actions_[old] = self.actions_[new]
        # The zoom toolbar's own StandardKey-bound actions own Ctrl++ / Ctrl+-:
        # the same keys on these menu items would be ambiguous (Qt then fires
        # neither). Reset Zoom keeps Ctrl+0.
        self.actions_["zoom_in"].setShortcuts([])
        self.actions_["zoom_out"].setShortcuts([])
        self.actions_["show_metadata_panel"].setChecked(True)
        self.actions_["apply"].setEnabled(False)
        self.actions_["undo"].setEnabled(False)
        self.actions_["redo"].setEnabled(False)

    def _build_toolbar(self) -> None:
        """Quick-access buttons for the most common actions -- reuses
        the exact QAction objects the menu bar already built (per
        menu_builder.py's own docstring: "actions['save'] is the QAction,
        reusable on a toolbar"), so enabled state/shortcuts stay in sync
        with the menu automatically rather than needing a second copy.
        Same shape as epubredactor's own toolbar: the frequent actions
        on the left, a Panel toggle + zoom control pushed to the far
        right by an expanding spacer."""
        toolbar = self.addToolBar("Main")
        toolbar.setMovable(False)

        toolbar.addAction(self.actions_["open_files"])
        toolbar.addAction(self.actions_["open_folder"])
        # Mirrors File > Include Subfolders both ways (one saved setting).
        self.include_subfolders_box = add_include_subfolders_checkbox(toolbar, self.actions_["include_subfolders"])
        toolbar.addSeparator()
        toolbar.addAction(self.actions_["save_all"])
        toolbar.addSeparator()
        toolbar.addAction(self.actions_["apply"])
        toolbar.addAction(self.actions_["redact"])
        # Redact is the headline action: bold so it stands out from the plain buttons.
        redact_button = toolbar.widgetForAction(self.actions_["redact"])
        if redact_button is not None:
            redact_button.setStyleSheet("font-weight: bold;")
        toolbar.addSeparator()
        toolbar.addAction(self.actions_["undo"])
        toolbar.addAction(self.actions_["redo"])
        toolbar.addSeparator()

        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)

        toggle_panel_act = make_action(self, "Panel", self._toggle_panel)
        toggle_panel_act.setToolTip("Minimize or restore the metadata panel")
        toolbar.addAction(toggle_panel_act)
        toolbar.addSeparator()

        toolbar.addAction(self.zoom.zoom_out_action)
        toolbar.addWidget(self.zoom.label)
        toolbar.addAction(self.zoom.zoom_in_action)

    # ------------------------------------------------------------------
    # Columns: order/visibility/widths, persisted by field key
    # ------------------------------------------------------------------

    def _migrate_path_column(self) -> None:
        """Once: the Path column is new here, so a saved column order would put it at the very end (and a saved hidden
        set could hide it): move it to just after Filename and un-hide it, so that it is seen. After that the user's
        own order and hiding win (redactor_common.core.path_column)."""
        if app_settings.path_column_seeded():
            return
        saved_order = app_settings.load_column_order()
        hidden = app_settings.load_hidden_columns()
        order, new_hidden = migrate_saved_columns(saved_order, hidden)
        if saved_order:
            app_settings.save_column_order(order)
        if app_settings.has_hidden_columns_preference() and new_hidden != hidden:
            app_settings.save_hidden_columns(new_hidden)
        app_settings.set_path_column_seeded()

    def _setup_column_persistence(self) -> None:
        header = self.table.horizontalHeader()
        header.setSectionsMovable(True)  # drag headers to reorder columns
        header.sectionMoved.connect(self._on_columns_reordered)
        # Deliberately NOT QTableWidget.setSortingEnabled(True): that
        # would have Qt do its own item-based re-sort, physically moving
        # QTableWidgetItems between rows -- which would silently break
        # every "row N is self.books[N]" assumption elsewhere in this
        # file (save, remove, apply-bulk-edit, lookups, and more all
        # index into self.books by table row). Instead, a header click
        # sorts self.books itself and rebuilds the table from it (see
        # _on_header_clicked), so that invariant never breaks -- the
        # exact same "rebuild from self.books" pattern _rebuild_table()
        # already uses for Refresh/Clear/Remove. setSortIndicatorShown()
        # is deliberately NOT turned on here -- Qt defaults its section/
        # order to column 0 ascending the moment it's shown, which would
        # display a sort arrow implying the list is already sorted by
        # Filename when it's actually still in plain load order.
        # _on_header_clicked() turns it on the first time a real sort
        # happens instead.
        header.sectionClicked.connect(self._on_header_clicked)

        # A genuinely first run (the user has never touched column
        # visibility at all) gets DEFAULT_HIDDEN_COLUMNS -- otherwise
        # every field would show as a column immediately, which is
        # exhaustive but overwhelming for a brand-new install. Once
        # they've saved ANY choice, even "show everything" (an empty
        # hidden set), that saved choice always wins -- see
        # app_settings.has_hidden_columns_preference()'s own docstring.
        if app_settings.has_hidden_columns_preference():
            raw_hidden = app_settings.load_hidden_columns()
        else:
            raw_hidden = set(DEFAULT_HIDDEN_COLUMNS)
        hidden = sanitize_hidden_fields(raw_hidden, PROTECTED_COLUMNS)
        for key in hidden:
            if key in self._col_index:
                self.table.setColumnHidden(self._col_index[key], True)

        # A persisted width for a field no longer present (e.g. removed
        # in a later version) is silently skipped -- same "preference,
        # not a hard requirement" tolerance as merge_column_order().
        # House rule: every column is draggable (no Stretch/ResizeToContents).
        # The helper sets the starting widths (Filename gets the room that is
        # left); persisted widths are applied after it, so they always win.
        make_columns_resizable(self.table, wide_column=self._col_index["filename"])
        widths = app_settings.load_column_widths()
        for key, width in widths.items():
            if key in self._col_index:
                header.resizeSection(self._col_index[key], width)
        if not widths:
            # First ever run: the table is still empty, so give Filename a
            # sensible starting width rather than the bare header width.
            header.resizeSection(self._col_index["filename"], 320)

    def _on_columns_reordered(self, *_args) -> None:
        """`*_args` absorbs QHeaderView.sectionMoved's (logical,
        old_visual, new_visual) arguments -- not needed here, we just
        re-read the header's current full visual order and persist it."""
        header = self.table.horizontalHeader()
        visual_order = [self._column_keys[header.logicalIndex(v)] for v in range(header.count())]
        app_settings.save_column_order(visual_order)

    def _on_column_visibility_toggled(self, key: str, visible: bool) -> None:
        if key not in self._col_index:
            return
        self.table.setColumnHidden(self._col_index[key], not visible)
        hidden = {k for k in self._column_keys if self.table.isColumnHidden(self._col_index[k])}
        app_settings.save_hidden_columns(sanitize_hidden_fields(hidden, PROTECTED_COLUMNS))
        self._sync_panel_visible_fields()

    def _sync_panel_visible_fields(self) -> None:
        """Keeps the side panel's visible edit rows in lock-step with
        which columns are currently shown in the table -- hiding a
        column (header right-click, or Settings > Add/Remove
        Columns...) also stops cluttering the panel with a field you
        said you don't care about, and un-hiding a column brings its
        row straight back. The field's data is untouched either way
        (see ComicInfoPanel.set_visible_fields()'s own docstring) --
        this only ever changes what's drawn on screen."""
        hidden = {k for k in self._column_keys if self.table.isColumnHidden(self._col_index[k])}
        self.panel.set_visible_fields(set(_FIELD_LABELS) - hidden)

    def _show_header_context_menu(self, pos) -> None:
        hidden = {k for k in self._column_keys if self.table.isColumnHidden(self._col_index[k])}
        show_column_header_context_menu(
            self, self.table, pos,
            column_order=self._column_keys,
            label_lookup=_COLUMN_LABELS,
            protected_columns=PROTECTED_COLUMNS,
            hidden_fields=hidden,
            is_visible=lambda key, hidden_set: is_column_visible(key, hidden_set, PROTECTED_COLUMNS),
            on_toggle=self._on_column_visibility_toggled,
            open_column_settings_dialog=self.open_column_settings_dialog,
        )

    def _settings_adapter(self) -> CbzSettingsAdapter:
        return CbzSettingsAdapter(APP_VERSION, DEFAULT_HIDDEN_COLUMNS)

    def export_settings(self) -> None:
        """File > Export Settings...: see gui/settings_adapter.py for what
        travels (and what never does)."""
        run_export_settings(self, self._settings_adapter())

    def import_settings(self) -> None:
        run_import_settings(self, self._settings_adapter(), on_applied=self._on_settings_imported)

    def _on_settings_imported(self, _result=None) -> None:
        """Re-applies imported column layout live. The recipe, patterns,
        defaults, conversion and resize settings are read from the settings
        file each time they are used, and the Genre/Language lists each time
        a picker opens, so they need nothing here."""
        header = self.table.horizontalHeader()
        order = merge_column_order(app_settings.load_column_order(), _ALL_COLUMN_KEYS)
        for position, key in enumerate(order):
            current = header.visualIndex(self._col_index[key])
            if current != position:
                header.moveSection(current, position)
        if app_settings.has_hidden_columns_preference():
            hidden = sanitize_hidden_fields(app_settings.load_hidden_columns(), PROTECTED_COLUMNS)
        else:
            hidden = sanitize_hidden_fields(set(DEFAULT_HIDDEN_COLUMNS), PROTECTED_COLUMNS)
        for key in self._column_keys:
            self.table.setColumnHidden(self._col_index[key], key in hidden)
        for key, width in app_settings.load_column_widths().items():
            if key in self._col_index:
                header.resizeSection(self._col_index[key], width)
        self._sync_panel_visible_fields()
        self.panel.reload_field_order()

    def open_column_settings_dialog(self) -> None:
        """Tools > Columns...: visibility AND order. The dialog lists the
        columns in the table's current visual order (a header drag included);
        after it closes the hidden set and the new order are applied to the
        table and persisted."""
        header = self.table.horizontalHeader()
        shown_order = visual_column_keys(header, self._column_keys)
        all_columns = [(key, _COLUMN_LABELS[key]) for key in shown_order]
        hidden = {k for k in self._column_keys if self.table.isColumnHidden(self._col_index[k])}
        dialog = ColumnSettingsDialog(all_columns, hidden, PROTECTED_COLUMNS, self)
        dialog.exec()
        new_hidden = dialog.hidden_fields()
        self.table.setUpdatesEnabled(False)  # one repaint at the end, no flicker
        try:
            for key in self._column_keys:
                self.table.setColumnHidden(self._col_index[key], key in new_hidden)
            apply_column_order(header, dialog.column_order(), self._col_index)
        finally:
            self.table.setUpdatesEnabled(True)
        app_settings.save_hidden_columns(new_hidden)
        self._on_columns_reordered()
        self._sync_panel_visible_fields()

    def _context_menu_items(self, _books: list[CbzBook]) -> list:
        """The app-specific rows of the table's right-click menu, after the
        shared Open in Default App / Open Containing Folder / Copy Path:
        rename | Look Up, Organize, Bulk Edit, Repair | Redact, Convert |
        Remove from List.

        Every entry is the real menu-bar QAction (same object), so text,
        shortcut hints and enabled state can never drift from the menus.
        Only whole-library tools (Find Duplicates, the Collection submenu,
        Compare Library with GCD) and non-selection commands (Open, Save,
        Undo, Settings) stay in the menu bar alone. The guards mirror what
        the commands themselves enforce: Rename File and Credit Pages for
        exactly one file, and every metadata edit or repair only when the
        selection holds a file that is already a real CBZ (rows still waiting
        for Convert to CBZ are read-only)."""
        a = self.actions_
        one = len(self._selected_rows) == 1
        # Nothing selected means "all loaded files" for every command (that is
        # what _target_books does), so the editing entries stay offered then.
        editable = bool(self._editable_selected_rows()) or not self._selected_rows
        items: list = [Separator()]
        if one:
            items.append(a["preview"])
        if one and not self.books[self._selected_rows[0]].load_error:
            items.append(a["rename_file"])
        if self._selected_rows:
            items.append(a["move_to_folder"])
        items.append(Separator())
        # Every per-file lookup, so none of them needs a trip to the menu
        # bar. "Compare Library with GCD" is a whole-library report, not a
        # lookup on the selection, so it stays in the menu bar only.
        if editable:
            items.append(look_up_submenu([
                a[key] for key in (
                    "comicvine_lookup", "gcd_lookup", "gcd_local_lookup",
                    "comicrack_lookup", "bedetheque_lookup", "manga_lookup",
                )
            ]))
        organize: list = [a["rename_export_move"]]
        if editable:
            organize.extend([a["parse_filename"], a["read_filename_tags"]])
        if self._editable_selected_rows():
            organize.append(a["number_issues"])
        if one and self._editable_selected_rows():
            organize.append(a["credit_pages"])
        items.append(Submenu("&Organize", organize))
        if editable:
            items.append(Submenu("Bulk &Edit", [a["search_replace"], a["change_case"], a["auto_number"]]))
            items.append(Submenu("Re&pair", [
                a["validate"], a["resize_images"], a["tag_low_res"],
                a["remove_credit_pages"], a["clean_contents"],
            ]))
        items.append(Separator())
        items.append(a["redact"])
        # Deliberately checks self._selected_rows directly, not the
        # `_books` param (which falls back to "every loaded book" when
        # nothing's selected) -- Convert only makes sense against a genuine
        # selection.
        selected_unconverted = [
            self.books[r] for r in self._selected_rows if self.books[r].needs_conversion
        ]
        if selected_unconverted:
            items.append(MenuAction(
                "convert_selected", f"Convert {len(selected_unconverted)} File(s) to CBZ",
                lambda: self.convert_books_to_cbz(selected_unconverted),
            ))
        if self._selected_rows:
            items.append(Separator())
            items.append(a["delete_files"])
        return items  # Remove from List: File menu only (the Delete key asks which)

    def _context_menu_books(self) -> list[CbzBook]:
        """What the right-click menu is about: the selected files -- including
        rows still waiting for Convert to CBZ (they need the menu most, and
        _target_books() leaves them out, which used to make a right-click on
        an unconverted row show no menu at all) -- or, with nothing selected,
        every loaded file."""
        selected = [self.books[r] for r in self._selected_rows if r < len(self.books)]
        return selected or self._target_books()

    def _show_table_context_menu(self, pos) -> None:
        # Selection-fix, and the generic Open Containing Folder/Copy
        # Path actions, are handled by the shared helper.
        self._commit_current_edits()  # a pending panel edit counts as an unsaved change in "Save Selected (N)"
        show_table_context_menu(
            self, self.table, pos,
            get_selected_items=self._context_menu_books,
            get_path=lambda book: book.path,
            extra_items=self._context_menu_items,
            save_selected=self.save_selected_books,
            is_dirty=lambda book: book.dirty and not book.load_error,
        )

    def save_selected_books(self, books: list[CbzBook]) -> None:
        """Right-click > Save Selected (N): the same save path as File > Save All (progress, failure box,
        status), for just these changed files."""
        self._commit_current_edits()
        wanted = {id(book) for book in books}
        rows = [i for i, book in enumerate(self.books) if id(book) in wanted and book.dirty]
        if rows:
            self._save_rows(rows)

    # ------------------------------------------------------------------
    # Loading files
    # ------------------------------------------------------------------

    def load_files_dialog(self) -> None:
        start_dir = app_settings.load_last_directory()
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Open Files", start_dir,
            "Comic Book Archives (*.cbz *.cbr *.cbt *.cb7 *.epub);;All Files (*)",
        )
        if paths:
            app_settings.save_last_directory(paths[0])
            self._load_paths(paths)

    def _include_subfolders(self) -> bool:
        """What the Include Subfolders checkbox shows right now. Open Folder and Refresh List follow the box,
        not the saved setting: when the settings file can't be written (the exe in a read-only folder), the
        saved value stays "on" and unticking the box used to change nothing."""
        return self.actions_["include_subfolders"].isChecked()

    def load_folder_dialog(self) -> None:
        start_dir = app_settings.load_last_directory()
        folder = QFileDialog.getExistingDirectory(self, "Open Folder", start_dir)
        if not folder:
            return
        app_settings.save_last_directory(folder)
        recursive = self._include_subfolders()
        paths = run_busy(self, "Looking for comic files...", comic_files_in_folder, folder, recursive)
        if not paths:
            QMessageBox.information(
                self, "No Files Found",
                "No .cbz, .cbr, .cbt, .cb7 or .epub files were found in that folder"
                + (" or its subfolders." if recursive else " (File > Include Subfolders is off)."),
            )
            return
        self._load_paths(paths)

    def _prompt_convert_foreign_archives(self, paths: list[str]) -> tuple[str, str]:
        """If `paths` contains any file needing conversion (a CBR/CBT/
        CB7, or a mislabeled archive -- see CbzBook.needs_conversion),
        asks once for the whole batch what to do with them: convert now,
        add them to the list unconverted (read-only rows, converted
        later from the table), or skip them. Returns (choice, delete),
        choice one of FOREIGN_CONVERT / FOREIGN_UNCONVERTED /
        FOREIGN_SKIP, originals = what happens to the originals after a
        verified conversion (a policy `originals` value: quarantine,
        recycle or keep; its box starts on the saved policy and applies
        to this load only). (FOREIGN_CONVERT, keep) when nothing in
        the batch needs converting, since there's nothing to ask."""
        foreign = [p for p in paths if path_needs_conversion(p)]
        if not foreign:
            return FOREIGN_CONVERT, ORIGINALS_KEEP

        shown = "\n".join(f"  {os.path.basename(p)}" for p in foreign[:10])
        if len(foreign) > 10:
            shown += f"\n  ...and {len(foreign) - 10} more"

        policy = app_settings.load_conversion_policy()
        originals_box = QComboBox()
        originals_box.addItem("Original afterwards: move it to a quarantine folder (undo log)", ORIGINALS_QUARANTINE)
        originals_box.addItem("Original afterwards: send it to the Recycle Bin", ORIGINALS_RECYCLE)
        originals_box.addItem("Original afterwards: keep it where it is", ORIGINALS_KEEP)
        originals_box.setCurrentIndex(max(0, originals_box.findData(policy.originals)))
        # The app's own "remember" box, not offer_conversion's remember_key/remember: that one is a per-folder
        # "Don't ask again" recorded on Convert or Skip, while this one is the global Preferences > Conversion
        # setting, recorded on Convert Now or Add Unconverted and never on Skip.
        remember_checkbox = QCheckBox(
            "Remember Convert Now / Add Unconverted for later loads (Tools > Preferences > Conversion)"
        )
        remember_checkbox.setToolTip(
            "Remembers ONLY whether CBR/CB7/CBT/EPUB files are converted on load (the conversion policy's Open choice). "
            "Skip is never remembered; the original choice above applies to this load only, and resizing is "
            "never switched on here."
        )
        answer = offer_conversion(
            self, foreign, loaded_count=0, kind_label="CBZ", target_label="CBZ",
            text=(
                f"{len(foreign)} file(s) aren't real CBZ files -- this app only "
                f"edits CBZ (ZIP) archives:\n\n{shown}\n\n"
                "Convert them now, or add them to the list unconverted and "
                "convert later from the table (right-click > Convert to CBZ)?"
            ),
            title="Convert to CBZ?",
            yes_text="Convert Now",
            no_text="Skip",
            extra_buttons=[("Add Unconverted", FOREIGN_UNCONVERTED)],
            default=FOREIGN_UNCONVERTED,
            options=[originals_box, remember_checkbox],
        )
        if answer == CONVERT_OFFER_YES:
            choice = FOREIGN_CONVERT
        elif answer == FOREIGN_UNCONVERTED:
            choice = FOREIGN_UNCONVERTED
        else:
            return FOREIGN_SKIP, ORIGINALS_KEEP

        if remember_checkbox.isChecked():
            # Only the convert-or-not answer (the policy's Open choice): never the originals or resize settings.
            policy.on_open = ON_OPEN_AUTO if choice == FOREIGN_CONVERT else ON_OPEN_NEVER
            app_settings.save_conversion_policy(policy)
        return choice, (originals_box.currentData() if choice == FOREIGN_CONVERT else ORIGINALS_KEEP)

    def _resolve_foreign_choice(self, paths: list[str]) -> tuple[str, str]:
        """What _load_paths() does with files needing conversion, per
        Tools > Preferences > Conversion (the conversion policy's Open choice): list them
        unconverted (Never, the default for an existing install), convert them without
        asking (Automatically), or ask. Returns (choice, what to do with the originals:
        a policy `originals` value)."""
        policy = app_settings.load_conversion_policy()
        if policy.on_open == ON_OPEN_ASK:
            return self._prompt_convert_foreign_archives(paths)
        if policy.on_open == ON_OPEN_AUTO:
            return FOREIGN_CONVERT, policy.originals
        return FOREIGN_UNCONVERTED, ORIGINALS_KEEP

    def _resize_for_convert(self, file_count: int) -> ResizeOptions | None:
        """Whether this batch of conversions also resizes the pages, and how: asked ONCE
        per batch, never per file. Tools > Preferences > Conversion decides: Always
        resizes with the saved Resize defaults, Never doesn't, Ask shows the one
        question (gui/convert_resize_dialog.py), whose "Don't ask again" box turns the
        clicked button into Always/Never (and says so in the status bar). Returns the
        options, or None for no resize."""
        saved = app_settings.load_resize_on_convert()
        if saved == app_settings.RESIZE_ON_CONVERT_YES:
            return app_settings.load_resize_options()
        if saved == app_settings.RESIZE_ON_CONVERT_NO:
            return None
        dialog = ConvertResizeDialog(file_count, app_settings.load_resize_options(), self)
        dialog.exec()
        if dialog.resize_pages:
            app_settings.save_resize_options(dialog.options())  # what was edited here is kept
        if dialog.remember():
            app_settings.save_resize_on_convert(
                app_settings.RESIZE_ON_CONVERT_YES if dialog.resize_pages else app_settings.RESIZE_ON_CONVERT_NO
            )
            self.statusBar().showMessage(
                f"Later conversions will {'always' if dialog.resize_pages else 'never'} resize pages without asking "
                "(Tools > Preferences > Conversion changes it).", 12000,
            )
        return dialog.options() if dialog.resize_pages else None

    def _convert_path(
        self, path: str, delete_original: bool, errors: list[str], resize: ResizeOptions | None = None
    ) -> str | None:
        """Converts one file to a real .cbz (see core/foreign_archive_convert.py
        -- the method follows the file's real content, and the result is
        verified before this returns). A ".cbz" that's really a RAR/7z/tar
        is first renamed to its true extension, so the converted file can
        take the .cbz name. `delete_original` is what happens to the source
        afterwards: a policy `originals` value (quarantine / recycle / keep;
        the old True / False mean Recycle Bin / keep) -- never permanently
        deleted, and never if anything failed. Returns the new path, or None (with the reason
        appended to `errors`). With `resize`, the pages are resized in the same pass
        (see convert_to_cbz)."""
        name = os.path.basename(path)
        source = path
        try:
            if os.path.splitext(path)[1].lower() == ".cbz":
                source = relabel_mislabeled_cbz(path)
            new_path = self._convert_file(source, resize)
        except ConversionCancelled:
            # Not an error: the user stopped it (the run's Cancel flag ends the
            # batch). Nothing half-written is left; only the name needs undoing.
            self._restore_relabeled(source, path, name, errors)
            return None
        except ForeignArchiveConversionError as exc:
            errors.append(f"{name}: {exc}")
            self._restore_relabeled(source, path, name, errors)
            return None
        history.note_conversion(path, new_path)  # History entries of the old name follow the new .cbz
        # Only now, after convert_to_cbz verified the result (it opens, same page count), is the original touched.
        try:
            conversion_originals.dispose_original(
                source, new_path, delete_original, app_settings.load_conversion_policy(), _trash_retrying)
        except (TrashError, OSError) as exc:
            errors.append(f"{name}: converted to CBZ successfully, but the original was kept: {exc}")
        return new_path

    @staticmethod
    def _restore_relabeled(source: str, path: str, name: str, errors: list[str]) -> None:
        """Undoes the relabel of a mislabeled ".cbz" after a failed or cancelled
        conversion, or the file stays under a name the table row (still holding
        `path`) doesn't know."""
        if source == path:
            return
        try:
            os.rename(source, path)
        except OSError as rename_exc:
            errors.append(f"{name}: could not restore its name from {os.path.basename(source)}: {rename_exc}")

    def _convert_file(self, source: str, resize: ResizeOptions | None = None) -> str:
        """convert_to_cbz(source) on a worker thread under a progress dialog
        (gui/conversion_progress.py): the batch's own dialog when one is
        running, else a dialog just for this file. Raises what convert_to_cbz
        raises, ConversionCancelled included."""
        extra = {} if resize is None else {"resize": resize}
        run = self._conversion_run
        if run is not None:
            return run.convert(convert_to_cbz, source, **extra)
        with ConversionRun(self, 1) as single:
            single.begin(0, f"Converting: {os.path.basename(source)}")
            return single.convert(convert_to_cbz, source, **extra)

    def _convert_for_redact(
        self, source: str, output_path: str | None = None, resize: ResizeOptions | None = None
    ) -> str:
        """The Convert step of Redact: same worker thread and dialog, one file at a time."""
        extra = {} if resize is None else {"resize": resize}
        with ConversionRun(self, 1) as single:
            single.begin(0, f"Converting: {os.path.basename(source)}")
            return single.convert(convert_to_cbz, source, output_path=output_path, **extra)

    def _run_conversions(self, items: list, step, label_for) -> bool:
        """run_with_progress() for batches that convert files: one dialog with
        the current file's name, "n of m", a byte-level bar and Cancel, the
        conversions themselves on a worker thread. False if Cancel stopped it."""
        with ConversionRun(self, len(items)) as run:
            self._conversion_run = run
            try:
                return run.process(items, step, label_for)
            finally:
                self._conversion_run = None

    def _load_paths(self, paths: list[str]) -> None:
        # A file already in the list (or named twice in this batch) is not listed again: two rows for one
        # file would let an edit on one copy show up on the wrong row.
        seen = {os.path.normcase(os.path.abspath(b.path)) for b in self.books}
        fresh: list[str] = []
        already_loaded = 0
        for path in paths:
            key = os.path.normcase(os.path.abspath(path))
            if key in seen:
                already_loaded += 1
                continue
            seen.add(key)
            fresh.append(path)
        paths = fresh
        errors: list[str] = []
        choice, should_delete = self._resolve_foreign_choice(paths)
        foreign_count = sum(1 for p in paths if path_needs_conversion(p))
        # Converting while loading: one question per batch -- resize the pages in the same step?
        resize = self._resize_for_convert(foreign_count) if choice == FOREIGN_CONVERT and foreign_count else None

        already_converted: list[str] = []
        recent_skipped: list[str] = []
        recent_minutes = app_settings.load_conversion_policy().recent_minutes
        listed = {os.path.normcase(os.path.abspath(p)) for p in paths} | {
            os.path.normcase(os.path.abspath(b.path)) for b in self.books
        }

        def _step(path: str, _index: int) -> None:
            resolved_path = path
            if path_needs_conversion(path):
                if choice == FOREIGN_SKIP:
                    return  # declined for this whole batch -- skip, don't load
                if choice == FOREIGN_CONVERT and conversion_originals.is_recent(path, recent_minutes):
                    # Modified a moment ago (the policy's "leave recent files" rule): maybe still being written.
                    # Listed unconverted instead; Convert to CBZ from the table converts it later.
                    recent_skipped.append(os.path.basename(path))
                elif choice == FOREIGN_CONVERT:
                    existing = _existing_conversion(path)
                    if existing is not None:
                        # A .cbz of that name is already there (converted earlier): use it instead of
                        # failing; the original is left alone. Not listed twice if it is in the list.
                        already_converted.append(os.path.basename(path))
                        if os.path.normcase(os.path.abspath(existing)) in listed:
                            return
                        resolved_path = existing
                    else:
                        resolved_path = self._convert_path(path, should_delete, errors, resize)
                        if resolved_path is None:
                            return
                # FOREIGN_UNCONVERTED: listed as-is, read-only
            book = CbzBook(resolved_path)
            if book.load_error:
                errors.append(f"{os.path.basename(resolved_path)}: {book.load_error}")
            self.books.append(book)
            self._add_table_row(book)

        if choice == FOREIGN_CONVERT and any(path_needs_conversion(p) for p in paths):
            # Converting while loading: a worker thread and its own dialog, even
            # for a single file (see _run_conversions).
            self._run_conversions(
                paths, _step,
                lambda p: f"{'Converting' if path_needs_conversion(p) else 'Loading'}: {os.path.basename(p)}",
            )
        else:
            run_with_progress(self, paths, _step, "Loading files...", threshold=LOAD_PROGRESS_THRESHOLD)

        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed to Load", wrapped_errors(errors))

        # Newly loaded files were just appended to the end of the table
        # above -- if a column sort is currently active, keep it applied
        # rather than letting new arrivals silently break it (this also
        # covers Refresh List and Convert to CBZ/Resize Images' "load
        # the result back in" calls, all of which route through here).
        if self._sort_key:
            self._commit_current_edits()  # while the selected row numbers still point at the right books
            self._selected_rows = []  # the rebuild below clears the selection (see _on_header_clicked)
            if self._sort_key == "size":
                self._ensure_page_sizes(self.books)
            self.books.sort(
                key=lambda book: self._sort_key_for(book, self._sort_key), reverse=not self._sort_ascending
            )
            self._rebuild_table()

        self._show_idle_panel()
        self._update_status()
        if already_loaded:
            self.statusBar().showMessage(f"{already_loaded} file(s) were already loaded and were not added again.", 12000)
        elif recent_skipped:
            self.statusBar().showMessage(
                f"{len(recent_skipped)} file(s) were modified in the last {recent_minutes} minute(s), so they were "
                "listed unconverted (right-click > Convert to CBZ converts them).", 12000,
            )
        elif already_converted:
            self.statusBar().showMessage(
                f"{len(already_converted)} file(s) already had a .cbz of the same name: that one was used "
                "instead of converting again, and the originals are untouched.", 12000,
            )

    def _add_table_row(self, book: CbzBook) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        self._refresh_table_row(row, book)

    @staticmethod
    def _status_text(book: CbzBook) -> str:
        if book.load_error:
            return book.load_error
        if book.needs_conversion:
            return NEEDS_CONVERSION_STATUS
        if book.page_count_mismatch:
            return "Page count mismatch"
        if book.dirty:
            # A fresh validation scan marks the book unsaved (its stamp is
            # pending); keep its result visible.
            return f"Modified · {book.stamp_text()}" if book.stamp_only_dirty and book.stamp_text() else "Modified"
        # Validate / Fix Issues: the stamp (status + when) in place of the
        # unscanned "OK"; a stale one says so.
        return book.stamp_text() or "OK"

    def _refresh_edited_row(self, book: CbzBook) -> None:
        """After an edit that changed `book`'s metadata behind the panel's
        back (Search/Replace, Case Conversion, numbering, Validate & Fix):
        refresh its row and, if it's the one file selected, reload the
        panel -- otherwise the panel keeps the old values and the next
        row change writes them back over the edit (_commit_current_edits
        writes every field). Found 2026-09-29: a single-file
        Search/Replace was silently undone that way."""
        row = self.books.index(book)
        self._refresh_table_row(row, book)
        if self._selected_rows == [row]:
            self._show_book_in_panel(book, f"{book.actual_page_count} page(s)")

    def _refresh_table_row(self, row: int, book: CbzBook) -> None:
        status = self._status_text(book)

        name_item = QTableWidgetItem(os.path.basename(book.path))
        # Only an already-decoded icon here, never a decode request --
        # see _load_cover_icons_for_rows().
        cached = self._cover_icons.get_cached_icon(book, self._cover_source.get(book))
        name_item.setIcon(cached if cached is not None else QIcon())
        self.table.setItem(row, self._col_index["filename"], name_item)
        self.table.setItem(row, self._col_index[PATH_KEY], PathTableWidgetItem(book.path))  # folder; full path tooltip
        ext_item = QTableWidgetItem(extension_label(book.path, book.container))
        if book.needs_conversion:
            ext_item.setToolTip(
                "Listed read-only: this app only edits real CBZ (ZIP) files. "
                "Use Convert to CBZ (right-click, or the Repair menu)."
            )
        self.table.setItem(row, self._col_index["ext"], ext_item)
        pages_text = "" if book.needs_conversion and not book.page_names else str(book.actual_page_count)
        self.table.setItem(row, self._col_index["pages"], QTableWidgetItem(pages_text))
        self.table.setItem(row, self._col_index["filesize"], QTableWidgetItem(_format_file_size(book.path)))
        status_item = QTableWidgetItem(status)
        stamp = book.stamp
        if stamp is not None and not book.load_error and not book.needs_conversion:
            note = {True: "The archive's pages changed since this scan.",
                    None: "Can't tell whether the pages changed since this scan."}.get(book.stamp_stale, "")
            status_item.setToolTip(stamp.tooltip(note))
        if book.load_warning and not book.load_error:
            status_item.setToolTip("\n\n".join(filter(None, [status_item.toolTip(), book.load_warning])))
        self.table.setItem(row, self._col_index["status"], status_item)
        # Only already-measured sizes here, never a scan -- see
        # _load_lazy_cells_for_rows().
        self.table.setItem(row, self._col_index["size"], QTableWidgetItem())
        self.table.setItem(row, self._col_index["credit"], QTableWidgetItem())
        stats = self._page_sizes.get_cached(book, self._size_source.get(book))
        credit_scan = self._credit_scanner.get_cached(book, self._size_source.get(book))
        # Every other column is a plain ComicInfo field -- one shared
        # loop covers all of them (title/series/number plus every field
        # only reachable as a column once you turn it on; see
        # DEFAULT_HIDDEN_COLUMNS) instead of hand-listing each one.
        for attr in _FIELD_LABELS:
            value = getattr(book.metadata, attr, "")
            self.table.setItem(row, self._col_index[attr], QTableWidgetItem(value))

        self._apply_row_status_color(row, book)
        if stats is not None:
            self._set_size_cell(row, book, stats)
        if credit_scan is not None:
            self._set_credit_cell(row, book, credit_scan)

    def _credit_matches_for(self, book: CbzBook) -> list | None:
        scan = self._credit_scanner.get_cached(book, self._size_source.get(book))
        return None if scan is None else credit_matches(scan, self._known_credits)

    def _set_credit_cell(self, row: int, book: CbzBook, scan) -> None:
        """"last page" / "page 1" / "2 pages" in red when the book's
        first or last pages match a learned credit page; blank otherwise."""
        item = self.table.item(row, self._col_index["credit"])
        if item is None:
            return
        matches = credit_matches(scan, self._known_credits)
        if not matches:
            item.setText("")
            item.setToolTip("")
            item.setData(Qt.ItemDataRole.BackgroundRole, None)
            if not book.needs_conversion:
                item.setData(Qt.ItemDataRole.ForegroundRole, None)
            return
        last = len(book.page_names) - 1
        if len(matches) == 1:
            item.setText("last page" if matches[0].index == last else f"page {matches[0].index + 1}")
        else:
            item.setText(f"{len(matches)} pages")
        item.setToolTip("Known scanner credit page(s):\n" + "\n".join(
            f"page {m.index + 1}: {m.name}" for m in matches
        ) + "\n\nRepair > Remove Credit Pages... removes them.")
        item.setBackground(CREDIT_PAGE_COLOR)
        item.setForeground(HIGHLIGHT_TEXT_COLOR)

    def _on_credit_scan_ready(self, book: CbzBook, scan) -> None:
        try:
            row = self.books.index(book)
        except ValueError:
            return
        if self._credit_scanner.get_cached(book, self._size_source.get(book)) is scan:
            self._set_credit_cell(row, book, scan)

    def _refresh_all_credit_cells(self) -> None:
        """After learning/forgetting a page: re-check every row from the
        cached scans -- no rescan needed (see __init__)."""
        for row, book in enumerate(self.books):
            scan = self._credit_scanner.get_cached(book, self._size_source.get(book))
            if scan is not None:
                self._set_credit_cell(row, book, scan)

    def _set_size_cell(self, row: int, book: CbzBook, stats: PageSizeStats) -> None:
        """Fills the Size cell: typical single-page width, colored by
        band (see core/page_dimensions.py), with the full breakdown as a
        tooltip. Applied after the row tint so the band color stays
        visible on a modified row -- but not on a failed one, where the
        red "this file is broken" tint matters more."""
        item = self.table.item(row, self._col_index["size"])
        if item is None:
            return
        width = stats.representative_width
        item.setText(f"{width}px" if width is not None else "?")
        item.setToolTip(stats.describe())
        category = stats.category
        if category is not None and not book.load_error:
            item.setBackground(SIZE_CATEGORY_COLORS[category])
            item.setForeground(HIGHLIGHT_TEXT_COLOR)

    def _apply_row_status_color(self, row: int, book: CbzBook) -> None:
        """Tints every cell in the row so a problem file (failed to
        load) or an unsaved change (dirty, or a page-count mismatch
        that'll be corrected on save) is visible at a glance across the
        whole row -- matching epub/mp3/video's own row-tinting via
        redactor_common.gui.colors, which this app never had at all
        until now (its Status column was plain text only)."""
        if book.load_error:
            color = ERROR_COLOR
        elif book.needs_conversion:
            color = None  # untinted, but greyed text -- see below
        elif book.dirty or book.page_count_mismatch:
            color = DIRTY_COLOR
        elif book.scan_status() == SCAN_ISSUES:
            color = SAVE_FAILED_COLOR  # a current validation scan found something left to fix
        else:
            color = None

        for col in range(self.table.columnCount()):
            item = self.table.item(row, col)
            if item is None:
                continue
            if color is not None:
                item.setBackground(color)
                item.setForeground(HIGHLIGHT_TEXT_COLOR)
            elif book.needs_conversion and not book.load_error:
                item.setData(Qt.ItemDataRole.BackgroundRole, None)
                item.setForeground(UNCONVERTED_TEXT_COLOR)
            else:
                # Clear any override entirely (pass None, not an empty
                # QBrush -- QBrush()'s default color is black, which
                # would silently force black text regardless of theme).
                item.setData(Qt.ItemDataRole.BackgroundRole, None)
                item.setData(Qt.ItemDataRole.ForegroundRole, None)

    # ------------------------------------------------------------------
    # Selection / editing
    # ------------------------------------------------------------------

    def _on_selection_changed(self) -> None:
        self._commit_current_edits()
        self._selected_rows = sorted(index.row() for index in self.table.selectionModel().selectedRows())
        editable_rows = self._editable_selected_rows()
        self._update_selection_actions()

        if not editable_rows:
            # Nothing selected: the panel edits every loaded file (see
            # _show_idle_panel). Or only rows waiting for Convert to CBZ are
            # selected (read-only -- see CbzBook.needs_conversion): panel off.
            self._show_idle_panel()
            if self._selected_rows:
                self.statusBar().showMessage(
                    "Selected file(s) need converting before they can be edited -- "
                    "right-click > Convert to CBZ."
                )
            return

        self.panel.set_enabled(True)
        if len(self._selected_rows) == 1:
            book = self.books[self._selected_rows[0]]
            self.panel.set_bulk_mode(0)
            page_count_text = f"{book.actual_page_count} page(s)"
            if book.page_count_mismatch:
                page_count_text += f" -- ComicInfo.xml says {book.metadata.page_count}, will be corrected on save"
            self._show_book_in_panel(book, page_count_text)
        else:
            self._release_pages()
            self.panel.set_bulk_mode(len(editable_rows))
        self._update_apply_bulk_edit_action()

    def _editable_selected_rows(self) -> list[int]:
        """Selected rows minus any still waiting for Convert to CBZ --
        what every metadata edit/save acts on. (Remove Files, Rename
        File and Convert to CBZ itself use the full selection.)"""
        return [
            row for row in self._selected_rows
            if row < len(self.books) and not self.books[row].needs_conversion
        ]

    def _update_selection_actions(self) -> None:
        """Enables Metadata > Credit Pages (exactly one editable file) and
        Number Issues (any editable selection) to match the selection."""
        editable = self._editable_selected_rows()
        self.actions_["credit_pages"].setEnabled(len(self._selected_rows) == 1 and len(editable) == 1)
        self.actions_["number_issues"].setEnabled(bool(editable))

    def open_page_reader(self) -> None:
        """File > Preview...: a separate, non-modal, read-only page reader for
        the ONE selected comic (see gui/page_reader_dialog.py)."""
        if len(self._selected_rows) != 1:
            self.statusBar().showMessage("Preview works on one comic: select exactly one row.", 8000)
            return
        from gui.page_reader_dialog import PageReaderDialog

        reader = PageReaderDialog(self.books[self._selected_rows[0]], self)
        reader.show()

    def _credit_pages_for_selection(self) -> None:
        if len(self._selected_rows) == 1 and self._editable_selected_rows():
            self.open_credit_pages_dialog(self.books[self._selected_rows[0]])
        else:
            self.statusBar().showMessage("Credit Pages works on one CBZ file: select exactly one row.", 8000)

    def _number_issues_for_selection(self) -> None:
        rows = self._editable_selected_rows()
        if rows:
            self._quick_number_issues([self.books[r] for r in rows])
        else:
            self.statusBar().showMessage(f"Number Issues: {self._no_targets_message('number')[1]}", 8000)

    def _show_idle_panel(self) -> None:
        """The panel's state when no single file is being shown: with files
        loaded and NOTHING selected it is enabled and edits every loaded
        file (the same 'nothing selected = every loaded book' rule as every
        other action, _target_books); otherwise it is off. Typed text is
        kept while the loaded count changes."""
        count = 0 if self._selected_rows else len(self._target_books())
        if self._selected_rows and self._editable_selected_rows():
            return  # a real selection owns the panel; _on_selection_changed set it up
        self._release_pages()
        if count:
            if self.panel.apply_all_mode:
                self.panel.set_all_count(count)
            else:
                self.panel.set_enabled(True)
                self.panel.set_bulk_mode(count, all_mode=True)
        else:
            self.panel.set_enabled(False)
        self._update_apply_bulk_edit_action()

    def _apply_scope_count(self) -> int:
        """How many files Apply would write to right now (0 = none)."""
        if not self.panel.bulk_mode:
            return 0
        if self.panel.apply_all_mode:
            return len(self._target_books())
        return len(self._editable_selected_rows())

    def _update_apply_bulk_edit_action(self) -> None:
        count = self._apply_scope_count()
        action = self.actions_["apply"]
        if self.panel.apply_all_mode and count:
            action.setText(f"&Apply to All {count} Files")
            action.setEnabled(True)
        elif count:
            set_apply_count(action, count)
        else:
            action.setText(labels.apply_to_selected(None))
            action.setEnabled(False)

    def _commit_current_edits(self) -> None:
        """Writes the panel's pending edits into whichever book(s) were
        selected *before* the selection changes (or before a save,
        export, sort, lookup...) -- otherwise an in-progress edit is
        silently discarded the instant the user clicks a different row.
        One file selected: the panel's values go into that book. Two or
        more selected (bulk mode): the typed fields are applied to the
        selected editable books exactly as the Apply button would (one
        undo entry, dirty flags), without its "Nothing to Apply" box --
        Apply is a shortcut, no longer a requirement (decided
        2026-11-04). Never in "apply all" mode (nothing selected): that
        would write to every loaded file without Apply's confirmation,
        so there the typed values wait for the explicit Apply."""
        if len(self._selected_rows) > 1:
            if self.panel.bulk_mode and not self.panel.apply_all_mode and self.panel.bulk_changed_fields():
                books = [self.books[row] for row in self._editable_selected_rows()]
                if books and self._write_bulk_fields(books, all_mode=False):
                    self.statusBar().showMessage(f"Applied pending edits to {len(books)} files", 8000)
            return
        if len(self._selected_rows) != 1:
            return
        row = self._selected_rows[0]
        if row >= len(self.books) or self.books[row].needs_conversion:
            return
        self.panel.apply_to_metadata(self.books[row].metadata)

    def _on_fields_changed(self) -> None:
        if len(self._selected_rows) != 1:
            return  # bulk mode: applied by Apply, or by _commit_current_edits when the selection changes
        row = self._selected_rows[0]
        self.books[row].dirty = True
        self._refresh_table_row(row, self.books[row])

    def _apply_bulk_edit(self) -> None:
        """The Apply button: the panel's typed fields to the selected
        files, or to every loaded file when nothing is selected (asking
        first above APPLY_ALL_CONFIRM_ABOVE). The writing itself is
        _write_bulk_fields, shared with _commit_current_edits."""
        if not self.panel.bulk_mode:
            return
        changed_fields = self.panel.bulk_changed_fields()
        if not changed_fields:
            QMessageBox.information(self, "Nothing to Apply", "No fields were filled in.")
            return

        all_mode = self.panel.apply_all_mode
        if all_mode:
            target_books = self._target_books()  # nothing selected = every loaded file
        else:
            target_books = [self.books[row] for row in self._editable_selected_rows()]
        if not target_books:
            self._tell_no_targets("")
            return
        if all_mode and len(target_books) > APPLY_ALL_CONFIRM_ABOVE:
            names = ", ".join(attr.replace("_", " ").title() for attr in changed_fields)
            reply = QMessageBox.question(
                self,
                "Apply to All Files",
                f"No file is selected, so this will write to ALL {len(target_books)} loaded files:\n\n"
                f"{names}\n\nContinue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        if self._write_bulk_fields(target_books, all_mode) and all_mode:
            self.statusBar().showMessage(f"Applied to all {len(target_books)} files")

    def _write_bulk_fields(self, target_books: list[CbzBook], all_mode: bool) -> bool:
        """Writes the panel's typed bulk fields into `target_books` (after
        the overwrite review): one undo entry, dirty flags, rows refreshed,
        fields cleared for another round. No questions of its own -- the
        callers decide whether to ask. False if the user cancelled the
        overwrite review."""
        changed_fields = self.panel.bulk_changed_fields()
        metadata_changes = {i: dict(changed_fields) for i in range(len(target_books))}
        metadata_changes = self._resolve_overwrite_conflicts(target_books, metadata_changes)
        if metadata_changes is None or not any(metadata_changes.values()):
            return False  # cancelled, or every row unticked: nothing to write, keep what was typed

        self._push_undo("Bulk edit", target_books)
        for i, fields in metadata_changes.items():
            book = target_books[i]
            for attr, value in fields.items():
                setattr(book.metadata, attr, value)
            book.dirty = True
            self._refresh_table_row(self.books.index(book), book)

        self.panel.set_bulk_mode(len(target_books), all_mode=all_mode)  # clears the fields, ready for another round
        self._update_apply_bulk_edit_action()
        self._update_status()
        return True

    def _toggle_panel(self) -> None:
        self._panel_collapser.toggle()
        collapsed = self._panel_collapser.is_collapsed()
        self.panel.collapse_toggle_btn.set_collapsed(collapsed)
        # Keep View > Show Metadata Panel's tick in step, whichever control was used.
        shown = self.actions_.get("show_metadata_panel")
        if shown is not None:
            shown.setChecked(not collapsed)

    def _set_panel_shown(self, shown: bool = True) -> None:
        """View > Show Metadata Panel: the same collapse/restore as the toolbar's Panel button."""
        if self._panel_collapser.is_collapsed() == shown:
            self._toggle_panel()

    # ------------------------------------------------------------------
    # Undo -- in-memory metadata/dirty-flag edits only (bulk edits,
    # lookups, Parse Filename, Search/Replace, Case Conversion).
    # Deliberately excludes physical file operations (Rename/Export,
    # Save, filename-field Search/Replace) -- see
    # redactor_common.core.undo's own module docstring for why.
    # ------------------------------------------------------------------

    @staticmethod
    def _snapshot_book(book: CbzBook) -> dict:
        return {"metadata": copy.deepcopy(book.metadata), "dirty": book.dirty}

    @staticmethod
    def _restore_book(book: CbzBook, snapshot: dict) -> None:
        # A scan isn't an undoable edit: undo keeps the book's current stamp
        # (and stays dirty while that stamp is still unsaved).
        stamp_changed = book.metadata.scan_stamp != snapshot["metadata"].scan_stamp
        scan_stamp = book.metadata.scan_stamp
        book.metadata = snapshot["metadata"]
        book.metadata.scan_stamp = scan_stamp
        # Values that differ from what is on disk (a Save came after the edit being undone) are unsaved
        # changes whatever the snapshot's flag says: the file still holds the newer values.
        baseline = getattr(book, "baseline", None)
        differs_from_disk = bool(baseline) and history.fields_text(book.metadata) != baseline
        book.dirty = snapshot["dirty"] or stamp_changed or differs_from_disk
        book.stamp_only_dirty = stamp_changed and not snapshot["dirty"] and not differs_from_disk

    def _push_undo(self, label: str, books: list[CbzBook]) -> None:
        """Call BEFORE mutating `books`, to capture their pre-change
        state."""
        self.undo_manager.push(label, books, self._snapshot_book)
        self._update_undo_action()
        self._update_redo_action()  # push() clears any pending redo

    def _update_undo_action(self) -> None:
        can_undo = self.undo_manager.can_undo()
        self.actions_["undo"].setEnabled(can_undo)
        label = self.undo_manager.peek_label()
        self.actions_["undo"].setText(f"&Undo {label}" if label else "&Undo")

    def _update_redo_action(self) -> None:
        can_redo = self.undo_manager.can_redo()
        self.actions_["redo"].setEnabled(can_redo)
        label = self.undo_manager.peek_redo_label()
        self.actions_["redo"].setText(f"&Redo {label}" if label else "&Redo")

    def _apply_undo_affected(self, affected: list[CbzBook]) -> None:
        """Shared tail of undo_last_action()/redo_last_action() -- both
        restore a list of books the same way, they just pull from
        opposite stacks."""
        for book in affected:
            row = self.books.index(book)
            self._refresh_table_row(row, book)
            if self._selected_rows == [row]:
                page_count_text = f"{book.actual_page_count} page(s)"
                self._show_book_in_panel(book, page_count_text)
        self._update_undo_action()
        self._update_redo_action()
        self._update_status()

    def undo_last_action(self) -> None:
        # snapshot_fn passed too (not just restore_fn) so the state
        # being overwritten is captured onto the redo stack first --
        # see redactor_common.core.undo's own docstring.
        self._undo_or_redo(lambda: self.undo_manager.undo(self._restore_book, self._snapshot_book))

    def redo_last_action(self) -> None:
        self._undo_or_redo(lambda: self.undo_manager.redo(self._restore_book, self._snapshot_book))

    def _undo_or_redo(self, step) -> None:
        """Runs undo/redo `step` without losing text typed in the panel but not yet committed: it is
        committed first (a later edit than the step), and put back over the restored book afterwards."""
        book, typed = None, {}
        if len(self._selected_rows) == 1 and self._selected_rows[0] < len(self.books):
            book = self.books[self._selected_rows[0]]
            if book.needs_conversion:
                book = None
        if book is not None:
            before = copy.deepcopy(book.metadata)
            self._commit_current_edits()
            for attr in TAG_TO_ATTR.values():
                if getattr(book.metadata, attr, None) != getattr(before, attr, None):
                    typed[attr] = getattr(book.metadata, attr)
        else:
            self._commit_current_edits()
        affected = step()
        if typed and book is not None and any(b is book for b in affected):
            for attr, value in typed.items():
                setattr(book.metadata, attr, value)
            book.dirty = True
            book.stamp_only_dirty = False
        self._apply_undo_affected(affected)

    # ------------------------------------------------------------------
    # List management: remove / clear / refresh
    # ------------------------------------------------------------------

    def _rebuild_table(self) -> None:
        self.table.setRowCount(0)
        for book in self.books:
            self._add_table_row(book)

    # ------------------------------------------------------------------
    # Sorting -- click a column header
    # ------------------------------------------------------------------

    def _on_header_clicked(self, logical_index: int) -> None:
        """Clicking the same header again reverses direction; clicking a
        different one starts a fresh ascending sort on it, same
        convention as a spreadsheet or Explorer's Details view.

        Sorts self.books itself (then rebuilds the table from it, same
        as _rebuild_table()'s other callers) rather than reordering the
        table's own QTableWidgetItems in place -- see
        _setup_column_persistence()'s comment on why that matters."""
        if logical_index not in self._col_index.values():
            return
        key = self._column_keys[logical_index]

        self._commit_current_edits()
        # Forget the old row numbers BEFORE reordering: _rebuild_table's
        # selectionChanged runs _commit_current_edits again, which would
        # write the panel into whichever book now sits at the old row.
        self._selected_rows = []
        if key == self._sort_key:
            self._sort_ascending = not self._sort_ascending
        else:
            self._sort_key = key
            self._sort_ascending = True

        if key == "size":
            self._ensure_page_sizes(self.books)
        elif key == "credit":
            self._ensure_credit_scans(self.books)
        self.books.sort(key=lambda book: self._sort_key_for(book, key), reverse=not self._sort_ascending)
        self._rebuild_table()

        order = Qt.SortOrder.AscendingOrder if self._sort_ascending else Qt.SortOrder.DescendingOrder
        header = self.table.horizontalHeader()
        header.setSortIndicator(logical_index, order)
        header.setSortIndicatorShown(True)

        # Rebuilding moved every row -- there's no single sensible row
        # left "selected" (the files themselves are still all there,
        # just in a new order), so clear rather than leave a stale
        # highlight sitting on whatever file happens to now occupy that
        # row number.
        self.table.clearSelection()
        self._selected_rows = []
        self._show_idle_panel()

    def _sort_key_for(self, book: CbzBook, key: str) -> tuple[int, float] | str:
        """(0, value) for a field that parses as a number on THIS row
        (sorts numerically -- "2" before "10", not after) or (1, 0.0)
        for one that doesn't (sorts after every numeric value, in
        whichever direction); a plain casefolded string otherwise, for
        ordinary alphabetical (case-insensitive) sorting."""
        if key == "filename":
            raw = os.path.basename(book.path)
        elif key == PATH_KEY:
            return natural_sort_key(folder_of(book.path))  # the same order the Path cell sorts in elsewhere
        elif key == "pages":
            raw = str(book.actual_page_count)
        elif key == "size":
            stats = self._page_sizes.get_cached(book, self._size_source.get(book))
            raw = stats.representative_width if stats is not None else None
        elif key == "credit":
            matches = self._credit_matches_for(book)
            raw = len(matches) if matches is not None else None
        elif key == "filesize":
            raw = _file_size_bytes(book.path)
        elif key == "status":
            raw = self._status_text(book)
        elif key == "ext":
            raw = extension_label(book.path, book.container)
        else:
            raw = getattr(book.metadata, key, "")

        if key in NUMERIC_FILENAME_FIELDS or key in _NUMERIC_SYNTHETIC_COLUMNS:
            try:
                return (0, float(raw))
            except (TypeError, ValueError):
                return (1, 0.0)
        return raw.strip().casefold()

    def _count_dirty(self) -> int:
        return sum(1 for book in self.books if book.dirty)

    def _confirm_discard(self, action_description: str) -> bool:
        reply = QMessageBox.question(
            self,
            "Unsaved Changes",
            f"This will {action_description}. Unsaved changes will be lost. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return reply == QMessageBox.StandardButton.Yes

    def remove_selected(self) -> None:
        """Removes the selected files from this list only -- never
        touches anything on disk (Delete Files does that). Excludes by row index,
        not object identity -- CbzBook is a plain @dataclass, so it has
        a value-based __eq__ (and is therefore unhashable), making a
        set-of-books membership check both wrong (two files with
        identical in-memory state would compare equal) and impossible
        (TypeError: unhashable) rather than just imprecise."""
        if not self._selected_rows:
            self.statusBar().showMessage("Remove from List: select the rows to remove first.", 8000)
            return
        self._commit_current_edits()  # a pending bulk edit counts as unsaved in the question below
        to_remove = set(self._selected_rows)
        # Unsaved edits live only in memory: removing the row loses them (as mp3redactor asks too).
        dirty = sum(1 for i, book in enumerate(self.books) if i in to_remove and book.dirty)
        if dirty and not self._confirm_discard(f"remove {len(to_remove)} file(s) from the list, {dirty} with unsaved edits"):
            return
        self.books = [book for i, book in enumerate(self.books) if i not in to_remove]
        self._selected_rows = []
        self.undo_manager.clear()  # its entries would reference book objects just discarded
        self._update_undo_action()
        self._update_redo_action()
        self._rebuild_table()
        self._show_idle_panel()
        self._update_status()

    def on_delete_key(self) -> None:
        """The Delete key: asks whether the selected comics are to be removed from the list (the files
        stay) or sent to the Recycle Bin. Remove from List is the default button, so Delete then Enter
        never deletes a file. The menu items act at once; this question is only for the key."""
        rows = [r for r in self._selected_rows if r < len(self.books)]
        if not rows:
            self.statusBar().showMessage("Delete: select the comics first.", 6000)
            return
        choice = ask_remove_or_delete(
            self, len(rows), names=[os.path.basename(self.books[r].path) for r in rows], noun="comic",
        )
        if choice == REMOVE:
            self.remove_selected()
        elif choice == DELETE:
            self.delete_files(confirm=False)  # the question above already asked

    def delete_files(self, confirm: bool = True) -> None:
        """Sends the selected comics' files to the Recycle Bin (recoverable, not a permanent delete) and
        removes them from the list. `confirm=False` skips the Yes/No question (the Delete key's own
        question already asked). A comic with unsaved changes is never trashed: it would silently throw
        the edits away, so it is reported as failed and stays in the list."""
        self._commit_current_edits()  # a pending panel edit counts as an unsaved change
        to_delete = [self.books[r] for r in self._selected_rows if r < len(self.books)]
        if not to_delete:
            QMessageBox.information(self, "No comics selected", "Select at least one comic to delete.")
            return
        if confirm:
            preview = "\n".join(f"- {os.path.basename(b.path)}" for b in to_delete[:10])
            if len(to_delete) > 10:
                preview += f"\n...and {len(to_delete) - 10} more"
            reply = QMessageBox.question(
                self,
                "Delete Files (Recycle Bin)?",
                f"Send {len(to_delete)} file(s) to the Recycle Bin?\n\n{preview}\n\n"
                "This removes them from disk (recoverable from the Recycle Bin) "
                "and from this list.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

        deleted: list[CbzBook] = []
        errors: list[tuple[str, str]] = []

        def _trash(book: CbzBook, _i: int) -> None:
            try:
                if book.dirty:
                    raise TrashError("has unsaved changes -- save or discard them first (File > Save All)")
                _trash_retrying(book.path)
                deleted.append(book)
            except TrashError as exc:
                errors.append((book.path, str(exc)))

        # Cancellable: each file is trashed independently, so stopping partway leaves the rest
        # untouched and in the list.
        run_with_progress(
            self, to_delete, _trash, "Deleting files…", threshold=LOAD_PROGRESS_THRESHOLD,
            label_for=lambda book: f"Deleting: {os.path.basename(book.path)}",
        )

        trashed_ids = {id(b) for b in deleted}
        self.books = [b for b in self.books if id(b) not in trashed_ids]
        self._selected_rows = []
        self.undo_manager.clear()  # its entries would reference book objects just discarded
        self._update_undo_action()
        self._update_redo_action()
        self._rebuild_table()
        self._show_idle_panel()
        self._update_status()

        if errors:
            details = "\n".join(f"- {os.path.basename(p)}: {err}" for p, err in errors)
            QMessageBox.warning(
                self, "Some files failed to delete",
                f"{len(deleted)} of {len(to_delete)} sent to the Recycle Bin.\n\nFailed:\n{details}",
            )
        else:
            # Success needs no extra click: the rows are already gone from the list.
            self.statusBar().showMessage(f"Sent {len(deleted)} file(s) to the Recycle Bin.", 8000)

    def clear_list(self) -> None:
        if not self.books:
            self.statusBar().showMessage("Clear List: the list is already empty.", 5000)
            return
        self._commit_current_edits()  # a pending bulk edit counts as unsaved in the question below
        if self._count_dirty() and not self._confirm_discard("clear the entire list"):
            return
        self.books = []
        self._selected_rows = []
        self.undo_manager.clear()
        self._update_undo_action()
        self._update_redo_action()
        self._rebuild_table()
        self._show_idle_panel()
        self._update_status()

    def _load_lazy_cells_for_rows(self, rows: list[int]) -> None:
        """VisibleRowsWatcher callback: request covers and page sizes
        for these (on screen) rows only. Rows map to self.books by
        position -- this app's own sort reorders self.books itself (see
        _sort_key_for)."""
        for row in rows:
            if row >= len(self.books):
                continue
            book = self.books[row]
            if book.load_error or not book.first_page_name:
                continue
            try:
                source = (book.path, os.path.getmtime(book.path))
            except OSError:
                continue
            self._request_page_sizes(row, book, source)
            self._cover_source[book] = source
            cached = self._cover_icons.get_cached_icon(book, source)
            if cached is not None:
                item = self.table.item(row, self._col_index["filename"])
                if item is not None:
                    item.setIcon(cached)
                continue
            self._cover_icons.request(book, source, loader=book.read_first_page_bytes)

    def _request_page_sizes(self, row: int, book: CbzBook, source) -> None:
        self._size_source[book] = source
        credit_scan = self._credit_scanner.get_cached(book, source)
        if credit_scan is None:
            self._credit_scanner.request(book, source)
        else:
            self._set_credit_cell(row, book, credit_scan)
        cached = self._page_sizes.get_cached(book, source)
        if cached is not None:
            item = self.table.item(row, self._col_index["size"])
            if item is not None and not item.text():
                self._set_size_cell(row, book, cached)
            return
        self._page_sizes.request(book, source)

    def _on_page_sizes_ready(self, book: CbzBook, stats: PageSizeStats) -> None:
        try:
            row = self.books.index(book)
        except ValueError:
            return  # removed from the list meanwhile
        if self._page_sizes.get_cached(book, self._size_source.get(book)) is stats:
            self._set_size_cell(row, book, stats)

    def _ensure_page_sizes(self, books: list[CbzBook]) -> dict[int, PageSizeStats]:
        """Measures every book in `books` that isn't measured yet (under
        a progress dialog -- a sort or the Resize dialog needs all of
        them, not only the visible rows) and returns id(book) -> stats.
        Books that can't be measured at all are left out."""
        result: dict[int, PageSizeStats] = {}

        def _step(book: CbzBook, _index: int) -> None:
            if book.load_error or not book.first_page_name:
                return
            try:
                source = (book.path, os.path.getmtime(book.path))
            except OSError:
                return
            self._size_source[book] = source
            result[id(book)] = self._page_sizes.scan_now(book, source)

        pending = [
            book for book in books
            if self._page_sizes.get_cached(book, self._size_source.get(book)) is None
        ]
        run_with_progress(
            self, pending, _step, "Measuring page sizes...", threshold=LOAD_PROGRESS_THRESHOLD,
            cancellable=False,
            label_for=lambda book: f"Measuring: {os.path.basename(book.path)}",
        )
        for book in books:
            if id(book) not in result:
                cached = self._page_sizes.get_cached(book, self._size_source.get(book))
                if cached is not None:
                    result[id(book)] = cached
        return result

    def _on_cover_icon_ready(self, book: CbzBook, icon: QIcon) -> None:
        """A background cover decode finished: set that one cell's icon,
        wherever the book is now (the list may have been re-sorted or
        rebuilt while it decoded)."""
        try:
            row = self.books.index(book)
        except ValueError:
            return  # removed from the list meanwhile
        item = self.table.item(row, self._col_index["filename"])
        if item is not None:
            item.setIcon(icon)

    def _show_book_in_panel(self, book: CbzBook, page_count_text: str) -> None:
        """Loads `book` into the side panel. The fields appear at once;
        the cover (page 1) is read out of the archive and decoded on a
        worker thread by redactor_common's AsyncPreviewLoader, downscaled
        while decoding. This used to be a full-resolution
        QPixmap.loadFromData() on the GUI thread on every selection
        change -- comic pages are often 3000x4500 px, so arrowing
        through a library stuttered on every row."""
        self.panel.load_metadata(book.metadata, None, page_count_text)
        total = book.actual_page_count
        # The same book re-shown after an edit keeps its page; a different one starts at page 1.
        keep = book is self._paged_book and total == self.panel.page_total
        index = self.panel.page_index if keep else 0
        if not keep:
            self._page_cache.clear()
        self._paged_book = book
        # Only a real CBZ can be turned through; unconverted books never reach the panel.
        self.panel.set_pages(total if not book.needs_conversion and not book.load_error else 0, index)
        if book.first_page_name:
            self._show_page(book, index)
        else:
            self._cover_preview.cancel()
            self._page_preview.cancel()

    def _release_pages(self) -> None:
        """No single file in the panel any more: drop the page turner's decoded pages."""
        self._paged_book = None
        self._page_cache.clear()
        self._page_preview.cancel()

    def _page_key(self, book: CbzBook, index: int) -> tuple:
        try:
            st = os.stat(book.path)
            stamp = (st.st_mtime_ns, st.st_size)
        except OSError:
            stamp = (0, 0)
        return (book.path, book.page_names[index], *stamp)

    def _show_page(self, book: CbzBook, index: int) -> None:
        """Page `index` of `book` into the preview: from the LRU if it is
        there, else a placeholder now and a lazy read + decode of just that
        entry on a worker thread (page 1 uses the cover loader)."""
        cached = self._page_cache.get(self._page_key(book, index))
        if cached is not None:
            self._cover_preview.cancel()
            self._page_preview.cancel()
            self.panel.set_cover_image(cached)
            return
        self.panel.set_cover_loading()
        if index == 0:
            self._page_preview.cancel()
            self._cover_preview.request(book, book.read_first_page_bytes)
        else:
            self._cover_preview.cancel()
            self._page_preview.request((book, index), lambda: book.read_page_bytes(index))

    def _on_page_requested(self, index: int) -> None:
        if len(self._selected_rows) == 1 and self._paged_book is self.books[self._selected_rows[0]]:
            self._show_page(self._paged_book, index)

    def _remember_page(self, book: CbzBook, index: int, image: QImage) -> None:
        if image is not None and not image.isNull() and 0 <= index < len(book.page_names):
            self._page_cache.put(self._page_key(book, index), image)

    def _on_page_preview_ready(self, token, image: QImage) -> None:
        book, index = token
        if len(self._selected_rows) != 1 or self.books[self._selected_rows[0]] is not book:
            return
        if index != self.panel.page_index:
            return  # the user already turned elsewhere
        self._remember_page(book, index, image)
        self.panel.set_cover_image(image)

    def _on_cover_preview_ready(self, book: CbzBook, image: QImage) -> None:
        if len(self._selected_rows) == 1 and self.books[self._selected_rows[0]] is book:
            if self.panel.page_index != 0:
                return
            self._remember_page(book, 0, image)
            self.panel.set_cover_image(image)

    def refresh_list(self) -> None:
        """Re-scans the folders your currently-loaded files live in
        (picking up new .cbz/.cbr/.cbt/.cb7 files added there since you loaded),
        then re-reads every file still present from disk. Doesn't
        discover a brand-new subfolder you haven't loaded anything
        from yet (only folders already represented in your current
        list get scanned, non-recursively) -- use Open Folder for that.
        Discards unsaved in-memory edits (with confirmation first) and
        clears the undo stack, since its entries would reference book
        objects this replaces."""
        if not self.books:
            self.statusBar().showMessage("Refresh List: nothing is loaded yet (File > Open Folder... first).", 8000)
            return
        self._commit_current_edits()  # a pending bulk edit counts as unsaved in the question below
        if self._count_dirty() and not self._confirm_discard("refresh the list (discarding unsaved changes)"):
            return

        # The shared folder_refresh logic, fed the same folder scan Load
        # Folder uses -- this used to be its own copy that only looked
        # for .cbz/.cbr, so a CBT/CB7 dropped into a loaded folder never
        # showed up on refresh.
        existing_paths = [os.path.normpath(book.path) for book in self.books]
        recursive = self._include_subfolders()
        new_paths = run_busy(
            self, "Looking for new files...", find_new_files_in_loaded_folders,
            existing_paths, lambda folder: comic_files_in_folder(folder, recursive),
        )
        # Files that are gone from disk are dropped; only present ones are shown.
        present_paths = [p for p in existing_paths if os.path.exists(p)]
        removed_count = len(existing_paths) - len(present_paths)
        all_paths = present_paths + new_paths

        self.books = []
        self._selected_rows = []
        self.undo_manager.clear()
        self._update_undo_action()
        self._update_redo_action()
        self.table.setRowCount(0)
        self._show_idle_panel()
        self._load_paths(all_paths)
        if removed_count:
            self.statusBar().showMessage(
                f"{removed_count} file(s) no longer on disk were removed from the list", 8000
            )

    # ------------------------------------------------------------------
    # Saving
    # ------------------------------------------------------------------

    def save_current_as(self) -> None:
        self._commit_current_edits()
        if len(self._selected_rows) != 1:
            QMessageBox.information(self, "Save As", "Select exactly one file to Save As.")
            return
        row = self._selected_rows[0]
        book = self.books[row]
        path, _ = QFileDialog.getSaveFileName(self, "Save As", book.path, "Comic Book ZIP (*.cbz)")
        if path:
            self._save_book(row, output_path=path, overwrite=True)  # the dialog already confirmed replacing it

    def _save_book(self, row: int, output_path: str | None = None, overwrite: bool = False) -> None:
        book = self.books[row]
        try:
            # Saving rewrites the whole archive (seconds for a big one): off the GUI thread.
            if overwrite:
                run_busy(self, f"Saving: {os.path.basename(output_path or book.path)}",
                         lambda: book.save(output_path, overwrite=True))
            else:
                run_busy(self, f"Saving: {os.path.basename(output_path or book.path)}", book.save, output_path)
        except CbzError as exc:
            QMessageBox.critical(self, "Save Failed", str(exc))
        self._refresh_table_row(row, book)
        self._update_status()

    def save_all_changed(self) -> None:
        """File > Save All (Ctrl+Shift+A): writes every changed
        file. The table's right-click Save Selected (N) writes only the selected ones; Save As... handles one.
        After EVERY Save All the status bar says what happened (counts, or why nothing was saved), a box lists
        each problem file with its reason, and an unexpected error is shown in the "Something went wrong" box."""
        try:
            self._commit_current_edits()
            changed = [i for i, book in enumerate(self.books) if book.dirty]
            saveable = [i for i in changed if not self.books[i].load_error]
            skipped = [os.path.basename(self.books[i].path) for i in changed if self.books[i].load_error]
            if not saveable:
                self._say_nothing_saved(len(changed), skipped)
                return
            self._save_rows(saveable, skipped)
        except Exception as exc:  # noqa: BLE001 - never a silent Save All
            self._save_all_crashed(exc)

    def _say_nothing_saved(self, changed_count: int, load_error_names: list[str]) -> None:
        """The status line for a Save All with nothing to write, naming the reason."""
        report = SaveReport(nothing=nothing_to_save_reason(changed_count, load_error_names))
        self.statusBar().showMessage(report.status_line(), 8000)
        append_save_log(os.path.dirname(crash_log.log_path()), history.history_enabled(), report)

    def _save_all_crashed(self, exc: Exception) -> None:
        crash_dialog.report_exception(exc, "Save All stopped because of an unexpected error")
        self.statusBar().showMessage(f"Save All stopped because of an unexpected error: {exc}")
        try:
            self._rebuild_table()
        except Exception:  # noqa: BLE001 - the report above matters more than a repaint
            pass

    def _save_rows(self, rows: list[int], skipped_load_errors: list[str] | None = None) -> None:
        """Writes the given rows (with progress), then reports the result: status line with the counts, a box
        listing each failed/skipped file with its reason, and a check that nothing is left marked unsaved
        without an error."""
        report = SaveReport(skipped_load_errors=list(skipped_load_errors or []))
        books = [self.books[row] for row in rows]

        def _fail(book, reason: str) -> None:
            report.failed.append((os.path.basename(book.path), reason))

        def _on_error(row: int, exc: Exception) -> None:
            book = self.books[row]
            _fail(book, f"unexpected error: {exc}")
            crash_dialog.report_exception(exc, "Save All hit an unexpected error")
            self._refresh_table_row(row, book)

        def _save_all_off_thread(progress) -> list[tuple[int, str, object]]:
            """Worker thread: no widgets here. Saves each row in turn and notes the outcome."""
            outcomes: list[tuple[int, str, object]] = []
            for index, row in enumerate(rows):
                if progress.should_cancel():
                    break
                book = books[index]
                progress.set_label(f"Saving: {os.path.basename(book.path)}")
                try:
                    book.save()
                except CbzError as exc:
                    outcomes.append((row, "failed", str(exc)))
                except Exception as exc:  # noqa: BLE001 - one bad file must not stop the batch
                    outcomes.append((row, "error", exc))
                else:
                    outcomes.append((row, "saved", None))
                progress.set_value(index + 1)
            return outcomes

        if len(rows) == 1:
            # One file: the busy dialog (shown only if the rewrite takes a moment),
            # the save itself off the GUI thread. Saving rewrites the whole archive.
            book = books[0]
            try:
                run_busy(self, f"Saving: {os.path.basename(book.path)}", book.save)
            except CbzError as exc:
                _fail(book, str(exc))
            except Exception as exc:  # noqa: BLE001
                _on_error(rows[0], exc)
            else:
                report.saved += 1
            self._refresh_table_row(rows[0], book)
        else:
            # Several files: every rewrite runs on a worker thread, so the dialog keeps painting and Cancel
            # clicks register at once (the file in progress still finishes); rows refresh here afterwards.
            from redactor_common.gui.work_progress import run_work_with_progress as run_counted_work

            outcomes, _cancelled = run_counted_work(
                self, len(rows), "Saving files...", _save_all_off_thread, cancellable=True, show_after_ms=0)
            for row, kind, detail in outcomes:
                book = self.books[row]
                if kind == "saved":
                    report.saved += 1
                elif kind == "failed":
                    _fail(book, str(detail))
                else:
                    _on_error(row, detail)  # type: ignore[arg-type]
                self._refresh_table_row(row, book)

        report.not_attempted = len(rows) - report.saved - len(report.failed)
        failed_names = {name for name, _reason in report.failed}
        report.still_dirty = files_still_dirty(
            books, lambda b: b.dirty, lambda b: os.path.basename(b.path) in failed_names,
            lambda b: os.path.basename(b.path))
        self._update_status()
        self.statusBar().showMessage(report.status_line())
        if report.has_problems:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed to Save", wrapped_errors(report.problem_lines()))
        append_save_log(os.path.dirname(crash_log.log_path()), history.history_enabled(), report)

    # ------------------------------------------------------------------
    # Rename / Export by pattern, and the reverse: Parse Filename
    # ------------------------------------------------------------------

    def open_rename_dialog(self) -> None:
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("rename")
            return

        dialog = self._make_rename_dialog(target_books)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        self._run_rename_plan(dialog, target_books)

    def _save_rename_macro(self, slot: int, state: dict) -> None:
        app_settings.save_rename_macro(slot, state)
        self._refresh_macro_actions()
        self.statusBar().showMessage(
            f"Macro {slot + 1} {'saved' if state else 'cleared'} (Ctrl+Shift+{slot + 1}).", 6000
        )

    def _refresh_macro_actions(self) -> None:
        for slot, label in enumerate(_rename_macro_labels()):
            action = self.actions_.get(f"rename_macro_{slot + 1}")
            if action is not None:
                action.setText(f"{slot + 1}: {label or '(empty)'}")
                action.setToolTip(label or "Empty: save one from Rename / Export / Move > Save as Macro.")

    def run_rename_macro(self, slot: int) -> None:
        """Ctrl+Shift+1..5: runs macro `slot` straight on the selected files (never on the whole
        list), with no dialog: the saved pattern, action and options go through the very same
        planning and execution as the Rename / Export / Move window."""
        state = app_settings.load_rename_macros()[slot]
        if not state:
            QMessageBox.information(
                self, f"Macro {slot + 1} Is Empty",
                "Open Rename / Export / Move, set it up the way you want, and choose "
                f"Save as Macro > Save as Macro {slot + 1}.",
            )
            return
        self._commit_current_edits()
        if not self._selected_rows:
            self.statusBar().showMessage(f"Macro {slot + 1} runs on the selected files: select some first.", 6000)
            return
        target_books = self._target_books()
        if not target_books:
            self.statusBar().showMessage(f"Macro {slot + 1}: {self._no_targets_message()[1]}", 10000)
            return
        dialog = self._make_rename_dialog(target_books)  # never shown: only its planning is used
        try:
            dialog.apply_macro_state(state)
            if not dialog.can_apply():
                QMessageBox.warning(
                    self, f"Macro {slot + 1} Can't Run",
                    dialog.apply_problem() or "Nothing to do with the selected files.",
                )
                return
            self._run_rename_plan(dialog, target_books, label=f"Rename Macro {slot + 1}")
        finally:
            dialog.deleteLater()

    def _make_rename_dialog(self, target_books: list[CbzBook]) -> RenamePatternDialog:
        def get_values(book: CbzBook) -> dict[str, str]:
            values = {key: getattr(book.metadata, key, "") for key, _ in FILENAME_PLACEHOLDERS}
            values[IMPRINT_OR_PUBLISHER_KEY] = (values.get("imprint") or "").strip() or values.get("publisher", "")
            return values

        dialog = RenamePatternDialog(
            target_books, RENAME_PLACEHOLDERS, get_values, lambda book: book.path,
            pattern_history=app_settings.load_pattern_history(),
            default_pattern=DEFAULT_RENAME_PATTERN,
            title="Rename / Export by Metadata Pattern",
            item_noun="file",
            zero_pad_field="number",
            always_pad_fields={"month": 2},
            ascii_only=app_settings.load_ascii_filenames(),
            on_ascii_only_changed=app_settings.save_ascii_filenames,
            zero_pad_initial=app_settings.load_rename_zero_pad(),
            on_zero_pad_changed=app_settings.save_rename_zero_pad,
            library_root=app_settings.load_library_root(),
            on_library_root_changed=app_settings.save_library_root,
            macro_labels=_rename_macro_labels,
            on_save_macro=self._save_rename_macro,
            on_clear_macro=lambda slot: self._save_rename_macro(slot, {}),
            parent=self,
        )
        return dialog

    def _run_rename_plan(self, dialog: RenamePatternDialog, target_books: list[CbzBook], label: str = "Rename by Pattern") -> None:
        """Carries out what an accepted (or macro-loaded) Rename / Export / Move dialog planned."""
        app_settings.save_pattern_used(dialog.pattern_edit.text())
        if dialog.is_move_mode():
            self._move_into_folders(dialog.planned_moves())
            return
        export_mode = dialog.is_export_mode()
        errors: list[str] = []
        renamed: list[tuple[str, str]] = []

        def _step(planned, _index: int) -> None:
            book, old_path, new_path = planned
            try:
                # execute_move never overwrites: a file may have appeared under this name after the preview
                execute_move(old_path, new_path, copy=export_mode)
                if not export_mode:
                    book.path = new_path
                    renamed.append((old_path, new_path))
            except FileExistsError:
                errors.append(f"{os.path.basename(old_path)}: {os.path.basename(new_path)} already exists. Nothing was replaced.")
            except OSError as exc:
                errors.append(f"{os.path.basename(old_path)}: {exc}")

        run_with_progress(
            self, dialog.planned_renames(), _step,
            "Exporting files..." if export_mode else "Renaming files...",
            threshold=SAVE_PROGRESS_THRESHOLD, cancellable=True,
            label_for=lambda planned: f"{'Exporting' if export_mode else 'Renaming'}: {os.path.basename(planned[1])}",
        )
        _rename_log().record(label, renamed)

        for book in target_books:
            self._refresh_table_row(self.books.index(book), book)
        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed", wrapped_errors(errors))
        self._update_status()

    def _move_into_folders(self, planned) -> None:
        """The Rename / Export dialog's "Move into folders" mode: the planned
        moves run through redactor_common's runner (progress, per-file errors,
        the tidy-up question) and are recorded as one batch in the rename log,
        so File > Undo Last Rename puts them back. A cross-volume move sends its
        original to the Recycle Bin."""
        summary = run_planned_moves(
            self, planned, copy=False, rename_log=_rename_log(), label="Move into Folders", trash=_trash_retrying,
        )
        for book, _old_path, new_path in summary.done:
            book.path = new_path
            self._refresh_table_row(self.books.index(book), book)
        self._update_status()

    def move_selected_to_folder(self) -> None:
        """File > Move to Folder... (also on the right-click menu): moves the
        selected files, names unchanged, into one folder the user picks. Runs
        through the same runner as Rename / Export / Move's "Move into folders"
        (progress, per-file errors, Recycle Bin for a cross-drive original) and
        is one batch in the rename log, so Undo Last Rename puts it back. A file
        whose name already exists in the target is skipped, never overwritten."""
        self._commit_current_edits()
        books = [self.books[r] for r in self._selected_rows if r < len(self.books)]
        if not books:
            self.statusBar().showMessage("Move to Folder: select one or more files first.", 6000)
            return
        start = app_settings.load_last_move_target() or os.path.dirname(books[0].path)
        target = QFileDialog.getExistingDirectory(self, f"Move {len(books)} File(s) to Folder", start)
        if not target:
            return
        app_settings.save_last_move_target(target)
        planned: list[PlannedMove] = []
        taken: set[str] = set()
        for book in books:
            new_path = os.path.join(target, os.path.basename(book.path))
            key = os.path.normcase(os.path.abspath(new_path))
            move = PlannedMove(item=book, old_path=book.path, new_path=new_path, root=target)
            if not move.is_noop and (os.path.exists(new_path) or key in taken):
                move.blocking = True
                move.warning = "a file with this name is already in the target folder"
            taken.add(key)
            planned.append(move)
        summary = run_planned_moves(
            self, planned, copy=False, rename_log=_rename_log(), label="Move to Folder",
            trash=_trash_retrying, ask_prune=False,
        )
        for book, _old_path, new_path in summary.done:
            book.path = new_path
            self._refresh_table_row(self.books.index(book), book)
        if summary.done:
            self.statusBar().showMessage(f"Moved {len(summary.done)} file(s) to {target}.", 8000)
        self._update_status()

    def open_parse_filename_dialog(self) -> None:
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("parse")
            return

        dialog = ParseFilenameDialog(
            target_books, FILENAME_PLACEHOLDERS, lambda book: book.path,
            pattern_history=app_settings.load_pattern_history(),
            default_pattern=DEFAULT_RENAME_PATTERN,
            valid_field_keys={key for key, _ in FILENAME_PLACEHOLDERS},
            numeric_fields=NUMERIC_FILENAME_FIELDS,
            strip_leading_zeros_fields={"number"},
            title="Parse Filename → Metadata",
            item_noun="file",
            # A pattern with a '/' reads the folders too; the root is the same
            # setting Rename / Export's "Move into folders" keeps.
            library_root=app_settings.load_library_root(),
            on_library_root_changed=app_settings.save_library_root,
            parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        app_settings.save_pattern_used(dialog.pattern_edit.text())
        changes = dialog.accepted_changes()  # index into target_books -> {field: value}
        if not changes:
            return

        changes = self._resolve_overwrite_conflicts(target_books, changes)
        if not changes or not any(changes.values()):
            return  # cancelled, or every row unticked in the review

        self._push_undo("Parse Filename", target_books)
        for index, fields in changes.items():
            book = target_books[index]
            for attr, value in fields.items():
                setattr(book.metadata, attr, value)
            book.dirty = True
            row = self.books.index(book)
            self._refresh_table_row(row, book)
            if self._selected_rows == [row]:
                page_count_text = f"{book.actual_page_count} page(s)"
                self._show_book_in_panel(book, page_count_text)
        self._update_status()

    def read_filename_tags(self) -> None:
        """Import > Read Filename Tags: fills ComicInfo from what a
        scene-style filename says (core/scene_name.py) -- series,
        number, count, volume, title, year, plus the bracketed tags:
        scan group and source into ScanInformation, edition into
        Format, completeness notes appended to Notes. No pattern to
        type, unlike Parse Filename. Goes through the usual per-field
        overwrite review; undoable, written on Save."""
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("read")
            return

        changes: dict[int, dict[str, str]] = {}
        unknown: dict[str, int] = {}
        for index, book in enumerate(target_books):
            parsed = parse_filename(book.path)
            fields = proposed_fields(parsed, book.metadata.notes)
            fields = {k: v for k, v in fields.items() if getattr(book.metadata, k, "") != v}
            if fields:
                changes[index] = fields
            for phrase in parsed.unknown:
                unknown[phrase] = unknown.get(phrase, 0) + 1

        if not changes:
            QMessageBox.information(self, "Read Filename Tags", "Nothing new to take from these filenames.")
            return
        changes = self._resolve_overwrite_conflicts(target_books, changes)
        if not changes or not any(changes.values()):
            return

        self._push_undo("Read Filename Tags", target_books)
        for index, fields in changes.items():
            book = target_books[index]
            for attr, value in fields.items():
                setattr(book.metadata, attr, value)
            book.dirty = True
            row = self.books.index(book)
            self._refresh_table_row(row, book)
            if self._selected_rows == [row]:
                self._show_book_in_panel(book, f"{book.actual_page_count} page(s)")
        self._update_status()

        if unknown:
            shown = sorted(unknown, key=lambda p: (-unknown[p], p.casefold()))
            listing = "\n".join(f"  ({p})" + (f"  x{unknown[p]}" if unknown[p] > 1 else "") for p in shown[:15])
            if len(shown) > 15:
                listing += f"\n  ...and {len(shown) - 15} more"
            QMessageBox.information(
                self, "Unrecognised Tags",
                "These bracketed tags weren't recognised, so they were left out of "
                f"ScanInformation, Format and Notes:\n\n{listing}",
            )

    def _on_cell_double_clicked(self, row: int, col: int) -> None:
        if col != self._col_index["filename"]:
            return
        if not (0 <= row < len(self.books)):
            return
        book = self.books[row]
        if book.load_error:
            self.statusBar().showMessage(
                f"{os.path.basename(book.path)} could not be read, so it is not renamed here.", 8000,
            )
            return
        self.rename_single_file(book)

    def rename_single_file(self, book: CbzBook) -> None:
        """Quick, direct rename of a single file on disk -- for fixing a
        typo or small mistake in the filename without going through the
        pattern-based Rename/Export tool (open_rename_dialog()). Acts on
        disk immediately, not staged until Save -- same as that tool's
        own "rename in place" mode -- and, like that, isn't pushed onto
        the undo stack, which only ever covers in-memory metadata edits,
        never physical file operations. Triggered by double-clicking a
        Filename cell, or via the table's right-click menu.

        The prompt/validate/rename/error-report flow itself lives in
        redactor_common.gui.rename_single_file (imported above as
        prompt_rename_single_file to avoid shadowing this method's own
        name)."""
        if prompt_rename_single_file(self, book.path, lambda p: setattr(book, "path", p), log=_rename_log()):
            self._refresh_table_row(self.books.index(book), book)

    def undo_last_rename(self) -> None:
        """File > Undo Last Rename...: renames the newest logged rename back
        (redactor_common's rename log -- renames aren't on the Undo stack,
        which covers metadata edits only)."""
        def restored(new_path: str, old_path: str) -> None:
            wanted = os.path.normcase(os.path.abspath(new_path))
            for item in self.books:
                if os.path.normcase(os.path.abspath(str(item.path))) == wanted:
                    item.path = str(old_path)

        if undo_last_rename(self, _rename_log(), restored):
            self._rebuild_table()
            self._update_status()

    def rename_selected_file(self) -> None:
        """F2 entry point (Explorer convention: select one item, press
        F2, rename it directly) -- same guard the right-click "Rename
        File..." item uses (exactly one row selected, no load error),
        since F2 and that menu item are the same action reached two
        ways."""
        if len(self._selected_rows) != 1:
            self.statusBar().showMessage(
                "Rename File (F2) renames one file: select exactly one row"
                + (f" ({len(self._selected_rows)} are selected; use Rename / Export / Move for several)."
                   if self._selected_rows else "."),
                8000,
            )
            return
        book = self.books[self._selected_rows[0]]
        if book.load_error:
            self.statusBar().showMessage(
                f"Rename File: {os.path.basename(book.path)} could not be read, so it is not renamed here.", 8000,
            )
            return
        self.rename_single_file(book)

    def open_search_replace_dialog(self) -> None:
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("search")
            return

        def get_value(book: CbzBook, field_key: str) -> str:
            if field_key == FILENAME_FIELD_KEY:
                return os.path.splitext(os.path.basename(book.path))[0]
            return getattr(book.metadata, field_key, "")

        dialog = SearchReplaceDialog(
            target_books,
            list(_FIELD_LABELS.items()),
            get_value,
            lambda book: os.path.basename(book.path),
            include_filename=True,
            item_noun="file",
            parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        field_key = dialog.result_field_key()
        changes = dialog.accepted_changes()  # index into target_books -> new value (one field)
        if not changes:
            return

        self._push_undo("Search & Replace", target_books)
        errors: list[str] = []
        renamed: list[tuple[str, str]] = []
        if field_key == FILENAME_FIELD_KEY:
            # Physical renames, like epubredactor's: under a progress dialog, and a name that is already
            # on disk or claimed earlier in this batch gets " (2)" instead of failing or clobbering.
            taken: set[str] = set()

            def _rename(item: tuple[int, str], _n: int) -> None:
                book = target_books[item[0]]
                old_path = book.path
                stem, ext = os.path.splitext(item[1])
                problem = validate_filename_stem(item[1])
                if problem:  # "sub/x", "CON", a trailing dot...: reported, the file left alone
                    errors.append(f"{os.path.basename(old_path)}: {problem}")
                    return
                try:
                    new_path = unique_path(os.path.dirname(old_path), stem, ext or os.path.splitext(old_path)[1], taken, own_path=old_path)
                    os.rename(old_path, new_path)
                    book.path = new_path
                    renamed.append((old_path, new_path))
                    taken.add(os.path.normcase(os.path.abspath(new_path)))
                except OSError as exc:
                    errors.append(f"{os.path.basename(old_path)}: {exc}")
                self._refresh_edited_row(book)

            run_with_progress(
                self, list(changes.items()), _rename, "Renaming files...", threshold=LOAD_PROGRESS_THRESHOLD,
                label_for=lambda item: f"Renaming: {os.path.basename(target_books[item[0]].path)}",
            )
        else:
            for index, new_value in changes.items():
                book = target_books[index]
                setattr(book.metadata, field_key, new_value)
                book.dirty = True
                self._refresh_edited_row(book)
        _rename_log().record("Search/Replace (filename)", renamed)

        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed", wrapped_errors(errors))
        self._update_status()

    def open_case_conversion_dialog(self) -> None:
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("change the case of")
            return

        def get_value(book: CbzBook, field_key: str) -> str:
            return getattr(book.metadata, field_key, "")

        dialog = CaseConversionDialog(
            target_books, list(_FIELD_LABELS.items()), get_value,
            lambda book: os.path.basename(book.path),
            item_noun="file",
            padding=app_settings.load_auto_number_padding(),
            on_padding_changed=app_settings.save_auto_number_padding,
            parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        field_key = dialog.result_field_key()
        changes = dialog.accepted_changes()  # index into target_books -> new value (one field)
        if not changes:
            return

        self._push_undo("Case Conversion", target_books)
        for index, new_value in changes.items():
            book = target_books[index]
            setattr(book.metadata, field_key, new_value)
            book.dirty = True
            self._refresh_edited_row(book)
        self._update_status()

    def open_auto_numbering_dialog(self) -> None:
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("number")
            return

        def get_value(book: CbzBook, field_key: str) -> str:
            return getattr(book.metadata, field_key, "")

        # Number (the issue number, the comic's "track") comes first so the
        # dialog opens on it; Title first was a bewildering default.
        order = ["number", *(key for key in _FIELD_LABELS if key != "number")]
        fields = [(key, _FIELD_LABELS[key], key in _AUTO_NUMBER_NUMERIC_FIELDS) for key in order]
        dialog = AutoNumberingDialog(
            target_books, fields, get_value,
            lambda book: os.path.basename(book.path),
            item_noun="file", parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        field_key = dialog.result_field_key()
        changes = dialog.accepted_changes()  # index into target_books -> new value (one field)
        if not changes:
            return

        self._push_undo("Auto-Numbering", target_books)
        for index, new_value in changes.items():
            book = target_books[index]
            setattr(book.metadata, field_key, new_value)
            book.dirty = True
            self._refresh_edited_row(book)
        self._update_status()

    def _quick_number_issues(self, books: list[CbzBook]) -> None:
        """The table right-click's quick version of Auto-Numbering:
        just prompts for a starting issue Number (no field picker, no
        step, no preview) and numbers the given books +1 per row from
        there, in their current table order. Decimal-capable (a
        special issue at "3.5" is a real, common case for a comic
        Number field). For anything beyond the plain "start here, count
        up by one" case on Number specifically -- a different field, a
        different step, or a look at what's changing before it does --
        use Edit > Auto-Number... instead."""
        values = prompt_and_generate_series_numbers(self, len(books), field_label="Starting Number")
        if values is None:
            return
        self._push_undo("Number Issues", books)
        for book, new_value in zip(books, values):
            book.metadata.number = new_value
            book.dirty = True
            self._refresh_edited_row(book)
        self._update_status()

    def open_resize_images_dialog(self) -> None:
        """Shrinks oversized page images down to a target max width
        (double-page spreads get double that -- see core/image_resize.py).
        Not routed through undo_manager/_push_undo like every other
        Operations entry: those all restore in-memory ComicInfoMetadata,
        but this rewrites actual pixel bytes to disk, which there's
        nothing in memory left to restore from (see CbzBook.
        resize_images()'s own docstring)."""
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("resize")
            return

        sizes = self._ensure_page_sizes(target_books)
        oversized_books = [
            book for book in target_books
            if id(book) in sizes and sizes[id(book)].category == SIZE_OVERSIZED
        ]

        dialog = ResizeImagesDialog(
            len(target_books),
            app_settings.load_resize_max_width(),
            app_settings.load_resize_jpeg_quality(),
            parent=self,
            oversized_count=len(oversized_books),
            default_max_height=app_settings.load_resize_max_height(),
            default_output_format=app_settings.load_resize_output_format() or None,
            default_in_place=app_settings.load_resize_in_place(),
            default_recycle_original=app_settings.load_resize_recycle_original(),
            default_oversized_only=app_settings.load_resize_oversized_only(),
            default_export_folder=app_settings.load_resize_export_folder(),
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        max_width = dialog.max_width()
        max_height = dialog.max_height()
        output_format = dialog.output_format()
        jpeg_quality = dialog.jpeg_quality()
        # Everything chosen is remembered: the next run opens the way this one was left.
        app_settings.save_resize_max_width(max_width)
        app_settings.save_resize_max_height(max_height or 0)
        app_settings.save_resize_output_format(output_format or "")
        app_settings.save_resize_jpeg_quality(jpeg_quality)
        export_mode = dialog.is_export_mode()
        recycle = dialog.recycle_original()
        app_settings.save_resize_in_place(not export_mode)
        app_settings.save_resize_oversized_only(dialog.oversized_only())
        if export_mode and dialog.output_folder:
            app_settings.save_resize_export_folder(dialog.output_folder)
        if not export_mode:
            app_settings.save_resize_recycle_original(recycle)
        if dialog.oversized_only():
            target_books = oversized_books

        errors: list[str] = []
        exported_paths: list[str] = []
        totals = {"resized": 0, "skipped": 0, "failed": 0, "original_bytes": 0, "new_bytes": 0}

        total_pages = sum(max(len(b.page_names), 1) for b in target_books)
        cancelled = threading.Event()
        # Written by the worker thread, read by the GUI-thread timer below.
        live = {"pages_before": 0, "done": 0, "total": 0}

        def _apply(book: CbzBook, output_path: str | None, summary) -> None:
            totals["resized"] += summary.pages_resized
            totals["skipped"] += summary.pages_skipped
            totals["failed"] += summary.pages_failed
            totals["original_bytes"] += summary.original_bytes
            totals["new_bytes"] += summary.new_bytes

            if output_path:
                exported_paths.append(output_path)
            else:
                # Pixels changed on disk: forget the old measurement so
                # the Size cell is re-measured (see the schedule() below).
                self._size_source.pop(book)
                row = self.books.index(book)
                self._refresh_table_row(row, book)
                if self._selected_rows == [row]:
                    page_count_text = f"{book.actual_page_count} page(s)"
                    self._show_book_in_panel(book, page_count_text)

        # Each book is re-encoded on a worker thread (call_in_background)
        # so the window keeps repainting; a timer on this thread turns the
        # worker's per-page counter into the progress dialog and status bar.
        with ProgressReporter(
            self, total_pages, "Resizing images...", threshold=RESIZE_PROGRESS_THRESHOLD
        ) as reporter:
            reporter.connect_cancel(cancelled.set)
            current = {"name": ""}

            def _tick() -> None:
                done = live["pages_before"] + live["done"]
                reporter.set_label(f"Resizing: {current['name']} (page {live['done']} of {live['total']})")
                reporter.set_value(done, pump=False)
                self.statusBar().showMessage(f"Resizing {current['name']}: {done} of {total_pages} page(s)")

            timer = QTimer(self)
            timer.timeout.connect(_tick)
            timer.start(100)
            try:
                for book in target_books:
                    if cancelled.is_set():
                        break
                    output_path = dialog.output_path_for(book.path)
                    current["name"] = os.path.basename(book.path)
                    live["done"], live["total"] = 0, max(len(book.page_names), 1)

                    def _on_page(done: int, total: int) -> None:
                        live["done"], live["total"] = done, total

                    # Replacing the original (in place, or an export onto the file itself): it goes
                    # to the Recycle Bin just as the finished, checked file takes its place.
                    replaces_original = output_path is None or os.path.normcase(
                        os.path.abspath(output_path)) == os.path.normcase(os.path.abspath(book.path))
                    try:
                        summary = call_in_background(
                            book.resize_images,
                            max_width, jpeg_quality, output_path,
                            max_height=max_height, output_format=output_format,
                            progress=_on_page, should_cancel=cancelled.is_set,
                            dispose_original=_trash_retrying if (recycle and replaces_original) else None,
                        )
                    except ResizeCancelled:
                        break
                    except (CbzError, TrashError) as exc:
                        errors.append(f"{os.path.basename(book.path)}: {exc}")
                    else:
                        _apply(book, output_path, summary)
                    live["pages_before"] += live["total"]
            finally:
                timer.stop()
                timer.deleteLater()                      # a child of the window until then: one more for every run
        self.statusBar().clearMessage()

        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed to Resize", wrapped_errors(errors))

        processed = totals["resized"] + totals["skipped"] + totals["failed"]
        if processed:
            mb = 1024 * 1024
            old_mb = totals["original_bytes"] / mb
            new_mb = totals["new_bytes"] / mb
            diff_mb = abs(old_mb - new_mb)
            if round(diff_mb, 1) == 0:
                change = "no change in size"
            elif new_mb < old_mb:
                change = f"{diff_mb:.1f} MB smaller"
            else:
                change = f"{diff_mb:.1f} MB larger"
            QMessageBox.information(
                self, "Resize Complete",
                f"{totals['resized']} page(s) resized or converted, {totals['skipped']} already small enough, "
                f"{totals['failed']} couldn't be read.\n\n"
                f"Total size went from {old_mb:.1f} MB to {new_mb:.1f} MB ({change}).",
            )

        if export_mode and exported_paths:
            self._load_paths(exported_paths)
        self._visible_rows.schedule()
        self._update_status()

    def tag_low_res_scans(self) -> None:
        """Adds the "Low-res scan" tag (core/scan_quality_tag.py) to
        every targeted book whose Size is low-res (yellow), and removes
        it from any that carry it but no longer are -- e.g. a copy since
        replaced by a better scan -- so the tag stays accurate when run
        again. A normal metadata edit: undoable, written on Save."""
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("check")
            return

        sizes = self._ensure_page_sizes(target_books)
        to_add, to_remove = [], []
        for book in target_books:
            stats = sizes.get(id(book))
            if stats is None or stats.category is None:
                continue  # couldn't measure -- leave its tags alone
            tagged = has_tag(book.metadata.tags)
            if stats.category == SIZE_LOW and not tagged:
                to_add.append(book)
            elif stats.category != SIZE_LOW and tagged:
                to_remove.append(book)

        if not to_add and not to_remove:
            QMessageBox.information(
                self, "Tag Low-Res Scans",
                f'Nothing to change: every low-res file already has the "{LOW_RES_TAG}" tag.',
            )
            return

        lines = []
        if to_add:
            lines.append(f'Add "{LOW_RES_TAG}" to {len(to_add)} low-res file(s) (under 1000px wide).')
        if to_remove:
            lines.append(f"Remove it from {len(to_remove)} file(s) that are no longer low-res.")
        reply = QMessageBox.question(
            self, "Tag Low-Res Scans",
            "\n".join(lines) + "\n\nOther tags are kept. Written on Save; can be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        self._push_undo("Tag Low-Res Scans", to_add + to_remove)
        for book in to_add:
            book.metadata.tags = add_tag(book.metadata.tags)
        for book in to_remove:
            book.metadata.tags = remove_tag(book.metadata.tags)
        for book in to_add + to_remove:
            book.dirty = True
            row = self.books.index(book)
            self._refresh_table_row(row, book)
            if self._selected_rows == [row]:
                self._show_book_in_panel(book, f"{book.actual_page_count} page(s)")
        self._update_status()

    # ------------------------------------------------------------------
    # Scanner credit pages (core/credit_pages.py)
    # ------------------------------------------------------------------

    def _ensure_credit_scans(self, books: list[CbzBook]) -> None:
        """Fingerprints every book in `books` not scanned yet, under a
        progress dialog (sorting by the column, or the batch removal,
        needs all of them -- not only the visible rows)."""
        def _step(book: CbzBook, _index: int) -> None:
            if book.load_error or book.needs_conversion or not book.first_page_name:
                return
            try:
                source = (book.path, os.path.getmtime(book.path))
            except OSError:
                return
            self._size_source[book] = source
            self._credit_scanner.scan_now(book, source)

        pending = [b for b in books if self._credit_scanner.get_cached(b, self._size_source.get(b)) is None]
        run_with_progress(
            self, pending, _step, "Checking for credit pages...", threshold=LOAD_PROGRESS_THRESHOLD,
            cancellable=False, label_for=lambda book: f"Checking: {os.path.basename(book.path)}",
        )

    def open_credit_pages_dialog(self, book: CbzBook) -> None:
        """Right-click > Credit Pages...: this book's first/last pages as
        thumbnails; ticked ones are learned and removed."""
        from gui.credit_pages_dialogs import CreditPagesDialog

        self._commit_current_edits()
        if book.dirty and not book.stamp_only_dirty:
            QMessageBox.information(
                self, "Credit Pages", "This file has unsaved changes -- save it first, then remove pages."
            )
            return
        # Decodes the first/last pages: off the GUI thread, under a busy dialog that keeps the
        # window from being used meanwhile (call_in_background alone left it clickable).
        candidates = run_busy(
            self, f"Reading the first and last pages of {os.path.basename(book.path)}...",
            scan_book, book.path, list(book.page_names), True,
        )
        dialog = CreditPagesDialog(os.path.basename(book.path), candidates, self._known_credits, self)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        ticked = dialog.ticked()
        if not ticked:
            return
        for candidate in ticked:
            if candidate.hash is not None:
                self._known_credits.add(candidate.hash, candidate.thumbnail, candidate.name)
        self._remove_pages([(book, [c.name for c in ticked])])
        self._refresh_all_credit_cells()

    def open_remove_credit_pages_dialog(self) -> None:
        """Repair > Remove Credit Pages...: finds every learned credit
        page in the selected files (or all), for review, then removes the
        ticked ones."""
        from gui.credit_pages_dialogs import RemoveCreditPagesDialog

        self._commit_current_edits()
        if not self._known_credits.pages:
            QMessageBox.information(
                self, "Remove Credit Pages",
                "No credit pages have been learned yet. Right-click a file whose credit page "
                "you can see, choose Credit Pages..., tick it and remove it -- from then on the "
                "same page is found in every file.",
            )
            return
        target_books = self._target_books()
        unsaved = [b for b in target_books if b.dirty and not b.stamp_only_dirty]
        target_books = [b for b in target_books if not (b.dirty and not b.stamp_only_dirty)]
        self._ensure_credit_scans(target_books)

        with_matches = [b for b in target_books if self._credit_matches_for(b)]
        found = []

        def _step(book: CbzBook, _index: int) -> None:
            # Thumbnails only for the books that need showing.
            for candidate in credit_matches(scan_book(book.path, list(book.page_names), True), self._known_credits):
                found.append((book, os.path.basename(book.path), candidate))

        run_with_progress(self, with_matches, _step, "Preparing previews...", threshold=LOAD_PROGRESS_THRESHOLD, cancellable=False)
        skipped = f"{len(unsaved)} file(s) with unsaved changes were skipped -- save them first." if unsaved else ""
        if not found:
            QMessageBox.information(
                self, "Remove Credit Pages",
                f"No known credit pages found in {len(target_books)} file(s)." + (f"\n\n{skipped}" if skipped else ""),
            )
            return
        dialog = RemoveCreditPagesDialog(found, skipped, self)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        by_book: dict[int, tuple[CbzBook, list[str]]] = {}
        for book, _label, candidate in dialog.ticked():
            by_book.setdefault(id(book), (book, []))[1].append(candidate.name)
        self._remove_pages(list(by_book.values()))

    def _remove_pages(self, work: list[tuple[CbzBook, list[str]]]) -> None:
        """Removes pages from each book (originals to the Recycle Bin)
        and refreshes their rows."""
        errors: list[str] = []
        removed_total = 0
        size_before = size_after = 0

        def _step(entry, _index: int) -> None:
            nonlocal removed_total, size_before, size_after
            book, names = entry
            before = _file_size_bytes(book.path) or 0
            try:
                removed_total += book.remove_pages(names, dispose_original=_trash_retrying)
            except (CbzError, TrashError) as exc:
                errors.append(f"{os.path.basename(book.path)}: {exc}")
                return
            size_before += before
            size_after += _file_size_bytes(book.path) or 0
            self._size_source.pop(book)
            row = self.books.index(book)
            self._refresh_table_row(row, book)
            if self._selected_rows == [row]:
                self._show_book_in_panel(book, f"{book.actual_page_count} page(s)")

        run_with_progress(
            self, work, _step, "Removing credit pages...", threshold=1,
            label_for=lambda entry: f"Rewriting: {os.path.basename(entry[0].path)}",
        )
        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed", wrapped_errors(errors))
        self._visible_rows.schedule()
        self._update_status()
        if removed_total:
            saved_mb = (size_before - size_after) / (1024 * 1024)
            self.statusBar().showMessage(
                f"Removed {removed_total} credit page(s) from {len(work) - len(errors)} file(s), "
                f"{saved_mb:.1f} MB smaller. Originals are in the Recycle Bin.", 10000,
            )

    # ------------------------------------------------------------------
    # Duplicates (core/duplicates.py)
    # ------------------------------------------------------------------

    def _ensure_fingerprints(self, books: list[CbzBook]) -> None:
        """Fingerprints books not done yet, several at once on a thread
        pool (decoding a few pages per book is the slow part -- about a
        second for a book of large WebP pages), under a progress dialog."""
        from concurrent.futures import ThreadPoolExecutor

        pending = []
        for book in books:
            try:
                source = (book.path, os.path.getmtime(book.path))
            except OSError:
                continue
            self._size_source[book] = source
            if self._dupe_fingerprints.get_cached(book, source) is None:
                pending.append((book, source))
        if not pending:
            return
        scan = self._dupe_fingerprints.scan_function
        with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as pool:
            futures = [(book, source, pool.submit(scan, book.path, list(book.page_names))) for book, source in pending]

            def _step(entry, _index: int) -> None:
                book, source, future = entry
                try:
                    result = future.result()
                except Exception:  # noqa: BLE001 - one unreadable book must not stop the fingerprinting of the rest
                    result = scan(book.path, [])
                self._dupe_fingerprints.store(book, source, result)

            finished = run_with_progress(
                self, futures, _step, "Fingerprinting pages...", threshold=1,
                label_for=lambda entry: f"Fingerprinting: {os.path.basename(entry[0].path)}",
            )
            if finished is False:
                for _book, _source, future in futures:
                    future.cancel()

    def open_validate_fix_dialog(self) -> None:
        """Operations > Validate / Fix Issues...: ComicInfo mistakes in the
        selected files (or all) -- see core/comicinfo_check.py -- reviewed,
        then applied as ordinary edits: one Undo step, written on Save."""
        from gui.validate_fix_dialog import ValidateFixDialog

        self._commit_current_edits()
        target_books = [b for b in self._target_books() if not b.load_error and not b.needs_conversion]
        found: list = []
        checked: list[CbzBook] = []  # books whose check actually ran

        def _check(book: CbzBook, _index: int) -> None:
            found.extend((book, finding) for finding in check_book(book))
            checked.append(book)

        run_with_progress(self, target_books, _check, "Checking metadata...",
                          threshold=LOAD_PROGRESS_THRESHOLD, update_every=20)
        if not found:
            self._stamp_scans(checked)
            QMessageBox.information(self, "Validate / Fix Issues", f"No issues found in {len(target_books)} file(s).")
            return
        dialog = ValidateFixDialog(found, parent=self)
        chosen = dialog.ticked() if dialog.exec() == dialog.DialogCode.Accepted else []
        books = list({id(book): book for book, _finding in chosen}.values())
        if chosen:
            self._push_undo("Validate & Fix", books)
            for book, finding in chosen:
                setattr(book.metadata, finding.field, finding.fix)
                book.dirty = True
        # The scan ran whether or not anything was applied: stamp what is left.
        self._stamp_scans(checked)
        for book in books:
            self._refresh_edited_row(book)
        self._update_status()
        message = (f"Applied {len(chosen)} fix(es) to {len(books)} file(s)" if chosen
                   else f"Checked {len(checked)} file(s), nothing applied")
        self.statusBar().showMessage(f"{message} -- Save to write the changes and scan stamps.", 10000)

    def _stamp_scans(self, books: list[CbzBook]) -> None:
        """Records each checked book's result (OK, or ISSUES while findings
        remain) as its scan stamp -- held in memory, marking the book unsaved
        like any edit, written on Save. A book that can't be stamped is left
        as it was. Rows are reloaded via _refresh_edited_row: the selected
        book's panel would otherwise write its stale values back over this."""
        def _stamp(book: CbzBook, _index: int) -> None:
            # record_scan reopens the archive to fingerprint its pages: per-file I/O.
            if book.record_scan(scan_status(check_book(book))):
                self._refresh_edited_row(book)

        run_with_progress(
            self, books, _stamp, "Stamping scan results...", threshold=LOAD_PROGRESS_THRESHOLD,
            cancellable=False, update_every=20,
            label_for=lambda book: f"Stamping: {os.path.basename(book.path)}",
        )
        self._update_status()

    def open_clean_contents_dialog(self) -> None:
        """Operations > Clean Up Archive Contents...: drops junk files, takes
        pages out of folders and/or gives them plain numbered names inside the
        selected archives (or all) -- three checkboxes, all on by default and
        remembered; see core/archive_contents.py -- reviewed first, originals
        to the Recycle Bin."""
        from core.archive_contents import CleanupOptions, plan_cleanup
        from gui.archive_cleanup_dialog import ArchiveCleanupDialog

        self._commit_current_edits()
        target_books = [b for b in self._target_books() if not b.load_error and not b.needs_conversion]
        unsaved = [b for b in target_books if b.dirty and not b.stamp_only_dirty]
        target_books = [b for b in target_books if not (b.dirty and not b.stamp_only_dirty)]
        candidates, errors = [], []  # candidates: (book, entry names) of files some option would change

        def _scan(book: CbzBook, _index: int) -> None:
            try:
                names = book.entry_names()
            except (zipfile.BadZipFile, OSError) as exc:
                errors.append(f"{os.path.basename(book.path)}: {exc}")
                return
            # With every action on, the most a file can need: a file nothing would change even then is not offered.
            if plan_cleanup(names, book.page_names, book.comicinfo_name, CleanupOptions()).needed:
                candidates.append((book, names))

        run_with_progress(self, target_books, _scan, "Checking archive contents...",
                          threshold=LOAD_PROGRESS_THRESHOLD,
                          label_for=lambda b: f"Checking: {os.path.basename(b.path)}")
        skipped = f"{len(unsaved)} file(s) with unsaved changes were skipped -- save them first." if unsaved else ""
        if not candidates:
            QMessageBox.information(
                self, "Clean Up Archive Contents",
                f"Nothing to clean up in {len(target_books)} file(s)." + (f"\n\n{skipped}" if skipped else ""),
            )
            return
        dialog = ArchiveCleanupDialog(candidates, app_settings.load_cleanup_options(), skipped, self)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        options = dialog.options()
        app_settings.save_cleanup_options(options)
        chosen = dialog.ticked()
        cleaned = 0

        def _clean(book: CbzBook, _index: int) -> None:
            nonlocal cleaned
            try:
                book.clean_contents(dispose_original=_trash_retrying, options=options)
            except (CbzError, TrashError) as exc:
                errors.append(f"{os.path.basename(book.path)}: {exc}")
                return
            cleaned += 1
            self._size_source.pop(book)  # page names changed: rescan Size/Credit Pages
            row = self.books.index(book)
            self._refresh_table_row(row, book)
            if self._selected_rows == [row]:
                self._show_book_in_panel(book, f"{book.actual_page_count} page(s)")

        run_with_progress(self, chosen, _clean, "Cleaning up archives...", threshold=1,
                          label_for=lambda b: f"Rewriting: {os.path.basename(b.path)}")
        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed", wrapped_errors(errors))
        self._visible_rows.schedule()
        self._update_status()
        if cleaned:
            self.statusBar().showMessage(
                f"Cleaned up {cleaned} archive(s). Originals are in the Recycle Bin.", 10000,
            )

    # ------------------------------------------------------------------
    # Redact (core/redact_steps.py, redactor_common's pipeline engine)
    # ------------------------------------------------------------------

    def _redact_env(self) -> RedactEnv:
        """What one Redact run shares, read from the settings now."""
        return RedactEnv(
            rename_log=_rename_log(),
            trash=_trash_retrying,
            pattern_history=app_settings.load_pattern_history(),
            ascii_filenames=app_settings.load_ascii_filenames(),
            zero_pad=app_settings.load_rename_zero_pad(),
            library_root=app_settings.load_library_root(),
            comicvine_key=app_settings.load_comicvine_api_key(),
            local_databases=[
                path for path in (app_settings.load_gcd_local_database(), app_settings.load_comicrack_database()) if path
            ],
            known_credits=self._known_credits,
            sample_values=self._redact_sample_values(),
            convert=self._convert_for_redact,
            # Redact never asks: it resizes while converting only when that is saved as Always.
            convert_resize=(
                app_settings.load_resize_options()
                if app_settings.load_resize_on_convert() == app_settings.RESIZE_ON_CONVERT_YES else None
            ),
        )

    def _redact_sample_values(self) -> dict[str, str]:
        """The first loaded book's fields, for the recipe editor's pattern previews ({} = built-in sample)."""
        if not self.books:
            return {}
        metadata = getattr(self.books[0], "metadata", None)
        return {attr: str(getattr(metadata, attr, "") or "") for attr in FILENAME_FIELD_KEYS}

    def edit_redact_recipe(self) -> None:
        """Operations > Edit Redact Recipe...: the shared recipe editor over
        this app's steps; the result (order, on/off, options, threshold --
        never a secret) is stored as JSON in the settings file."""
        catalogue = build_catalogue(self._redact_env())
        saved = app_settings.load_redact_recipe()
        recipe = recipe_from_setting(saved)
        if not saved:
            # First save: start from today's effective patterns so OK pins them; later Rename / Export
            # changes then never steer Redact. "Use fallback" (empty) un-pins a pattern again.
            recipe = pin_patterns(recipe, catalogue)
        dialog = RecipeEditorDialog(catalogue, recipe, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            app_settings.save_redact_recipe(recipe_to_setting(dialog.recipe()))

    def _redact_targets(self) -> list[CbzBook]:
        """The selected files, else -- after asking -- every loaded file.
        Rows still waiting for Convert to CBZ count: that is one of the steps."""
        selected = [self.books[row] for row in self._selected_rows if row < len(self.books)]
        if selected:
            return selected
        if not self.books:
            QMessageBox.information(self, "No Files Loaded", "Open some files first.")
            return []
        reply = QMessageBox.question(
            self, "Redact all files?",
            f"Nothing is selected. Redact all {len(self.books)} loaded file(s)?\n\n"
            "Each file is changed and saved in place, and the original goes to the Recycle Bin. "
            "Undo cannot reverse this.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
        )
        return list(self.books) if reply == QMessageBox.StandardButton.Yes else []

    def redact_files(self) -> None:
        """Operations > Redact (Ctrl+Shift+E): runs the saved recipe on the
        targets through redactor_common's engine (progress, cancel, results
        with Needs review). A file with unsaved edits, or one that failed to
        load, is skipped and named in the report, never overwritten. Redact
        is not on the Undo stack -- the Recycle Bin copy of each original is
        the undo (renames and moves also go to File > Undo Last Rename) -- so
        the stack is cleared, like Refresh List does."""
        self._commit_current_edits()
        targets = self._redact_targets()
        if not targets:
            return
        unsaved = [book for book in targets if book.dirty and not book.stamp_only_dirty]
        if unsaved and QMessageBox.question(
            self, "Unsaved changes",
            f"{len(unsaved)} of the {len(targets)} file(s) have unsaved edits. Redact works on saved "
            "files, so those will be skipped (and listed in the report). Continue with the rest?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
        ) != QMessageBox.StandardButton.Yes:
            return

        env = self._redact_env()
        env.begin()
        recipe = recipe_from_setting(app_settings.load_redact_recipe())
        selected = [self.books[row] for row in self._selected_rows if row < len(self.books)]
        report = run_redact_dialog(
            self, targets, recipe_for_run(recipe), run_catalogue(env),
            make_context=lambda book: CbzCtx(book, env),
            describe=lambda book: os.path.basename(book.path),
            show_results=False,
            finalize=save_stage, finalize_label=FINALIZE_LABEL,
        )
        self._after_redact(targets, selected)
        if report is not None:
            RedactResultsDialog(
                report, self,
                header="Undo cannot reverse Redact. To go back, restore the original from the Recycle Bin. If the "
                       "Recycle Bin did not take an original, the report says where it is. File > Undo Last Rename "
                       "reverses new names and folders.",
            ).exec()

    def _after_redact(self, targets: list[CbzBook], selected: list[CbzBook]) -> None:
        """Redact reloaded the rows from disk behind the panel's back: drop the
        stale undo states and measurements, rebuild the table and re-select what
        was selected (an old selection would write the panel's stale values
        back over the reloaded metadata, see _refresh_edited_row)."""
        self.undo_manager.clear()
        self._update_undo_action()
        self._update_redo_action()
        for book in targets:
            self._size_source.pop(book)
        self._selected_rows = []
        self._rebuild_table()
        model = self.table.selectionModel()
        for book in selected:
            if book in self.books:
                index = self.table.model().index(self.books.index(book), 0)
                model.select(index, model.SelectionFlag.Select | model.SelectionFlag.Rows)
        self._visible_rows.schedule()
        self._update_status()

    def scan_collection_folder(self) -> None:
        """Collection > Scan Collection Folder...: reads every comic under
        the chosen folder into collection_scan.zip next to the settings
        (core/collection_scan.py) -- only when asked, nothing is watched.
        Files unchanged since the last scan of the same folder aren't read
        again; a stopped scan keeps what it read."""
        from core import collection_scan as scan

        zip_path = _collection_scan_path()
        previous_info, previous_rows = None, []
        if os.path.exists(zip_path):
            try:
                previous_info, previous_rows = run_busy(self, "Reading the last collection scan...", scan.read_scan, zip_path)
            except scan.ScanFileError:
                pass
        start = previous_info.root if previous_info and os.path.isdir(previous_info.root) else ""
        root = QFileDialog.getExistingDirectory(self, "Scan Collection Folder", start)
        if not root:
            return
        root = os.path.abspath(root)
        same_root = previous_info is not None and os.path.normcase(previous_info.root) == os.path.normcase(root)
        previous = {row.path: row for row in previous_rows} if same_root else {}
        stashed = scan.stash_path(zip_path, root)
        if not same_root and os.path.exists(stashed):
            # This folder was scanned before, then another one replaced it as the current scan.
            try:
                _old_info, old_rows = run_busy(self, "Reading the earlier scan of this folder...", scan.read_scan, stashed)
                previous = {row.path: row for row in old_rows}
                previous_rows = old_rows
            except scan.ScanFileError:
                pass
        mode = self._ask_cover_mode(any(row.cover for row in previous.values()))
        if mode is None:
            return
        covers, stamp = mode != "none", mode == "store"

        # The folder walk runs on a worker thread under the shared busy dialog; Cancel
        # returns at once and the event stops the walk (it checks it between entries).
        stop = threading.Event()
        listed = run_busy(
            self, "Listing comics…", lambda: list(scan.list_comics(root, stop.is_set)),
            cancellable=True, title="Scan Collection Folder", on_cancel=None,
        )
        if listed is None:
            stop.set()
            return
        if not listed:
            QMessageBox.information(self, "Scan Collection Folder", f"No comics found in:\n{root}")
            return

        rows: dict[str, scan.ScanRow] = {}
        to_read = []
        for item in listed:
            old = scan.reusable(previous, item, covers)
            if old is not None:
                rows[item.path] = old
            else:
                to_read.append(item)

        known_covers = {r.cover_key: r.cover for r in previous_rows if r.cover_key and r.cover} if covers else None
        with ProgressReporter(self, len(to_read), "Reading comics…", threshold=1,
                              title="Scan Collection Folder") as reporter:
            def _progress(done: int, total: int) -> None:
                reporter.set_label(f"Reading comics… {done:,} of {total:,}")
                reporter.set_value(done)

            read, complete = scan.read_comics(root, to_read, _progress, reporter.should_cancel, cover=covers,
                                             known_covers=known_covers, stamp=stamp)
        rows.update(read)
        read_count = len(read)
        if not complete:
            for item in to_read:  # not reached: keep what the last scan knew
                if item.path not in rows and item.path in previous:
                    rows[item.path] = previous[item.path]
        def _save() -> None:
            if previous_info is not None and not same_root and os.path.exists(zip_path):
                scan.stash_current(zip_path, previous_info)  # the other folder's scan is kept, not overwritten
            scan.write_scan(zip_path, scan.new_info(root, complete, APP_VERSION), list(rows.values()))
            if os.path.exists(stashed):
                os.remove(stashed)  # now the current scan

        try:
            run_busy(self, "Saving the scan...", _save, title="Scan Collection Folder")
        except OSError as exc:
            QMessageBox.warning(self, "Scan Collection Folder", f"Couldn't save the scan:\n{exc}")
            return
        summary = (f"{len(listed):,} comic(s) found, {read_count:,} read"
                   f"{' (the rest unchanged since the last scan)' if read_count < len(listed) else ''}.")
        if not complete:
            summary = ("Scan stopped. " + summary + " What was read is saved; scan again to carry on "
                       "from where it stopped.")
        answer = QMessageBox.question(
            self, "Scan Collection Folder",
            f"{summary}\n\nSaved to {zip_path}\n\nOpen the Collection Report now?",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.open_collection_report()

    def _build_report_in_background(self, build_report, info, rows):
        """build_report() on a worker thread, with a progress dialog, so the
        window stays alive while a collection of 100,000+ comics is analysed.
        The shared run_busy (it used to be a hand-rolled thread + dialog that
        only appeared above 500 rows)."""
        return run_busy(self, f"Analysing {len(rows):,} comics…", build_report, info, rows, title="Collection Report")

    def _ask_cover_mode(self, had_covers: bool) -> str | None:
        """What a scan does about covers: "none", "scan" (fingerprint each
        cover into the scan file) or "store" (also write it into the CBZ,
        as its ZIP comment -- core/cover_stamp.py). None: cancelled."""
        from PyQt6.QtWidgets import QInputDialog

        choices = {
            "Don't fingerprint covers": "none",
            "Fingerprint covers (kept in the scan file)": "scan",
            "Fingerprint covers and store them in the CBZ files (ZIP comment)": "store",
        }
        labels = list(choices)
        choice, ok = QInputDialog.getItem(
            self, "Scan Collection Folder",
            "Fingerprinting decodes each comic's first page, so a first scan takes longer. The Collection "
            "Report uses it to confirm duplicates by their covers and to find copies of one issue filed "
            "under different names.\n\nStoring it in the CBZ changes each file: it writes a comment at the end of "
            "the archive, makes no copy and cannot be undone. The fingerprint then stays with the comic if you "
            "move or rename it.",
            labels, 1 if had_covers else 0, False,
        )
        return choices[choice] if ok else None

    def open_collection_report(self) -> None:
        """Collection > Collection Report...: patterns and irregularities
        in the last scan (core/collection_report.py). Report-only: it
        never changes a file; each finding names the app action that
        fixes it."""
        from core import collection_scan as scan
        from core.collection_report import build_report
        from gui.collection_report_dialog import CollectionReportDialog

        zip_path = _collection_scan_path()
        others = scan.stashed_scans(zip_path)
        if others and os.path.exists(zip_path):
            from PyQt6.QtWidgets import QInputDialog
            try:
                current_info = run_busy(self, "Reading the collection scan...", scan.read_scan, zip_path)[0]
            except scan.ScanFileError:
                current_info = None
            options = {}
            if current_info is not None:
                options[f"{current_info.root}  (last scanned {current_info.scanned})"] = zip_path
            for path, info in others:
                options[f"{info.root}  (scanned {info.scanned})"] = path
            choice, ok = QInputDialog.getItem(self, "Collection Report", "Which folder's scan?",
                                              list(options), 0, False)
            if not ok:
                return
            zip_path = options[choice]
        if not os.path.exists(zip_path):
            QMessageBox.information(
                self, "Collection Report",
                "No collection scan yet. Use Tools > Collection > Scan Collection Folder... first -- or copy a "
                f"{scan.SCAN_FILE_NAME} made on another computer to:\n{os.path.dirname(zip_path)}",
            )
            return
        try:
            info, rows = run_busy(self, "Reading the collection scan...", scan.read_scan, zip_path,
                                  title="Collection Report")
        except scan.ScanFileError as exc:
            QMessageBox.warning(self, "Collection Report", str(exc))
            return
        report = self._build_report_in_background(build_report, info, rows)
        CollectionReportDialog(info, len(rows), report, self).exec()

    def open_find_duplicates_dialog(self) -> None:
        """Operations > Find Duplicates...: the same comic loaded more than
        once (another release, resolution or format), with the best copy
        suggested -- see core/duplicates.py. Ticked copies go to the
        Recycle Bin and leave the list."""
        from redactor_common.gui.image_decode import decode_scaled

        from gui.duplicates_dialog import COVER_HEIGHT, DuplicatesDialog

        self._commit_current_edits()
        books = [b for b in self._target_books() if not b.load_error and b.page_names]
        if len(books) < 2:
            QMessageBox.information(self, "Find Duplicates", "Open (or select) at least two files to compare.")
            return
        sizes = self._ensure_page_sizes(books)
        self._ensure_fingerprints(books)

        kept_books, facts = [], []
        for book in books:
            fingerprint = self._dupe_fingerprints.get_cached(book, self._size_source.get(book))
            if fingerprint is None:
                continue  # fingerprinting was cancelled for this one
            stats = sizes.get(id(book))
            credit = self._credit_matches_for(book) or []
            meta = book.metadata
            filled = sum(
                1 for name in vars(meta)
                if name not in ("extra_elements", "page_count") and str(getattr(meta, name) or "").strip()
            )
            kept_books.append(book)
            facts.append(BookFacts(
                fingerprint=fingerprint,
                width=(stats.representative_width or 0) if stats else 0,
                pages=book.actual_page_count - len(credit),
                metadata_fields=filled,
                file_size=_file_size_bytes(book.path) or 0,
                web=meta.web or "",
            ))

        groups = run_busy(self, "Comparing comics...", find_duplicates, facts, cancellable=True, on_cancel=None)
        if groups is None:
            return  # cancelled
        if not groups:
            QMessageBox.information(self, "Find Duplicates", f"No duplicates among {len(kept_books)} file(s).")
            return
        labels = [os.path.basename(b.path) for b in kept_books]
        covers = [None] * len(kept_books)

        def _read_cover(index: int, _n: int) -> None:
            # Read and decoded straight to thumbnail size here, under the progress dialog
            # (the dialog used to decode every full-size cover while it was being built).
            image = decode_scaled(kept_books[index].read_first_page_bytes(), QSize(COVER_HEIGHT * 2, COVER_HEIGHT))
            covers[index] = image if not image.isNull() else None

        run_with_progress(
            self, [index for group in groups for index in group.members], _read_cover, "Reading covers...",
            threshold=LOAD_PROGRESS_THRESHOLD, cancellable=False,
            label_for=lambda index: f"Reading: {labels[index]}",
        )
        dialog = DuplicatesDialog(groups, facts, labels, covers, self)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        doomed = [kept_books[i] for i in dialog.ticked()]
        if not doomed:
            return
        unsaved = [b for b in doomed if b.dirty]
        if unsaved and not self._confirm_discard(f"move {len(unsaved)} file(s) with unsaved changes to the Recycle Bin"):
            return

        errors: list[str] = []
        gone: list[CbzBook] = []

        def _trash(book: CbzBook, _index: int) -> None:
            try:
                _trash_retrying(book.path)
                gone.append(book)
            except TrashError as exc:
                errors.append(f"{os.path.basename(book.path)}: {exc}")

        run_with_progress(
            self, doomed, _trash, "Moving duplicates to the Recycle Bin...", threshold=LOAD_PROGRESS_THRESHOLD,
            label_for=lambda book: f"Recycling: {os.path.basename(book.path)}",
        )
        if gone:
            gone_ids = {id(b) for b in gone}
            self.books = [b for b in self.books if id(b) not in gone_ids]
            self._selected_rows = []
            self.undo_manager.clear()  # its entries could reference removed books
            self._update_undo_action()
            self._update_redo_action()
            self._rebuild_table()
            self._show_idle_panel()
        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Couldn't Be Moved", wrapped_errors(errors))
        self._update_status()
        if gone:
            self.statusBar().showMessage(f"Moved {len(gone)} duplicate(s) to the Recycle Bin.", 10000)

    def open_history_dialog(self) -> None:
        """Tools > History...: every tag change this program made (core/history.py), with
        Restore Old Values. The restore itself runs on the dialog's worker thread, so the
        wrapper only notes the path; loaded books that were restored are reloaded from disk
        here, on the GUI thread, once the dialog is closed."""
        from redactor_common.gui.history_dialog import HistoryDialog

        self._commit_current_edits()
        # Opt-in (owner decision 2026-10-14): off by default, nothing recorded until the user asks.
        title = "History"
        if not history.history_enabled():
            if not os.path.exists(history.journal_file_path()):
                answer = QMessageBox.question(
                    self, "History",
                    "History is off. Turn it on? From then on, tag changes this program saves are recorded "
                    "here. Nothing has been recorded so far.",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if answer != QMessageBox.StandardButton.Yes:
                    return
                history.set_history_enabled(True)
            else:
                title = "History (recording is off)"
        restored: list[str] = []

        def apply_restore(path: str, values: dict) -> str:
            problem = history.apply_restore(path, values)
            if not problem:
                restored.append(os.path.normcase(os.path.abspath(path)))
            return problem

        HistoryDialog(history.get_journal(), apply_restore, self, title).exec()
        self._reload_restored(restored)

    def _reload_restored(self, paths: list[str]) -> None:
        """Re-reads the loaded books at `paths` from disk and refreshes their rows."""
        wanted = set(paths)
        books = [b for b in self.books if os.path.normcase(os.path.abspath(b.path)) in wanted]
        if not books:
            self._update_status()
            return
        dirty = [b for b in books if b.dirty]
        if dirty:
            # Reloading throws unsaved edits away: ask, like Refresh and Remove do. No keeps those files
            # as they are in the list (the restored values stay on disk; the clean files still reload).
            if not self._confirm_discard(f"reload {len(dirty)} restored file(s) that have unsaved edits from disk"):
                books = [b for b in books if not b.dirty]
                if not books:
                    self._update_status()
                    return
        selected = [self.books[row] for row in self._selected_rows if row < len(self.books)]
        for book in books:
            reload_book(book, book.path)
        self._after_redact(books, selected)  # same refresh: stale undo states dropped, rows rebuilt
        self.statusBar().showMessage(f"Restored and reloaded {len(books)} file(s) from the history.", 8000)

    def open_known_credit_pages_dialog(self) -> None:
        from gui.credit_pages_dialogs import KnownCreditPagesDialog

        KnownCreditPagesDialog(self._known_credits, self).exec()
        self._refresh_all_credit_cells()

    # ------------------------------------------------------------------
    # Import
    # ------------------------------------------------------------------

    def convert_foreign_archives_dialog(self) -> None:
        """Import > Convert to CBZ: converts the list's unconverted rows
        (the selected ones, or all of them if none are selected) in
        place. With nothing unconverted in the list, falls back to
        picking files from disk, as before."""
        selected = [self.books[r] for r in self._selected_rows if self.books[r].needs_conversion]
        in_list = selected or [book for book in self.books if book.needs_conversion]
        if in_list:
            self.convert_books_to_cbz(in_list)
            return

        paths, _ = QFileDialog.getOpenFileNames(
            self, "Convert to CBZ", "", "Comic Archives (*.cbr *.cbt *.cb7 *.epub *.cbz)"
        )
        if not paths:
            return
        paths = [p for p in paths if path_needs_conversion(p)]
        if not paths:
            QMessageBox.information(self, "Nothing to Convert", "Those files are already real CBZ files.")
            return
        # Picking files here already says "convert these" -- no prompt;
        # what happens to the originals comes from the conversion policy
        # like every other conversion.
        should_delete = app_settings.load_conversion_policy().originals
        resize = self._resize_for_convert(len(paths))

        errors: list[str] = []
        converted: list[str] = []

        def _step(path: str, _index: int) -> None:
            new_path = self._convert_path(path, should_delete, errors, resize)
            if new_path:
                converted.append(new_path)

        self._run_conversions(paths, _step, lambda p: f"Converting: {os.path.basename(p)}")

        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed to Convert", wrapped_errors(errors))
        if converted:
            QMessageBox.information(
                self, "Conversion Complete", f"Converted {len(converted)} file(s) to .cbz."
            )
            self._load_paths(converted)

    def convert_books_to_cbz(self, books: list[CbzBook]) -> None:
        """Converts listed-but-unconverted rows in place: each row is
        replaced by the converted .cbz, keeping its position. Asks
        whether to move the originals to the Recycle Bin."""
        books = [book for book in books if book.needs_conversion]
        if not books:
            self.statusBar().showMessage("Convert to CBZ: those files are already real CBZ files.", 8000)
            return
        policy = app_settings.load_conversion_policy()
        originals = {
            ORIGINALS_RECYCLE: "The originals will be moved to the Recycle Bin afterwards.",
            ORIGINALS_KEEP: "The originals will be kept next to the new .cbz files.",
            ORIGINALS_QUARANTINE: "The originals will be moved to a 'converted originals' quarantine folder "
                                  "afterwards, with an undo log.",
        }[policy.originals]
        answer = self._confirm_convert(
            f"Convert {len(books)} file(s) to CBZ?\n\n"
            "Each converted file is checked (it opens, and has as many pages "
            f"as the original) before anything else happens. {originals}\n\n"
            "(Change this in Tools > Preferences > Conversion.)",
            policy.dry_run_first,
        )
        if answer is None:
            return
        if answer == CONVERT_DRY_RUN:
            self._show_conversion_dry_run([book.path for book in books], policy)
            return
        self._convert_books(books, policy.originals, self._resize_for_convert(len(books)))

    def _confirm_convert(self, text: str, dry_run_default: bool) -> str | None:
        """The convert confirmation: CONVERT_NOW, CONVERT_DRY_RUN (its "Dry run first" box ticked: list what
        would happen, change nothing) or None (No). The box starts as the conversion policy says."""
        box = QMessageBox(QMessageBox.Icon.Question, "Convert to CBZ", text,
                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, self)
        box.setDefaultButton(QMessageBox.StandardButton.Yes)
        dry_run = QCheckBox("Dry run first: list what would happen and change nothing")
        dry_run.setChecked(dry_run_default)
        box.setCheckBox(dry_run)
        if box.exec() != QMessageBox.StandardButton.Yes:
            return None
        return CONVERT_DRY_RUN if dry_run.isChecked() else CONVERT_NOW

    def _show_conversion_dry_run(self, paths: list[str], policy) -> None:
        lines = [conversion_originals.plan_line(path, policy) for path in paths]
        box = QMessageBox(
            QMessageBox.Icon.Information, "Dry run: nothing was changed",
            f"{len(lines)} file(s) would be converted to CBZ. Nothing was converted, moved or deleted.\n\n"
            "Run Convert to CBZ again and untick 'Dry run first' to do it.",
            QMessageBox.StandardButton.Ok, self,
        )
        box.setDetailedText("\n".join(lines))
        box.exec()

    def open_preferences_dialog(self) -> None:
        """Tools > Preferences... (Ctrl+,): see gui/preferences.py."""
        from gui.preferences import make_dialog

        make_dialog(self).exec()

    def open_gcd_local_settings_dialog(self) -> None:
        from gui.gcd_local_settings_dialog import GcdLocalSettingsDialog

        GcdLocalSettingsDialog(self).exec()

    def open_comicrack_settings_dialog(self) -> None:
        from gui.comicrack_settings_dialog import ComicRackSettingsDialog

        ComicRackSettingsDialog(self).exec()

    def open_gcd_local_lookup_dialog(self) -> None:
        self._open_local_lookup(
            "GCD Local Database", app_settings.load_gcd_local_database, self.open_gcd_local_settings_dialog,
            "No local GCD database is set up yet. It's a free download from the "
            "Grand Comics Database (you need a comics.org account).\n\n"
            "Open Tools > GCD Local Database... for instructions?",
        )

    def compare_library_with_gcd(self) -> None:
        from gui.gcd_compare_flow import compare_library_with_gcd

        compare_library_with_gcd(self)

    def open_comicrack_lookup_dialog(self) -> None:
        self._open_local_lookup(
            "ComicRack Library Database", app_settings.load_comicrack_database, self.open_comicrack_settings_dialog,
            "No ComicRack library has been converted yet -- it's built from ComicRack's "
            "ComicDb.xml file.\n\nOpen Tools > ComicRack Library Database... to build it?",
        )

    def _open_local_lookup(self, name: str, load_path, open_settings, not_set_up: str) -> None:
        """Look Up via a local database (GCD's dump or a converted ComicRack
        library): needs its file set in Settings first -- if it isn't,
        explain and offer to open that dialog rather than just failing."""
        from core.gcd_local import GcdLocalError, open_database
        from gui.gcd_local_lookup_dialog import GcdLocalLookupDialog

        path = load_path()
        if not path:
            reply = QMessageBox.question(
                self, name, not_set_up,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            if reply == QMessageBox.StandardButton.Yes:
                open_settings()
            path = load_path()
            if not path:
                return
        try:
            database = open_database(path)
        except GcdLocalError as exc:
            QMessageBox.warning(self, name, f"{exc}\n\nCheck Tools > {name}...")
            return
        self._run_lookup_dialog(
            GcdLocalLookupDialog, f"{name} lookup",
            factory=lambda books: GcdLocalLookupDialog(books, database, self),
        )

    def _convert_books(
        self, books: list[CbzBook], delete_originals: bool | str, resize: ResizeOptions | None = None
    ) -> None:
        errors: list[str] = []
        converted = 0

        def _step(book: CbzBook, _index: int) -> None:
            nonlocal converted
            new_path = self._convert_path(book.path, delete_originals, errors, resize)
            if new_path is None:
                return
            try:
                row = self.books.index(book)
            except ValueError:
                return
            new_book = CbzBook(new_path)
            if new_book.load_error:
                errors.append(f"{os.path.basename(new_path)}: {new_book.load_error}")
            self.books[row] = new_book
            self._refresh_table_row(row, new_book)
            converted += 1

        self._run_conversions(books, _step, lambda book: f"Converting: {os.path.basename(book.path)}")
        if errors:
            from redactor_common.core.error_summary import wrapped_errors
            QMessageBox.warning(self, "Some Files Failed to Convert", wrapped_errors(errors))
        self._visible_rows.schedule()
        self._on_selection_changed()
        self._update_status()
        self.statusBar().showMessage(f"Converted {converted} of {len(books)} file(s) to CBZ.", 8000)

    def _target_books(self) -> list[CbzBook]:
        """The selected book(s), or every loaded book if none is
        selected -- same fallback epubredactor's own lookup dialogs
        use, so "look up this one file", "look up these N I selected",
        and "look up everything I loaded" all work without a separate
        mode switch."""
        if self._selected_rows:
            return [self.books[row] for row in self._editable_selected_rows()]
        return [book for book in self.books if not book.needs_conversion]

    def _no_targets_message(self, verb: str = "") -> tuple[str, str]:
        """(title, text) for a command that found nothing in _target_books():
        nothing loaded, or only rows still waiting for Convert to CBZ selected
        (or loaded) -- which used to be told "Load some files first"."""
        selected = [self.books[r] for r in self._selected_rows if r < len(self.books)]
        pool = selected or self.books
        if pool and all(book.needs_conversion for book in pool):
            which = "The selected file(s) are" if selected else "Every loaded file is"
            return "Convert to CBZ First", (
                f"{which} still CBR/CB7/CBT/EPUB (or not really a ZIP), and this app only edits CBZ files. "
                "Convert them first: right-click > Convert ... to CBZ, or Repair > Convert to CBZ."
            )
        return "No Files", "Open some files first" + (f" (or select the ones to {verb})." if verb else ".")

    def _tell_no_targets(self, verb: str = "") -> None:
        QMessageBox.information(self, *self._no_targets_message(verb))

    def _run_lookup_dialog(self, dialog_class, label: str, factory=None) -> None:
        """Shared flow for every online lookup dialog (Comic Vine, GCD,
        ...): they all take (target_books, parent) and expose the same
        accepted_metadata() -> {index: {field: value}} shape (see
        gui/comicvine_browse_dialog.py / gui/gcd_lookup_dialog.py), so
        opening one, applying its results, and refreshing the affected
        rows is identical regardless of which source it is. `label`
        names the source for the undo-stack entry (e.g. "Comic Vine
        lookup")."""
        self._commit_current_edits()
        target_books = self._target_books()
        if not target_books:
            self._tell_no_targets("")
            return

        dialog = factory(target_books) if factory else dialog_class(target_books, self)
        review_check = _add_review_checkbox(dialog)
        if dialog.exec() != dialog_class.DialogCode.Accepted:
            return

        metadata_changes = dialog.accepted_metadata()  # index into target_books -> {field: value}
        if not metadata_changes:
            return

        if review_check is not None and review_check.isChecked():
            metadata_changes = self._resolve_overwrite_conflicts(target_books, metadata_changes)
            if metadata_changes is None:
                return  # user cancelled outright
            if not any(metadata_changes.values()):
                return  # every field was unticked

        self._push_undo(label, target_books)
        for index, fields in metadata_changes.items():
            book = target_books[index]
            for attr, value in fields.items():
                setattr(book.metadata, attr, value)
            book.dirty = True
            row = self.books.index(book)
            self._refresh_table_row(row, book)
            if self._selected_rows == [row]:
                page_count_text = f"{book.actual_page_count} page(s)"
                self._show_book_in_panel(book, page_count_text)
        self._update_status()
        if app_settings.load_save_after_lookup():
            self._save_rows([self.books.index(target_books[i]) for i in metadata_changes])

    def _resolve_overwrite_conflicts(
        self, target_books: list[CbzBook], metadata_changes: dict[int, dict[str, str]]
    ) -> dict[int, dict[str, str]] | None:
        """Thin wrapper around the shared redactor_common.gui.
        overwrite_review_dialog.resolve_overwrite_conflicts() -- applies
        uniformly no matter which path produced the changes (a lookup,
        bulk edit, or Parse Filename all funnel through this same
        method). This is the standard confirmation step for every
        metadata-writing path that could clobber existing data, not an
        opt-in extra: "we can be sure what is the real data" means
        seeing the actual old/new comparison, not trusting one
        batch-wide Overwrite-All/Keep-Existing choice. See that
        function's own docstring for the skip-when-clean / per-field
        ticked-vs-unticked behavior; kept as a thin per-project wrapper
        (rather than calling the shared function directly at each of
        this file's three call sites) so `_field_label` doesn't need
        threading through each one separately.

        Returns the changes to actually apply (every field whose
        checkbox is still ticked when Apply is clicked), or None if the
        user cancelled outright."""
        return resolve_overwrite_conflicts(self, target_books, metadata_changes, _field_label)

    def open_comicvine_lookup_dialog(self) -> None:
        self._run_lookup_dialog(ComicVineBrowseDialog, "Comic Vine lookup")

    def open_gcd_lookup_dialog(self) -> None:
        self._run_lookup_dialog(GcdLookupDialog, "Grand Comics Database lookup")

    def open_manga_lookup_dialog(self) -> None:
        self._run_lookup_dialog(MangaLookupDialog, "Manga lookup")

    def open_bedetheque_lookup_dialog(self) -> None:
        """Checked here, before ever constructing BedethequeLookupDialog
        (which needs cloudscraper to get past Bedetheque's Cloudflare
        protection -- see core/bedetheque_lookup.py) -- one clear
        message and a clean return, rather than letting the dialog's
        own constructor raise ImportError up into the generic crash
        handler."""
        try:
            import cloudscraper  # noqa: F401 -- import-only check; actual use is in core/bedetheque_lookup.py
        except ImportError:
            QMessageBox.critical(
                self,
                "Missing Dependency",
                'Looking up via Bedetheque needs the "cloudscraper" package, which isn\'t '
                "installed.\n\nInstall it with:\n\npip install cloudscraper",
            )
            return
        self._run_lookup_dialog(BedethequeLookupDialog, "Bedetheque lookup")

    def open_api_keys_dialog(self) -> None:
        """Tools > API Keys...: the Comic Vine key and the GCD account in one dialog."""
        from gui.api_keys_dialog import ApiKeysDialog

        ApiKeysDialog(self).exec()

    # ------------------------------------------------------------------
    # Settings menu: Genres / Languages
    # ------------------------------------------------------------------

    def open_genre_settings_dialog(self) -> None:
        def load_defaults_fn() -> list[tuple[str, str]]:
            return [(g, g) for g in app_settings.load_visible_default_genres()]

        def load_custom_fn() -> list[tuple[str, str]]:
            return [(g, g) for g in app_settings.load_custom_genres()]

        def add_dialog_fn(parent_widget) -> None:
            text, ok = QInputDialog.getText(parent_widget, "Add Genre", "New genre name:")
            if ok and text.strip():
                app_settings.add_custom_genre(text.strip())

        dialog = ManageListDialog(
            "Add/Remove Genres",
            load_defaults_fn, load_custom_fn, add_dialog_fn,
            remove_custom_fn=app_settings.remove_custom_genre,
            hide_default_fn=app_settings.hide_default_genre,
            restore_defaults_fn=app_settings.restore_default_genres,
            parent=self,
        )
        dialog.exec()

    def open_language_settings_dialog(self) -> None:
        def load_defaults_fn() -> list[tuple[str, str]]:
            return [(code, f"{name} ({code})") for code, name in app_settings.load_visible_default_languages()]

        def load_custom_fn() -> list[tuple[str, str]]:
            return [(code, f"{name} ({code})") for code, name in app_settings.load_custom_languages()]

        def add_dialog_fn(parent_widget) -> None:
            code, ok = QInputDialog.getText(
                parent_widget, "Add Custom Language", 'Language code (ISO 639-1, e.g. "pt" for Portuguese):'
            )
            code = code.strip()
            if not (ok and code):
                return
            name, ok = QInputDialog.getText(parent_widget, "Add Custom Language", "Display name for this language:")
            if ok and name.strip():
                app_settings.add_custom_language(code, name.strip())

        dialog = ManageListDialog(
            "Add/Remove Languages",
            load_defaults_fn, load_custom_fn, add_dialog_fn,
            remove_custom_fn=app_settings.remove_custom_language,
            hide_default_fn=app_settings.hide_default_language,
            restore_defaults_fn=app_settings.restore_default_languages,
            parent=self,
        )
        dialog.exec()

    # ------------------------------------------------------------------
    # Help menu
    # ------------------------------------------------------------------

    def open_about_dialog(self) -> None:
        dialog = AboutDialog(
            app_name=APP_NAME,
            app_version=APP_VERSION,
            release_label="",  # the dated APP_VERSION is the release name ("ver 2026-...")
            icon_path=resource_path("assets", "icon.ico"),
            about_path=resource_path("ABOUT.md"),
            component_versions={"redactor_common": REDACTOR_COMMON_VERSION},
            repo_url=APP_REPO_URL,
            component_repo_urls={"redactor_common": REDACTOR_COMMON_REPO_URL},
            parent=self,
        )
        dialog.exec()

    def open_changelog_dialog(self) -> None:
        ChangelogDialog(resource_path("CHANGELOG.md"), parent=self).exec()

    def open_credits_dialog(self) -> None:
        CreditsDialog(resource_path("CREDITS.md"), parent=self).exec()

    # ------------------------------------------------------------------
    # Misc
    # ------------------------------------------------------------------

    def _update_status(self) -> None:
        changed = sum(1 for book in self.books if book.dirty)
        message = f"{len(self.books)} file(s) loaded, {changed} with unsaved changes"
        unconverted = sum(1 for book in self.books if book.needs_conversion)
        if unconverted:
            message += f", {unconverted} need converting to CBZ"
        problem = history.take_warning()  # a journal problem never fails a save: shown here, once
        if problem:
            message += f". {problem}"
        self.statusBar().showMessage(message)

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt override signature
        self._commit_current_edits()
        changed = [book for book in self.books if book.dirty]
        if changed:
            reply = QMessageBox.question(
                self,
                "Unsaved Changes",
                f"{len(changed)} file(s) have unsaved changes. Close anyway?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        # Column widths are only persisted here (not live on every
        # resize-drag tick) -- order and visibility persist immediately
        # since a header-menu toggle should be reflected right away,
        # but a width is only worth writing once, when it's settled.
        header = self.table.horizontalHeader()
        widths = {key: header.sectionSize(self._col_index[key]) for key in self._column_keys}
        app_settings.save_column_widths(widths)

        event.accept()
