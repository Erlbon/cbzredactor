# Developing CBZ Redactor

This page is for people who work on the code. If you want to use the program, read [README.md](../README.md).

CBZ Redactor is a PyQt6 program. It is one of the Redactor family
([epubredactor](https://github.com/Erlbon/epubredactor), [mp3redactor](https://github.com/Erlbon/mp3redactor),
[videoredactor](https://github.com/Erlbon/videoredactor), [folderredactor](https://github.com/Erlbon/folderredactor)).
The family shares its window and core code through [redactor_common](https://github.com/Erlbon/redactor_common), which
`requirements.txt` pins to a tag. The first release was on 2026-09-06.

## Layout

| Path | Contents |
| --- | --- |
| `main.py` | Starts the window, or the command line when the first argument is a command |
| `core/` | The work on files and metadata. No Qt |
| `gui/` | The windows and dialogs |
| `cbzcli/` | The command line, on top of `redactor_common.cli` |
| `test_*.py` | The tests, in the repository root |
| `installer/`, `cbzredactor.spec`, `build_exe.bat` | The Windows build |
| `docs/releases/` | The text of each release |

`README.md`, `CHANGELOG.md`, `ABOUT.md` and `CREDITS.md` are bundled with the program. The program shows the last three
in its Help menu. `test_cli.py` checks that the "Command line" section of the README names every command, option, step
and field.

## Run from source

```bash
python ../redactor-build-tools/devenv/venv_sync.py .   # this repo's own .venv at the redactor_common pin (never pip
                                                       # install -r requirements.txt into the shared Python)
.venv\Scripts\python main.py                           # .venv/bin/python on Linux
```

From source, the command line is `python main.py COMMAND ...`.

## Tests

The tests are plain pytest. The `core/` modules need no Qt. The window layer has no complete unit tests, as in the
sister apps. Tests with a real (offscreen) `QApplication` cover the parts where a regression is easy to miss and
costly:

- the overwrite review in `gui/main_window.py` and `redactor_common.gui.overwrite_review_dialog`, which protects data
  on several paths that write metadata
- the link between hidden columns and hidden panel fields
- the switch that collapses the side panel
- column sorting, and more

```bash
.venv\Scripts\python -m pytest     # as the pre-push hook does (pytest itself comes from the shared Python)
```

The pre-push hook runs the full suite before every push. GitHub Actions runs it on Windows and Linux
(`.github/workflows/tests.yml`).

## Build for Windows

Do this on a Windows machine. PyInstaller builds only for the system it runs on.

1. Install Python 3.11 or later from python.org, and tick "Add python.exe to PATH".
2. Install [Inno Setup 6](https://jrsoftware.org/isdl.php).
3. Copy this repository to the machine, with
   [redactor-build-tools](https://github.com/Erlbon/redactor-build-tools) next to it.
4. Run `build_exe.bat`. It makes or refreshes a clean `.venv-build` with `venv_sync.py --build`, and builds with it.

The results are `dist\cbzredactor.exe` (one file) and `dist\cbzredactor-setup.exe` (the installer).

## Build for Linux

The Linux build uses Docker and the shared tools in
[redactor-build-tools](https://github.com/Erlbon/redactor-build-tools). Run these from that repository:

```bash
./linux-build/build.sh /path/to/cbzredactor cbzredactor.spec --test
./linux-build/package.sh /path/to/cbzredactor cbzredactor "The ƆBZ Redactor"
```

The result is `cbzredactor-linux-x86_64.tar.gz`, one program with Python and Qt inside. It needs glibc 2.35 or newer.

## Release a new version

1. Run `python bump_version.py`.
2. Add an entry to `CHANGELOG.md`.
3. Commit and push.
4. Write `docs/releases/v<build>.md`.
5. Run `.venv\Scripts\python -m redactor_common.release publish`. It builds and publishes the Windows files.

`.github/workflows/release.yml` then builds the Linux file and adds it to the release.

## Design notes

### ComicRack and ComicTagger

A CBZ is a ZIP of page images, with an optional `ComicInfo.xml` in its root. ComicRack (no longer developed) created
that file, and the [Anansi Project](https://anansi-project.github.io/docs/comicinfo/intro) documents it. ComicTagger is
the tool that is developed today. This was checked against ComicTagger's own source (`comicapi/tags/comicrack.py`):

- Its comma-separated form for Genre, Characters, Teams, Locations, StoryArc and credits is the same as ours.
- It reads `Web` as several URLs with **spaces** between them. We treat `Web` as plain text, so nothing conflicts.
- It writes a file hash into `ScanInformation` for its own duplicate check. We treat that field as plain text.
- It understands four fields of the 2.1 **draft** that we also support: Translator, Tags, StoryArcNumber and GTIN. So
  does Kavita. A reader that knows only 2.0 ignores them.

### Saving

- A save replaces only `ComicInfo.xml`. Every page is copied byte for byte into a new archive, which then takes the
  place of the old file. The save makes no Recycle Bin copy.
- `PageCount` always comes from the images in the archive, never from the form. A different stored value is marked in
  the list.
- Only Resize Images, and a conversion with resizing, encode pages again.
- `<Pages>` data that is already in a file is kept through load, edit and save.
- Page order is numeric. A plain text sort put page 10 before page 2 in real archives. `__MACOSX/._name.jpg` entries
  are not pages.
- `gui/main_window.py` clears the Undo stack after Redact, because the files on disk have changed.
- Undo covers metadata edits only. File operations (rename, export, save) are separate actions that the user confirms
  or starts.

### Overwrite review and lookups

- Bulk edit, Parse Filename and Read Filename Tags show the review when a value would be replaced. Fields that were
  empty start ticked; replacements start unticked. With nothing to replace, there is no review.
- A lookup shows the review only when "Review changes before applying" is ticked in its window (off by default).
- After a lookup, the files are saved at once unless that setting is off (on by default).

### Conversion

- CBZ is the only format that the program writes. RAR and 7z cannot be rewritten safely. Tar could be, but comic
  readers and ComicInfo tools expect a ZIP, so CBT is not a special case.
- The real format comes from the first bytes of the file. A `.cbr` that is really a ZIP is copied without unpacking. A
  `.cbz` that is really RAR, 7z or tar first gets its true extension.
- Every new `.cbz` must open, pass its CRC checks and hold as many images as were extracted. Only then does the
  original move, through `send2trash` or to the quarantine folder.
- **CBR** uses the `rarfile` package, which runs an external program: `unrar`, `unar`, `bsdtar` or `7z` on `PATH`. A
  bundled Windows binary is a likely next step, as
  [keyfinder-cli-windows](https://github.com/Erlbon/keyfinder-cli-windows) does for FFmpeg. It is not done.
- **CBT** uses Python's own `tarfile`. **CB7** uses the `py7zr` package, with no external program.
- **EPUB** comics go through `core/epub_comic.py`.
- Until the user saves the Conversion page in Preferences, the policy equals the older settings
  (`core/conversion_originals.py`), so nothing changes silently.
- In the resize question for a batch, "Don't ask again" sets Always (button Resize While Converting) or Never (button
  Convert Without Resizing).
- In the question when files are opened, the "remember" box stores only Convert Now or Add Unconverted. It never stores
  the Recycle Bin or resize choice.

### Lookups

- **File names:** the guess removes scene notes at the end first. `Batman 001 (2016) (Digital) (Empire).cbz` gives the
  series "Batman" and the number 1. The same parser serves Read Filename Tags, and handles the `.webp.cbz` ending that
  CbxConverter adds. Only whole bracketed phrases count as tags, so "Empire" in a title stays.
- **Comic Vine** follows the two steps of ComicRack's "Comic Vine Scraper" plugin. The series are ranked by name words,
  an issue count that can hold the number, and a start year not after the file's year. The cover match only
  preselects. The chosen series is remembered for the next file of the same series.
- **Grand Comics Database** follows [GCD's API wiki](https://github.com/GrandComicsDatabase/gcd-django/wiki/API). It
  needs a series and a number. Its answers are alphabetical ("Watchmen" gives dozens of "Before Watchmen: ..."), so we
  read all the result pages and put an exact name first. We send the year, which usually saves requests. We also try
  " - " as ":" ("G.I. Joe - A Real American Hero"). The batch stops when the hourly limit is reached.
- **GCD Local Database** reads GCD's SQLite dump (`current.zip`), read-only. The match uses words and ignores
  punctuation, so "Mangaverse - Ghostlocke" finds "Marvel Mangaverse: Ghostlocke". A start year in the name picks the
  right series. English editions come before translated reprints, which are under Other Matches.
- **ComicRack Library** converts `ComicDb.xml` (plain or zipped) to the table layout of the GCD dump. It takes about
  30 to 40 seconds for 234,000 books. A blank number also finds #1, here and in the GCD lookup, because Comic Vine
  numbers one-shots #1.
- **Compare Library with GCD** matches series by name, start year, publisher and shared issue numbers, and checks the
  publication years. It covers Comic Vine volumes that GCD keeps inside an older series, and runs that GCD splits. Each
  match records how it was made. The result is a database and CSV files: series and issues not in GCD, and GCD issues
  that lack credits, characters or a summary that the library has. Covers are not compared.
- **Bedetheque** is behind Cloudflare, so it needs the optional `cloudscraper` package. Without it the user gets a
  message.
- **Manga** pairs AniList and MangaUpdates by title and start year, with one pair of requests for each series. Requests
  to AniList are two seconds apart. A title found exactly in both scores 95%, in one 85%, and a looser match less. If
  one service is down, the other still answers. Japanese manga gets Manga = YesAndRightToLeft, and an adults-only title
  gets that age rating.
- Comic Vine, GCD, Bedetheque and Manga lookups store the page they used in `Web`.

### Credit pages, duplicates and the collection report

- Credit pages and duplicates are matched by a small fingerprint of the image, so a page is found after resizing or
  encoding again. Blank pages are never learned, because they match every blank page.
- Candidates that were not learned get hints (a "zzzz_..." name, a scan group in the name, an odd shape), but are never
  ticked for the user. After a removal, `PageCount` and the page entries are corrected.
- Duplicates compare story pages about one third and two thirds into the book, with some slack, because ads and credit
  pages move the page numbers. Files that share a Comic Vine or GCD link in `Web` are grouped too.
- The copy to keep has the highest resolution, then the most pages without credit pages, then the most filled fields,
  then the largest file.
- The Size column uses the median width of single pages, so spreads and one large cover do not change it. It reads
  only the image headers.
- The collection scan reads each archive's table of contents and `ComicInfo.xml`. It reads the first page only for
  cover fingerprints. It can write the fingerprint into the ZIP comment (`core/cover_stamp.py`), in place.
- The collection report learns the folder layout from the collection. A series is its name and its volume ("vN" in the
  file or folder name). TPBs belong with their series, and spin-offs in the parent's folder are left alone. If several
  folders fit a file, the report asks and does not guess. The suggested name is
  `{series} {number3} ({publisher}, {year}-{month2})`, in Library Organizer form.

### Resizing

Resizing uses [Pillow](https://python-pillow.org/), so it needs no ImageMagick. A page that is wider than tall, or
square, is a double page and gets twice the width. The options follow
[CbxConverter](https://github.com/tomek-o/CbxConverter). JPEG and WebP use the quality setting, and PNG stays lossless.
Pages are processed in parallel. A change of format encodes and renames every page. There is no upscaling, because it
cannot add detail.

### History

- The history is a file next to the settings. A save that changes no field records nothing, and the scan stamp and
  `PageCount` are never recorded.
- A Redact records its change where the file was saved. The rename or move after it carries the entry along once it has
  happened. The entry still shows where the change was made.
- A Redact that removed or resized pages is marked as such. Its page images are only in the Recycle Bin.
- A problem with the history never stops a save. The status bar shows it once.
- The on/off setting is a section of Export Settings. The history file itself is never exported.

### Window

- The theme is the shared `redactor_common.gui.theme.apply_theme()`. The dark style of the system often shows a selected
  row too weakly.
- The toolbar and the right-click menu use the same `QAction` objects as the menus, so they stay the same.
- There are no Ctrl+Alt shortcuts, because they clash with AltGr on many keyboards.
- Column order, visibility and widths are saved by column name, so a new column cannot disturb them. The sort order is
  not saved. Every ComicInfo field is an optional column, as in ComicRack.
- A hidden field is still written by a lookup, Parse Filename, Search and Replace and Change Case.
- The panel ignores the mouse wheel over its combo and spin boxes. Before, a scroll changed their values.
- The Genre and Language pickers are searchable dialogs. A plain menu became too long for the screen.
- Renaming one file uses `redactor_common.gui.rename_single_file.rename_single_file()`. Rename and Parse Filename share
  one pattern history.
- Open Folder and Refresh List leave out the Redactor apps' own temporary and backup files, such as a
  `.redact-orig.cbz` from a Redact that was interrupted.

## Not done yet

- **Page types.** The user cannot edit the `<Pages>` data (FrontCover, Story, BackCover and so on).
- **Other sources.** [Metron](https://metron.cloud/), whose fields match ComicInfo almost one to one, and
  [MangaDex](https://api.mangadex.org/) were planned. A new source follows the shape of `core/comicvine_lookup.py` and
  `core/gcd_lookup.py`: one `core/<source>_lookup.py` and one `gui/<source>_lookup_dialog.py`.

## Licence of PyQt6

Riverbank Computing licenses PyQt6 under GPL v3 or a paid commercial licence. This project uses GPL v3 or later to
match.
