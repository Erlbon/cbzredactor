# Changelog

## 2026-12-27#01 -- the Recycle Bin never takes the wrong file

- **Folders with a name that ends in a dot or a space, such as `R.E.M.`:** Windows drops the dot. Thus the Recycle Bin found
  no file, or it took the file with the same name from a folder `R.E.M` beside it. Now the program does not send such a file
  to the Recycle Bin. It keeps the file and tells you. If you chose a fallback folder, the file goes there.
- **Some shared messages are clearer:** in the duplicates, overwrite and list windows, and when a path is too long.
- The shared library is now redactor_common 2026-12-26-02.

## 2026-12-24#01 -- plain-English guide and clearer warnings

- **README.md is now a guide for users**, in plain English, with a warning before each task that changes files. The text
  for developers is in docs/DEVELOPING.md. The About text is new too.
- **Clearer messages in the program:** Redact, Resize Images and the collection scan now say what happens to the
  original files, and if there is a way back.
- **Corrected:** the note on a file that needs conversion now names the Repair menu. The lookup step and the Collection
  Report now name the Tools menu. The help of `convert` now says that it also converts EPUB comics.
- **Rename / Export / Move never replaces a file.** Before, an export could replace a file that appeared in the folder after
  the preview. On Linux, a rename could do the same. Now the program leaves that file alone and tells you.

## 2026-12-11#01 -- the erlbon logo in the About box

- **The About box has a bottom row**: "made by erlbon" on the left and the erlbon logo in the right corner. Both open
  https://erlbon.github.io. The logo is the new one, black on a light theme and white on a dark one.
- The family's shared library moves to redactor_common 2026-12-11-01, which brings it.

## 2026-12-02#03 -- Comics made into EPUBs convert to CBZ

- **A comic that someone has made into an EPUB now converts to a CBZ**, like a CBR (Open, Convert to CBZ and Redact all
  take .epub). Its pictures are copied unchanged, in the EPUB's reading order, as 001, 002, ... The EPUB's metadata goes
  into ComicInfo.xml (series and number from calibre, publisher, date, authors as Writer, language, summary, ISBN),
  with calibre's metadata.opf beside it filling the gaps.
- **An ordinary book EPUB is refused and left alone**: it converts only when at least 9 in 10 of its pages are
  pictures. Books belong in Epub Redactor.
- **calibre's separate cover:** when it is page 1 again (often sharper than the pages), it takes page 1's place, so the
  CBZ has no doubled first page. Any other cover goes in front as a page of its own.
- The Ext column says "EPUB", not "EPUB → ZIP".

## 2026-12-02#02 -- Comic Vine browser: Use Series Only

- **New button "Use Series Only"**, for an issue newer than Comic Vine's. It copies the series' details to the file
  (series, volume, publisher, credits, characters, teams, locations, story arc) from the series' newest issue before
  the file's number. The file keeps its own number, date and title. That issue's summary and Comic Vine link are left
  out too, since they describe that other issue. It works from the series list and from the issue list, and the
  file's line then says "series only, from #N". A series with no issues on Comic Vine yet gives series, volume and
  publisher.

## 2026-12-02#01 -- Comic Vine browser: better TPB matching

- **"TPB" is no longer searched for as part of the series name**, and a TPB is numbered by its volume, which is how
  Comic Vine numbers collected editions: "Batman - Year One TPB" and "(TPB)" are #1, "TPB v02" is #2.
- **A new download named "Saga v01 (2012) (Digital)" or "Invincible Vol 01 - ..." counts as a TPB**: a volume with no
  issue number is a collected edition.
- **For a TPB, of two series with the same name, the one that started nearer the TPB's year is ranked first.** Comic
  Vine keeps the collection as its own series, with the same name as the single issues, started with the first TPB. A
  series of another name still never wins on this.
- **A TPB's cover no longer pulls the single issues' series ahead.** A TPB often has #1's cover, so both series look
  alike; for a TPB the best-ranked look-alike is preselected, not the one whose scan is a point closer.
- Names in the collection's own convention ("3 Guns TPB v02 (Boom, 2015-10).cbz") now give the year and publisher to
  the lookups too (Comic Vine, GCD, Bedetheque and manga use the same guesser).

## 2026-12-01#02 -- Long series: only the file's issue while choosing

- **Looking at a long series in the series list fetches only the issue with the file's number**, in one request.
  Before, clicking on 2000 AD fetched all of its 2500 issues (26 requests out of Comic Vine's hourly allowance) just
  to show one cover. The whole list is still fetched when you open Browse Issues or run Auto, where it pays for itself
  over many files. A series of up to 100 issues is one request either way and works as before.
- When Comic Vine finds no issue with that exact number, the series list says so and points to Browse Issues (which
  also finds "1.0" for "1").
- The issue list now goes up to 10,000 issues (it stopped at 3,000).

## 2026-12-01#01 -- Comic Vine browser finds the issue of a one-shot

- **A series with only one issue now has that issue picked for you**, as a longer series does by number. A one-shot or
  graphic novel ("Batman - The Killing Joke (1988).cbz") has no number in its name, so before you had to choose the
  series and then the issue by hand. Now the series list shows its cover and Use applies it at once, and Auto carries
  on through such files too. A number that the series does not have still stops it.

## 2026-11-28#02 -- redactor_common 2026-11-28-01

- The family's shared library moves to 2026-11-28-01 (one pin across the family). Its changes since 2026-11-27-08
  (duplicate-tier wording, a docstring) do not touch anything this app uses, so nothing changes on screen.

## 2026-11-28#01 -- A failed lookup no longer loses the batch

- **A lookup that fails on one comic shows "(error)" on that row** (with the message in the details and the status
  line) instead of closing the lookup window and losing the results for every comic searched before it. The same goes
  for "Search This Item". This comes with redactor_common 2026-11-27#08.

## 2026-11-27#10 -- Command line and dialog fixes

- **Import Settings now changes the conversion settings after Preferences has been saved.** The whole conversion
  policy (when to convert, what happens to originals, the recent-file rule, the dry-run offer) is exported and
  imported; the quarantine and undo-log folders travel with the computer-only paths.
- **`rename -p ""` is refused** instead of renaming every file with the default pattern.
- **`set` accepts a plain decimal for CommunityRating only** ("3.5", not "0_1" or "1e0").
- **`redact` exits with 1 when a file could not be read**, like `info` and `set` do.
- **File and page names with `<` or `>` are shown as typed** in the page viewer, the Duplicates window and the
  credit-page windows.
- **The Collection Report's MB and Pages columns sort as numbers.**
- **Save List protects against spreadsheet formulas.** A cell starting with `=`, `+`, `-` or `@` gets a leading
  single quote.

## 2026-11-27#09 -- Lookup fixes

- **An odd answer from Comic Vine, GCD or Bedetheque no longer crashes the lookup.** A reply of the wrong shape is
  reported as an unreadable answer, or its odd parts are skipped, so the results already found are kept.
- **Comic Vine summaries show `&` and `'` properly and keep paragraphs and list items apart.**
- **Comic Vine dates with an unknown month or day** ("1985-00-00") leave Month and Day empty instead of writing 0.
- **A slash in the series or number ("Batman/Superman", issue 1/2) no longer breaks the GCD online search.** A year
  like "86" no longer sends the same GCD request twice.
- **The GCD login is only sent to www.comics.org over https.** Covers and any other address named in an answer are
  fetched without it, and links to other sites in an answer are not followed.
- **The manga lookup no longer writes the series' start date** as Year, Month and Day of every volume. "J.K. Rowling"
  stays as written, and underscores or asterisks inside words of a description are kept.
- **ComicRack import accepts months 1 to 12 only** (a Month of 20 is ignored).
- **Remove Account in API Keys waits for Save**, so Cancel keeps the account.
- **The Comic Vine browser reads and decodes each file's first page in the background.** The cover box says
  "Loading..." and a huge scan no longer freezes the window.

## 2026-11-27#08 -- Validate, Redact and scene name fixes

- **Fix ComicInfo issues no longer cuts real subtitles.** "Hulk (The Missing Years)" or "Batman (Variant Edition)" keep
  their brackets; only known scene tags, format words and release-group tags are removed from Title and Series.
- **A Year, Month or Day with spaces or line breaks round it is trimmed, not erased.**
- **File name number "0a" stays "0a"** in Parse Filename and Redact (it became "a").
- **One Comic Vine "not found" no longer stops Comic Vine for the whole Redact run.** Only a network error, a bad key
  or the rate limit does.
- **`redact --trash-dir` now says where the original went** instead of "Recycle Bin".
- **A learned credit-pages file that cannot be read for a moment is no longer overwritten.** New pages wait in memory
  and are saved with the old ones once the file can be read.

## 2026-11-27#07 -- Main window and panel fixes

- **Undo after Save no longer hides unsaved changes.** If a Save came after the edit you undo, the file still holds
  the newer values, so the comic is now marked Modified and Save All writes the undone values.
- **Selecting a comic no longer rewrites its Summary or Community Rating.** Only fields you changed in the panel
  are written back, so a rating of 3.75 or a Summary with trailing spaces stays as it was.
- **Restore from History asks before reloading a comic with unsaved edits.** Answering No keeps those edits.
- **Undo and Redo keep text you typed in the panel but have not committed yet.**
- **Opening a file that is already in the list no longer adds a second row.** The status bar says how many were
  already loaded, and edits and Delete now always act on the right row.
- **Apply with every row unticked in the overwrite review now counts as Cancel.** Nothing is written and what you
  typed stays in the panel (also for Parse Filename and Read Filename Tags).
- **Save All no longer freezes the window.** Each file is written in the background, the progress dialog keeps
  moving and Cancel responds at once (the file in progress finishes first).
- **The Preview reader follows a changed page list.** After Remove Pages, Clean Up or a rename, the page shown
  and the name displayed stay in step.

## 2026-11-27#06 -- Conversion and resize fixes

- **Converting a CBR, CB7 or CBT no longer loses a page to a name clash.** Two pages whose names differ only in
  capitals (`A.jpg`, `a.jpg`) overwrite each other when unpacked on Windows. The page count is now taken from the
  archive's own list, so the conversion is refused with a clear message and the original is kept.
- **Resize keeps the colour profile and the rotation of a page.** A page with an embedded colour profile keeps it,
  and a page that relied on its EXIF rotation is turned for real instead of showing sideways.
- **Resize settings stay within the Resize dialog's limits.** An imported settings file or hand-edited ini can no
  longer set a width of 1 pixel (or a quality or height outside the dialog's range) for conversions, the command
  line and Redact.

## 2026-11-27#05 -- Find Duplicates fixes

- **Find Duplicates no longer groups a whole manga series.** Comics sharing a series page as their Web link (the
  manga lookup writes one for every volume) are no longer treated as copies of one comic and ticked for the Recycle
  Bin. Only a link to a single Comic Vine, GCD or Bedetheque issue still groups by link.
- **Find Duplicates is faster on large collections and shows a progress dialog.** Only comics with similar pages are
  compared, and the comparison runs in the background with a Cancel button.

## 2026-11-27#04 -- Save and archive fixes

- **Saving keeps the page list of a ComicInfo.xml that declares a namespace.** The Pages block is no longer
  rewritten as `ns0:Pages`, which other readers could not find.
- **AVIF, JXL, HEIC and TIFF pages count as pages.** Such comics no longer load with 0 pages, and a save no longer
  writes PageCount 0.
- **A repeated field keeps its first copy,** as the other Redactor tools read it, instead of the last.
- **Resize no longer leaves the old page sizes in ComicInfo.xml.** The width, height and size of each page entry
  are dropped, since they no longer match.
- **Odd digits (superscripts, circled numbers) no longer crash page names, Validate and Fix, or the Collection
  Report.**
- **A ComicInfo.xml with thousands of nested elements is refused on load** with a message, instead of loading and
  then crashing every save.
- **Save As onto the comic's own file is treated as a normal save,** so the row is no longer left marked Modified.
- **A huge ComicInfo.xml or first page is no longer unpacked into memory before its size is checked.**

## 2026-11-27#03 -- Save and scan fixes -- redactor_common 2026-11-27-07

- **A stray control character no longer crashes Save.** Text pasted into a field with a hidden character (a form
  feed from a PDF, for example) now gives a "Save Failed" box that says the field cannot be stored, and the file is
  left untouched.
- **One huge page no longer stops a whole scan.** A single oversized page (a giant map, say) is skipped by Scan
  Collection Folder, Find Duplicates and the credit-page scan instead of ending the run for every other comic.
- Moved to the newest shared code (redactor_common 2026-11-27-07).

## 2026-11-27#02 -- Shared-code update -- redactor_common 2026-11-27-06

- **A file name is never just a Windows device name.** The shared code's filename tidy-up now puts "_" in front of
  CON, AUX, NUL, COM1 and the like, as the rename pattern already did, so such a name can no longer reach the disk.
- Also in the shared update, not used by this app: the folder-cover finder no longer takes Windows Media Player's
  small thumbnail (`albumartsmall.jpg`) as an album's cover.

## 2026-11-27#01 -- Safer saving, deleting and renaming -- redactor_common 2026-11-27-04

- **Save As over an existing file still works**, after you confirm the replace in the file dialog. The shared
  code now refuses to overwrite any other file on its own, so Save As says explicitly that you agreed.
- **Search & Replace on the file name checks the new name first.** A name Windows would reject (a slash, a
  reserved name such as CON, a trailing dot) is listed in the "Some Files Failed" message and the file keeps its
  old name, instead of the rename failing half way.
- **Recycle Bin on Windows needs the modern back-end.** The app now installs and bundles pywin32 for it. Without
  it the shared code refuses to delete, because the old back-end deleted for good a file too big for the Recycle
  Bin without saying so.
- **Export/Import Settings:** a Redact recipe in a settings file now lands on an app that is still on the default
  recipe (it was silently skipped). Names containing "key", "auth" or "cookie" are no longer exported, and a
  value of the wrong type in a file is ignored.
- A failing History file no longer shows a warning; the change is just not recorded and saving carries on.

## 2026-11-26#02 -- Delete Files (Recycle Bin), and the Delete key asks what you mean

- **New: File > Delete Files (Recycle Bin)...** (Shift+Delete, also in the right-click menu). It asks first, then sends the selected files to the Recycle Bin and takes them off the list. A file with unsaved changes is not deleted: it stays in the list and the warning says so. The status bar tells you how many went.
- **The Delete key asks: Remove from List, Delete Files (Recycle Bin) or Cancel.** Before, Delete only took the comic off the list and left the file on disk, which is not what most people expect. Remove from List is the default button, so Delete then Enter never deletes a file. Choosing Delete Files sends the files to the Recycle Bin at once (no second question). File > Remove from List and File > Delete Files still act at once from the menu, and Remove from List has no shortcut now.
- The question comes from redactor_common 2026-11-26-02. The previous release already moved this app from 2026-11-21-02 to that tag, so the pin does not change here.

## 2026-11-26#01 -- Check for Updates installs the new version itself; a Windows installer -- redactor_common 2026-11-26-02

- **Help > Check for Updates installs the update** instead of only opening the download page. The app is on the
  Redactor family's update framework (redactor_common docs/update-framework.md): every release carries an
  `update-manifest.json` naming each download with its size and checksum, and every copy says how it was put on the
  PC. The portable `cbzredactor.exe` replaces itself (the old one is kept as `cbzredactor.exe.old` until the next
  start) and starts again; an installed copy runs the new installer silently and starts again. When it cannot update,
  it says why, with a Copy details button, and still offers the download page.
- **A Windows installer**, `cbzredactor-setup.exe`: per user, no administrator rights, into
  `%LOCALAPPDATA%\Programs\The CBZ Redactor`, with a Start menu entry. The one-file `cbzredactor.exe` stays the
  portable download.
- **A copy on an older version must be updated by hand once**: download this release from the release page. Its
  Check for Updates cannot read the new releases' manifest (decided for the whole family: no bridge for old copies).
- The command line has `cbzredactor --check-update [--release-tag vX]` (prints what this copy would do, as JSON;
  changes nothing) and `--update` (does it without a window), for the release gate.
- Releases are now made with redactor_common's release tool (`pyproject.toml`), which builds the exe, the installer
  and the manifest, publishes a pre-release, checks the update from the previous release, and only then makes it
  Latest. The GitHub workflow no longer builds the Windows exe (its upload would replace the file the manifest
  pins); it adds only the Linux download, when the release is published. The Linux build cannot replace itself: it
  says so and opens the release page.
- Shared code moved from redactor_common 2026-11-21-02 to 2026-11-26-02. For this app: `%dummy%` in a Parse Filename
  pattern skips a piece of text (and may be used more than once). The rest is MusicBrainz and Discogs lookups, which
  this app does not use, and the Delete key's new question, which applies only to apps with Delete Files.

## 2026-11-25#01 -- Auto-Number opens on Number

- **Edit > Auto-Number...** now opens with **Number** chosen as the field, instead of Title. The other fields are still in the list.

## 2026-11-23#01 -- Comic Vine: Auto for the rest of the series

- **▶| Auto**, a new green player button between ▶ and ▶▶ in Look Up via Comic Vine. Once you have found the right series, it uses the shown issue and then does the same for each following file: the issue with that file's number in the same series. No more pressing ▶ for every issue of a long run.
- It stops by itself, and leaves that file on screen to do by hand, when a file has another series name, a number the series does not have, no number, or a year more than one year from the issue's cover date. While it runs, ▶| becomes a pause button; pause, ◀◀ or Search takes over at any time.
- One file a second at most, and only after the previous file's details are back, to stay under Comic Vine's speed limit.
- Everything still goes through the usual overwrite review before anything is written.

## 2026-11-21#06 -- GCD: Count, Alternate Series, Age Rating

- **Count**, for a series that has ended: Preacher gives 66. A series still running gets no Count, because the number would be out of date next month. Variant covers are not counted as issues (Thor 2018 is 16 issues, not its 55 covers).
- **Alternate Series** with a legacy number: Thor (2018) #1 gives Number 1, Alternate Series Thor, Alternate Number 707.
- **Age Rating**, from GCD's rating text: Teen+ / T+ / Teen and the like give Teen; Mature Readers, Parental Advisory and PSR give Mature 17+; Adults Only gives Adults Only 18+; All Ages and Rated A give Everyone. A Comics Code seal or any other text writes nothing.
- The online GCD lookup now also fills Black & White, like the local one.
- Fix: the online lookup could give the publisher itself as Imprint ("Marvel" for Marvel Worldwide Inc.).

## 2026-11-21#05 -- Lookups fill more fields

- **ComicRack Library** now gives back everything of yours it stores: Teams, Locations, Story Arc, Alternate Series / Number / Count, Count, Format, Age Rating, Manga, Black & White. Before, it stored them but read back only the Web link. Convert your library again (Settings > ComicRack Library) to also get Imprint, Series Group, Main Character or Team, Tags and Translator.
- **GCD (online and local database):**
  - **Cover Artist**, from the cover's own credits.
  - **Translator.** Translators used to land in **Writer**: GCD marks them in the script credit ("translation", "oversetter", "Übersetzung", "vertaling"...). They now go to Translator only.
  - **GTIN**, from the ISBN, otherwise the barcode (the small issue-number add-on is dropped).
  - **Imprint**, from GCD's brand (Vertigo, Marvel Knights, Icon). A brand that is just the publisher itself (DC, Marvel, Image) is left out.
  - **Legacy numbers are split.** "1 (707)" used to go into Number as it is; now Number is 1 and Alternate Number is 707.
  - The local database also fills **Black & White** from the series' colour note.
- **Bedetheque:** GTIN (EAN/ISBN) and Community Rating. Not yet checked against a live page: Bedetheque's bot check currently stops the lookup's own fetch.
- **Manga:** Characters from AniList, main characters first, at most 10.

## 2026-11-21#04 -- Lookups fill Volume

- Comic Vine, both GCD lookups (online and local database), the ComicRack Library lookup, and Redact's Comic Vine step now fill **Volume** with the year the series started (for example 1986). That is the ComicRack and Comic Vine convention, and what ComicTagger and Kavita read. Before, no lookup wrote Volume. Comic Vine already fetched the year and threw it away.
- The ComicRack Library lookup gives your own Volume when it is a year; otherwise, the year of the series' first issue.

## 2026-11-21#03 -- Include Subfolders: Open Folder follows the checkbox

- Open Folder and Refresh List now do what the Include Subfolders checkbox shows. Before, they re-read the saved setting instead. When the settings file next to the exe could not be written (for example the exe in a read-only folder), the saved value stayed "on", and unticking the box changed nothing: subfolders were always included.

## 2026-11-21#02 -- redactor_common 2026-11-21-02

- Moved to the family's newest shared code (from 2026-11-18-01), so this app is on the same pin as its siblings. What it brings: the shared notes and folder-cover code also reads and writes folders whose names end in a dot. No other change to the app.

## 2026-11-21#01 -- Move to Folder

- **Right-click one or more files > Move to Folder…** (also File > Move to Folder…, Ctrl+Shift+M) moves them, names unchanged, into a folder you pick. No pattern and no renamer needed. The folder dialog starts where you moved files last time.
- A file whose name is already in the target folder is skipped and reported, never overwritten. A move to another drive copies, checks the copy, and sends the original to the Recycle Bin.
- File > Undo Last Rename puts the whole batch back.

## 2026-11-19#04 -- redactor_common 2026-11-18-01

- Moved to the family's newest shared code (from 2026-11-06-01), so this release is built on the same pin as its siblings. Brings the shared key store's latest fixes and the column-header menu's on/off switches. No other change to the app.

## 2026-11-19#03 -- Comic Vine lookup: green ▶, red ✕

- In the Comic Vine lookup, **▶** (use this issue) is green and **✕** (close, use nothing) is red. The other buttons stay in the text colour.

## 2026-11-19#02 -- Comic Vine lookup: player-style buttons

- The lookup's buttons are now player controls, drawn as large icons: **◀◀** back, **▶** use this issue and go to the next file (also Enter), **▶▶** next file without using a match. They sit in one group in the middle, spaced apart, so a long list can be worked through without moving the mouse far. **■** (stop, keep what was used so far) and **✕** (close, use nothing) sit apart on the right.
- **◀◀** on the series list goes back to the previous file (on the issue list it goes back to the series list, as before). A file you go back to says what it already uses: ▶ replaces it, ▶▶ keeps it.
- "Browse Issues" is now **Show Issues of This Series**, next to the step text above the list.

## 2026-11-19#01 -- Comic Vine lookup no longer freezes or carries an answer to the next file

- **No more freezing.** Every Comic Vine request (the series search, a series' issue list, each cover) used to run under a busy box with a Cancel button that blocked the window. A slow Comic Vine looked like a freeze, and you had to click Cancel to go on. Now nothing waits: the requests run in the background, the window stays usable, and "Loading..." shows where the answer will go.
- **Nothing carries over to the next file.** The Cancel you clicked to get out of a freeze cancelled a request that belonged to the next file, and the series-step answer of the previous file could still be applied to the new one. Now an answer that arrives for a file or row no longer on screen is only kept for later, never shown or applied, and each file starts clean.
- **Yes moves on at once.** The issue's details are fetched in the background. Stop or the last file waits for them ("Waiting for Comic Vine...") and closes by itself; Cancel still discards everything. A file whose details could not be fetched is named in a message and left alone.
- Running down the series list with the arrow keys looks a row up only once you stop on it, so Comic Vine is not sent one request per row.

## 2026-11-06#03 -- build_exe.bat builds with this repo's own .venv

- **`build_exe.bat` builds with this repo's own `.venv`** (made at the redactor_common pin by
  `..\redactor-build-tools\devenv\venv_sync.py`) instead of installing the requirements into the shared Python, which
  breaks the other Redactor apps' pins. README's run, test and build steps say the same. No change to the app.

## 2026-11-06#02 -- Comic Vine and GCD addresses are links

- **Settings > API Keys** and **Comic Vine API Key...**: "comicvine.gamespot.com/api/" (where you register for a key) now opens in your browser when clicked, instead of being plain text.
- **Tools > GCD Local Database...**: "see comics.org for its licence" links to comics.org too.

## 2026-11-06#01 -- each rename macro shortcut runs its own macro

Shared part: redactor_common 2026-11-06#01 (menu items no longer pass Qt's "checked" flag into their slots).
- **File > Rename / Export / Move Macros** and **Ctrl+Shift+1..9** ran macro 1 whichever item you picked: Qt's "checked" flag (False, read as 0) took the place of the macro number. Each item now runs its own macro.

## 2026-11-05#01 -- `redact --dry-run`, and Undo keeps 50 steps

Shared part: redactor_common 2026-11-05#01 (the engine's dry run, the 50-step undo history).
- **`cbzredactor redact -n` / `--dry-run`** shows what a real run would change and writes nothing: no file is saved, renamed, moved or sent to the Recycle Bin, and the History is not touched. The JSON output has `"dry_run": true`.
- In a dry run the steps that work on the comic in memory run as usual: fill from the path and the filename, the database and manga lookups, Fix ComicInfo issues, Tag low-res scans. Rename by pattern and Move into folders show the new name or folder without doing it.
- Convert to CBZ, Clean up archive contents, Remove known credit pages and Resize images write a working copy beside the file, so a dry run leaves them out and the report names them.
- **Undo** now keeps the last 50 changes instead of 5 (typed edits in the metadata panel each take one step, so 5 ran out fast).
- CREDITS.md: lxml is credited for what it does now (the Bedetheque page parsing); ComicInfo.xml has used Python's own XML parser since 2026-11-04#02.

## 2026-11-04#03 -- Ctrl+S saves again

- **Ctrl+S** is Save All again, for good, and the menu shows it. Ctrl+Shift+A still works too. It was dropped on 2026-10-14 as an expiring alias, but that was never the intent: Ctrl+S is the key everybody presses to save.

## 2026-11-04#02 -- ComicInfo.xml and archives are written by the writer Dossier uses too

Shared part: redactor_common 2026-11-04#02 (core/comicinfo_write.py, core/zip_rewrite.py, core/zip_names.py; this app's rewrite, ComicInfo lookup and legacy-name handling moved there, so cbzredactor and Dossier now write the same file the same way).
- ComicInfo.xml is now stored deflated (it was always stored uncompressed, though the code asked for deflate) and is checked in the new archive before it replaces the old one.
- Every rewrite (Save, Remove Pages, Clean Up, Resize) now checks the CRC of every entry in the new archive before the swap, not only the entry count.
- ComicInfo.xml keeps the attributes of its root element (such as `xsi:noNamespaceSchemaLocation`); before, they were dropped on save.
- Pages nobody changes are copied in chunks instead of being read whole into memory.
- ComicInfo.xml is read with Python's own XML parser instead of lxml. A ComicInfo.xml that declares an external entity is now refused as unreadable instead of being read with the entity left out.
- Convert to CBZ and the collection scan's report write their zip through the same shared writer.
- New test `test_shared_writers.py`: fails if anything in the app writes a zip, ComicInfo.xml or tags outside the shared writer.

## 2026-11-04#01 -- Bulk edits are no longer lost when you click another row

- With two or more files selected, values typed into the metadata panel used to be thrown away the moment the selection changed unless you had pressed **Apply** first. Now they are applied to the files that were selected, as Apply would (one Undo entry, the files marked unsaved), and the status bar says "Applied pending edits to N files". Apply still works; it is just no longer required. Save, Remove from List, Clear List, Refresh List, sorting and the lookups apply pending bulk edits first too, so Remove/Clear/Refresh ask about them as unsaved changes.
- With nothing selected (the panel edits every loaded file) nothing is applied automatically: that still needs **Apply**, which asks first for large lists.
- Fixed: sorting a column with one file selected copied that file's metadata onto the file that moved into its row.

## 2026-10-30#01 -- The exe is no longer UPX-compressed

- Windows Defender flagged a UPX-packed release exe of the family (epubredactor 2026-10-18#03) as `Trojan:Win32/Yomal!rfn`, a false positive that UPX-packed, unsigned programs often draw. The build no longer runs UPX (`upx=False` in the spec, `build_exe.bat` no longer puts it on PATH). The exe grows from 44.8 MB to 52.9 MB (+18%).

## 2026-10-25#01 -- Help > Check for Updates: the program can update itself

Shared part: redactor_common 2026-10-25#01 (core/selfupdate.py, gui/update_controller.py).
- New: **Help > Check for Updates…** asks GitHub for the newest release. If there is a newer one it shows its release notes with **Update Now**, **Skip This Version** and **Not Now**. Update Now downloads the new exe next to the running one under a progress bar (with Cancel), checks it against the SHA-256 checksum GitHub lists for the file (a file that does not match is thrown away), and swaps it in. The old exe is kept as `cbzredactor.exe.old` until the next start. **Restart Now** closes the window the normal way first, so unsaved changes are still asked about.
- New: **Preferences > Updates > Check for a new version once a day** (off by default). When on, the check runs quietly at startup at most once a day and says nothing unless there is a version you have not skipped. Nothing about you or your files is sent. The switch lives in `cbzredactor_updates.json` next to the settings.
- Running from source, or on Linux, the dialog offers the download page instead of replacing anything.

## 2026-10-24#01 -- Dialogs no longer stay in memory after they are closed

Shared part: redactor_common 2026-10-24#03 (gui/owned_dialog.py).
- **A memory leak is fixed.** Every dialog was made with the main window as its parent, and Qt keeps a child alive as long as its parent, so each dialog that had been opened stayed in memory with all its widgets until the program closed: the worst was the Changelog window, about 8 MB for every time it was opened; a stray timer in Resize Images is freed too. Now every dialog uses the shared `OwnedDialog` base, whose `exec()` frees the dialog once control is back in the event loop, so what the code reads from it right after it closes is still there. A test fails when a new dialog class is made straight from QDialog.

## 2026-10-20#04 -- Rename / Export / Move: new placeholder "Imprint, else Publisher"

- New placeholder `%imprint_or_publisher%` in the Rename / Export / Move pattern dialog (listed as "Imprint, else Publisher"): the Imprint when the file has one, otherwise the Publisher. "Saga (%imprint_or_publisher%)" gives "Saga (Vertigo)" for a DC file with imprint Vertigo and "Saga (DC Comics)" without one. `%publisher%` and `%imprint%` work exactly as before, so no existing pattern changes name.

## 2026-10-20#03 -- Comic Vine lookup: the fields and table work again after every request

Shared part: redactor_common 2026-10-20#01 (gui/progress.py).
- Fixed: after any new Comic Vine request (Search, Back to Series, picking a series, Yes) the lookup window kept working buttons, but the boxes and the table could not be clicked, sorted or tabbed into. The busy box disables the window while it waits; Windows then hands the activation to another window and re-enabling did not take it back. The window that was active is now activated again when the request ends. Every app that uses the busy box gets the same fix.

## 2026-10-20#02 -- Page counts in file names (16p, 22 pages) are no longer read as the issue number

- Fixed: "The Grim Ghost 000 (2010) 16p (+cvr a).cbz" was read as series "The Grim Ghost 000", issue "16p". The Comic Vine browser then ranked series with 15+ issues first (the real 7-issue series is cut by the issue-count rule) and preselected "Ghost". It now reads series "The Grim Ghost", issue 0. The same goes for "22p", "22 pages", "32pgs" after the title.

## 2026-10-20#01 -- Comic Vine lookup: Yes can no longer be silently cancelled

- Fixed: in the Comic Vine browse, pressing Yes sometimes seemed to freeze and the file stayed on screen until you pressed Yes again. Yes starts a request; if it is slow, a busy box with a Cancel button appears, and the next Enter (Yes is the default button) pressed Cancel on it, which dropped the answer without a word. The busy box for Yes now has no Cancel (the request times out after 8 s anyway and then says why).
- If it still happens with the mouse only, tell me: the next suspect is a slow Comic Vine response on the next file's search.

## 2026-10-18#03 -- The shared conversion policy on Tools > Preferences > Conversion

Shared part: redactor_common 2026-10-18#06 (core/conversion_policy.py, gui/conversion_policy_widget.py); the same page is coming to every Redactor app.
- New: the Conversion page starts with the shared policy. **When a file needs converting**: Ask me / Convert automatically / Never convert (the files are listed as read-only rows, as before). **What happens to the original** after a verified conversion: move it to a quarantine folder ("converted originals <date>", with a TSV undo log), send it to the Recycle Bin, or keep it. Plus "leave files modified in the last N minutes" (load-time conversion) and **Dry run first**: the Convert to CBZ confirmation lists what would happen and changes nothing until you untick the box.
- Nothing changes until you save the page: until then the policy is your old settings (load behaviour, and "Move originals to the Recycle Bin" = Recycle Bin, off = keep). Once saved, the policy wins and is mirrored into the old settings (Export Settings still carries them). The load-time prompt's "Remember" box saves into the policy; its originals choice (a list) starts on the policy and applies to that load only.
- The original is only moved after the new .cbz was checked (it opens, same page count); never deleted, never after a failure.
- Tests: the old settings as default policy (all combinations), each Open choice, keep / quarantine (undo log, set folders, no overwrite) / Recycle Bin, the dry run, the page (OK, Apply, Cancel, untouched OK). The three tests that answered the old Yes/No question now answer the new confirmation.

## 2026-10-18#02 -- No Remove from List in the right-click menu

- Right-click > Remove from List is gone (it sat next to commands that look destructive). File > Remove from List, the Delete key and Clear List stay. Nothing else in the menu changed.

## 2026-10-18#01 -- Comic Vine browse ranks by publisher

- The Comic Vine series browser has a new **Publisher** box beside Year, filled from the file's own Publisher tag. A series whose publisher matches ("DC" matches "DC Comics" either way round) ranks higher, so a same-named series from another publisher no longer comes first. Leave it empty to rank as before. The Year box was already there and still sharpens the ranking.
- No extra requests: the volume list already carries each series' publisher.

## 2026-10-17#06 -- A visible error box and a clear result after every Save All

Shared part: redactor_common 2026-10-17#11 (gui/crash_dialog.py, core/save_report.py, run_with_progress(on_error=)); all four Redactor apps get it.
- New: **an unexpected error is shown, not just logged**: one "Something went wrong" box with the message, the full traceback under Details, Copy Details, Open Crash Log Folder and the path of the crash log. Further errors while it is open are counted in it (it never stacks), the same traceback right after is only counted, and errors raised on worker threads are shown too. The crash log is written as before.
- New: **Save All always says what it did**. The status bar gives the counts (saved N, failed N, skipped N with load errors) or the reason nothing was saved ("Nothing to save: no file has unsaved changes" / "all N changed file(s) have load errors: names"); a box lists each failed or skipped file with its reason; an unexpected exception is shown in the error box and the status bar. A file still marked unsaved after saving without an error is named in the report instead of staying silent.
- Fix: an unexpected exception while saving one file no longer ends the whole Save All: that file counts as failed (with the error text), the rest are still saved.
- Opt-in only: when History is switched on (Tools > Preferences), one line per Save All (counts, no file names) is added to save_log.txt next to the crash log. Off by default, nothing is logged.
- Tests in the real window: all clean, load errors only, a failing file, an exception in the middle (the others still saved), an exception outside the loop, the still-unsaved check, the opt-in log.

## 2026-10-17#05 -- Drag the side-panel fields into the order you want

Shared part: redactor_common 2026-10-17#08 (core/field_order.py, gui/field_order.py); all four Redactor apps get the same facility.
- New: **reorder the fields of the side panel**: every field has a small grip at its left (drag it; tooltip "Drag to move this field"), and Alt+Up / Alt+Down in a field moves it too (never Ctrl+Alt). A line shows where it will land. Only the grip starts a drag, so typing and selecting in the fields is unaffected. A field moves within its group (Identity / Sequence, Story, Credits, Publication, Classification).
- The order is saved by field name, restored at start (a field added in a later version appears where the default order puts it) and is part of Export/Import Settings (the column layout section). Right-click a grip or an empty part of a group > **Reset Field Order** restores the default.
- Values, the multi-file state and edits stay with their field, not with the position (tested: reorder, edit two files, Save All, read back). Tab follows the new order.

## 2026-10-17#04 -- Save from the right-click menu

Shared part: redactor_common 2026-10-17#07 (gui/context_menu.py: the optional Save Selected item); all four Redactor apps get it.
- New: **right-click > Save Selected (N)**: saves only the selected files that have unsaved changes (N counts them; a pending edit in the panel counts too), with the same progress and failure box as File > Save All. Greyed, with the tooltip "The selected files have no unsaved changes", when none of the selection is changed. File > Save All (Ctrl+Shift+A) is unchanged and still saves everything.
- Tests in the real window: the count, only the selected changed files are written (a third changed file stays unsaved), the greyed state, and a failing file does not block the others.

## 2026-10-17#03 -- Tools > Columns can move columns

Shared part: redactor_common 2026-10-17#06 (the Columns dialog, gui/column_order.py); all four Redactor apps get the same dialog.
- New: **Tools > Columns now reorders the table's columns**, not only shows/hides them. The list is in the table's current left-to-right order (hidden columns included, a header drag is reflected), top = leftmost. Move a row with the arrow buttons (earlier / later) or by dragging it; the checkbox still shows or hides the column. The new order is applied to the table at once (widths and hidden columns kept) and saved by column name like a header drag.
- The order is part of Export/Import Settings (it already was); tests for the dialog in the real window.

## 2026-10-17#02 -- New Path column (shared with the other Redactor apps)

Shared part: redactor_common 2026-10-17#05 (core/path_column.py, gui/path_column.py); all four Redactor apps now use the same Path column.
- New: **a Path column**, directly after Filename and visible by default. It shows the folder the file is in; the tooltip has the full file path. Sorting it is case-insensitive natural text order (click again to reverse). It is in the Columns chooser (Tools > Columns, right-click a header) like every other column.
- New: **Ctrl+C on the table copies the current column of the selected rows, the Path column as full file paths** (one per line).
- One-time migration (setting `table/path_column_seeded`): if you had a saved column order, Path is placed just after Filename (a saved order would otherwise put a new column at the very end) and un-hidden once, so you see it. After that your own order and hiding win.
- The Path cell updates after Rename File, Rename / Export by Pattern, Undo Last Rename and Move into Folders (tests for rename and move).

## 2026-10-17#01 -- Your comics.org login is never sent to another host

From the 2026-10-16 independent code review (batch 4); the fix is in redactor_common 2026-10-17#01.
- Fixed: **the Grand Comics Database login could follow a redirect to another host**: the lookup sends your comics.org user name and password (HTTP Basic) in a header, and a redirect copied that header to whatever host the answer pointed at (reproduced with two local servers). Every lookup now drops a key, token or login when a redirect leaves the host, follows only http and https redirects (never ftp or file), and follows at most five. A cover download, which carries no login, still follows a CDN redirect. Also in the shared fixes: a hostile answer nested a hundred thousand levels deep is reported as an unreadable answer instead of crashing.
- Tests: test_gcd_login_redirect.py (two real local servers: the login reaches the first host only); it failed before the fix.

## 2026-10-16#01 -- Progress boxes appear in time and block the window; Cancel keeps the box up

From the 2026-10-16 independent code review (shared progress dialogs and threading); the fixes are in redactor_common 2026-10-16#07.
- Fixed: **the progress box now appears after about a third of a second** (it used to take about 4 seconds), and **the window cannot be clicked, typed in or used from a menu while a slow lookup, scan or save is running**, not even before the box shows (before, a second click could start a second, nested run). The window greys out only when the box actually appears, so quick actions do not flash. After the run the window, its keyboard focus and the cursor come back as they were, also after an error.
- Fixed: **Cancel on a counted progress box no longer hides it while the work is still running**: it stays up, reading "Cancelling...", until the work has really stopped.
- Fixed: small leaks: every progress box and column-filter menu was left behind (hidden) on the window until it was closed.
- Tests: test_busy_blocking.py (a second Open Folder during a scan is blocked; the window is enabled again).

## 2026-10-15#02 -- Every table column can be resized by dragging

- Every table column can be resized by dragging, in all dialogs (Validate / Fix, Clean Up Archive Contents, Comic Vine browser) and the main list. Columns used to be locked (one stretched, others auto-sized). Saved column widths still win over the starting widths.
- Requires redactor_common 2026-10-15-05.

## 2026-10-15#01 -- Include Subfolders checkbox on the toolbar

- An Include Subfolders checkbox on the toolbar next to Open Folder (the File menu item stays, both stay in step).
- Help > Changelog: text with angle brackets no longer garbles the entries below it (redactor_common 2026-10-15-02).

## 2026-10-14#10 -- A progress box could stay on screen for good

- Fixed: a "Scanning..." (or similar) progress box could stay on screen permanently after its work had finished, when the work took about a third of a second or more. The box is now closed together with its work (redactor_common 2026-10-14-08). Nothing else changes.

## 2026-10-14#09 -- A smaller download

- The Windows exe is about 8 MB smaller than the 2026-10-14#08 download (roughly 46 MB instead of 53.5 MB). The 2026-10-14#08 build had numpy bundled in by accident (it was installed on the build machine for another tool; this app never uses it). The build now leaves numpy out and is made in a clean environment. No change to what the app does.

## 2026-10-14#08 -- File > Preview...: a read-only page reader window

- **File > Preview...** (Ctrl+Shift+P, also in the right-click menu of a single selected comic) opens a separate, non-modal window that pages through the selected comic, to check in place that the pages are in order, the last page is intact and the cover matches. It shows the page fitted to the window (re-fitted when you resize it; a Fit width box scales to the width and scrolls down the page), First / Previous / Next / Last buttons, a "Page 3 / 24" label and the page's file name, and takes Left / Right (also Page Up / Page Down), Home and End.
- Only the page on screen, plus the next one, is read from the archive and decoded in the background: nothing is extracted or loaded wholesale, and the window never freezes on a big scan. A damaged page shows a message in the window and you can carry on; an archive with no images says so.
- Strictly read-only: it never writes to the archive and remembers no settings. Select exactly one comic, otherwise the status bar says so.

## 2026-10-14#07 -- The convert-on-load question and the command line use redactor_common's own pieces

- The "Convert to CBZ?" question when loading CBR/CB7/CBT files (Tools > Preferences > Conversion set to ask) is now redactor_common's convert offer: same wording with the inline file list, same Convert Now / Add Unconverted / Skip buttons (Add Unconverted is the default, Escape is Skip), same Recycle Bin and "Remember Convert Now / Add Unconverted" boxes. "Remember" still saves only whether CBR/CB7/CBT files are converted on load, never Skip and never the resize setting. New: Show Details lists the full paths.
- Command line: the app's own leftover temp files found through a folder or wildcard are skipped; a file named in full is still processed.
- Requires redactor_common 2026-10-14-06.

## 2026-10-14#06 -- Shared code from redactor_common replaces the app's own copies

Behind the scenes: pieces every Redactor app had copied now come from redactor_common, and the app's copies are deleted. What you see stays the same, except for these small points:

- **Open Folder, Refresh List and the Collection Report leave out the Redactor apps' own leftovers** (a `.redact-orig.cbz` backup from an interrupted Redact, a `.partial.cbz`), so they no longer show up as comics. A file you name yourself is still opened.
- **Command line field names are a little more forgiving**: `"cover artist"` and `cover-artist` now find CoverArtist too, as `CoverArtist`, `cover_artist` and `coverartist` always did.
- The "no secure credential store" question now also names macOS Keychain and the Linux Secret Service.
- A file the Recycle Bin took although it reported an error is no longer tried a second time.
- A hand-edited Include Subfolders, ASCII-safe filenames or zero-pad setting that is not a real yes/no now falls back to its default instead of counting as on.

Removed from the app (now redactor_common): the GCD 429/401 fetch wrapper (GCD's refusals are now the shared `status_errors`), the manga lookup's own request spacing (shared `Throttle`), `gui/secret_prompts.py`, the command line's field-name lookup and its `main()` body (`FieldResolver`, `make_main`), the CLI's move-following output wrapper (the shared `on_moved` hook), `_shell_path` and the trash retry loop (`trash_with_retries`), the folder walk (`find_by_extension`), the QSettings plumbing in `gui/app_settings.py` (`QSettingsStore`, `ManagedListStore`, `PatternHistoryStore`, `ColumnSettingsStore`; same keys and fallbacks), the Export / Import Settings value checks (`settings_coerce`) and the ComicRack build's error/summary tail (`run_database_build`).

- Requires redactor_common 2026-10-14-05.

## 2026-10-14#05 -- History follows renamed and moved files; Delete History to the Recycle Bin; History in Export / Import Settings

- **History entries follow the file.** A file renamed or moved by File > Rename File, Rename / Export / Move, Search/Replace on filenames, Undo Last Rename, Redact's rename and move steps, or the command line's `rename`, `move` and `redact` takes its history with it, so Tools > History's Restore finds it at its new path (the entry still shows where the change was made). Converting a CBR/CB7/CBT to CBZ (in the window, in Redact, or with `convert`) carries any entries of the old name to the new .cbz. While history is off nothing is written.
- **Redact records where the save happened.** It used to record its entry under the name the file would get after the planned rename or move; now the rename or move carries the entry along only once it has really happened, so a failed rename never leaves an entry at a name that never existed.
- **Delete History...** (Tools > Preferences > History) now sends the history file to the Recycle Bin instead of deleting it for good; the button is the shared preferences-page action.
- **Export / Import Settings** now include the History on/off setting (section "History on/off"). Importing it as on turns recording on only when you tick that section, which its label says; a settings file without it leaves your setting alone. The history file itself is never exported.
- Requires redactor_common 2026-10-14-04.

## 2026-10-14#04 -- Tools > History (opt-in): tag changes recorded, and undoable after closing the app

- **Opt-in, off by default.** Nothing is recorded until you turn it on: Tools > Preferences > History > "Keep a history of tag changes", or Yes when Tools > History asks. The same page shows where the file is and has **Delete History...**; switch it off again at any time. While it is off nothing is written and no file is created; the command line obeys the same setting.
- **New: Tools > History...** Once on, every change the app makes to a file's ComicInfo.xml tags (Save, Save All, Save As over an existing file, Redact, and the command line's `set` and `redact`) is recorded with the old and new value of each changed field. Pick an entry to see what changed and **Restore Old Values...** to write the old values back: pages are copied untouched and the file is read back to check. A restore is recorded too (so it can be restored in turn), and restored files that are in the list are reloaded.
- The history is `cbzredactor_journal.jsonl` next to the settings file; it keeps the newest 50,000 changes, none older than 90 days. Page images are not kept (a Redact that removed or resized pages is marked as such; its original is in the Recycle Bin). The scan stamp and PageCount are not recorded, and a save that changes no field records nothing.
- A problem writing the history never stops a save: it is shown once in the status bar.
- Requires redactor_common 2026-10-14-03.

## 2026-10-14#03 -- Collection Report is report-only; one place for conversion settings; "Open" wording

- **Collection Report no longer changes files.** The Fixes tab, the tickboxes on Moves and File names, and the Apply button are gone: the report never moves, renames, converts or rewrites anything. Each finding now has a **Fix with** column naming the app action that fixes it (e.g. Repair > Convert to CBZ, Repair > Validate and Fix, File > Rename / Export / Move), and the top of the report sums them up ("Use Repair > Convert to CBZ on 12 file(s)"). Open those files with File > Open Files or Open Folder and use that action. Save List... writes the Fix with column too.
- **Tools > Conversion Settings... is removed.** Tools > Preferences > Conversion is the one place for those settings; the Convert to CBZ question now points there.
- **Ctrl+S no longer saves.** The compatibility alias is dropped; Save All stays on Ctrl+Shift+A, the family key.
- **"Open" wording.** The file and folder pickers are titled Open Files / Open Folder (were "Load CBZ Files" / "Load Folder"), and messages say "Open some files first", matching the File menu.

## 2026-10-14#02 -- Check File on the databases uses the shared progress dialog

- The GCD and ComicRack database dialogs no longer wrap their own progress dialog around Check File: redactor_common's shared dialog now runs Check File off the GUI thread under a progress dialog itself, so the app's workaround is gone (it would have nested two). Same behaviour for you.
- Requires redactor_common 2026-10-14-01.

## 2026-10-14#01 -- Redact no longer freezes the window on a slow file

- Redact now runs each file on a worker thread (redactor_common 2026-10-13-06): the window keeps painting and Cancel stays clickable while a big rewrite, a conversion or a lookup is running. Before, the window could freeze for the whole length of one slow file and the Cancel click was only seen between files.
- Requires redactor_common 2026-10-13-06.

## 2026-10-13#03 -- Tidy-up: progress everywhere, safer replace, clearer messages

- **Progress dialogs for the slow work that still had none:** Validate and Fix's scan stamping, Find Duplicates' cover reading and Recycle Bin moves, the Collection Report's moves and renames, reading and saving the collection scan file, a single Save or Save As, the Credit Pages thumbnail read, Check File on the GCD / ComicRack databases, writing the GCD comparison's spreadsheets, Test Login, and every Comic Vine request (now with Cancel instead of only a wait cursor). The collection folder listing and the report analysis use the shared busy dialog instead of a hand-rolled one; conversions wait in a real event loop instead of a polling loop.
- **Replacing an original is safer:** Remove Credit Pages, Clean Up Archive Contents and Resize Images in place now set the original aside (`name.redact-orig.cbz`) until the new file has taken its name, and only then send it to the Recycle Bin; before, the original went to the bin first. A refused Recycle Bin still changes nothing. The replace now also rides out a sharing violation from a virus scanner or sync client (Windows error 32/33), not only "access denied".
- **Redact's Rename step is off by default**, like Move into folders (it used to switch itself on as soon as any rename pattern was saved). A recipe you saved keeps your choice; tick it in Edit > Edit Redact Recipe.
- **Remove from List asks first** when a removed file has unsaved edits.
- Commands on a selection of only CBR/CB7/CBT rows now say to Convert to CBZ first instead of "Load some files first".
- Commands that could not act said nothing; they now say why in the status bar: F2 with no row or several rows selected, Remove from List / Clear List / Refresh List with nothing to act on, a macro on unconverted rows, Number Issues and Credit Pages without a usable selection.
- **Conversion settings:** the convert-on-load question's "remember" box now remembers ONLY whether to convert (never the Recycle Bin or resize choices); the resize question's box says exactly what it stores (Resize While Converting = Always resize, lossy) and the status bar confirms it. Tools > Conversion Settings now shows the same three settings, with the same labels, as Tools > Preferences > Conversion.
- A hand-edited settings file with a non-number in a Resize or padding setting no longer crashes the Resize / Rename dialogs; the default is used.
- Removed: two unreachable dialogs (the old single-purpose GCD account dialog -- Tools > API Keys is the place -- and an unused Comic Vine key entry), the stale "v0.1 Initial Scaffold" label in About, and two stray test copies of Saga in the repository.
- Docs: the README lists the real menus and shortcuts (File > Include Subfolders, macros on Ctrl+Shift+1..5), and README / ABOUT no longer claim the app never touches page images or converts CBR on import.

## 2026-10-13#02 -- Macros move to Ctrl+Shift+1..5; review fixes (A12, A14, A15b, A15d)

- **Rename / Export / Move macros are now Ctrl+Shift+1 to Ctrl+Shift+5.** Ctrl+Alt+1..5 was AltGr+1..5 on a Norwegian (and other European) keyboard, so typing characters could run a macro by accident. redactor_common's menu lint now rejects every Ctrl+Alt shortcut.
- **Search/Replace on filenames** now renames under a progress dialog and never clobbers: a name already on disk, or claimed earlier in the same batch, becomes "Name (2)" instead of failing or overwriting.
- **Validate / Fix Issues no longer make thousands of files "unsaved":** a check that finds the same result for the same pages leaves the existing stamp alone, so Save All does not rewrite those archives for nothing.
- Saving an API secret when the fallback file cannot be written now shows a message instead of an uncaught error.
- Redact's Convert step and the collection scan's Convert text now say what really happens: the original ALWAYS goes to the Recycle Bin there (the "Move the originals to the Recycle Bin" checkbox belongs to the Convert to CBZ dialog only).
- Requires redactor_common 2026-10-13-05.

## 2026-10-13#01 -- Shared Include Subfolders item; Load Folder can look in subfolders; folder scans show progress

- **File > Include Subfolders** is now in this app too (redactor_common's shared item, on by default, remembered). Load Folder and Refresh List follow it: before, Load Folder only ever looked at the files directly in the folder, while the command line (`--no-recurse` to turn it off) always looked in subfolders. Untick it to get the old behaviour.
- Load Folder and Refresh List scan in the background under a progress dialog; "No Files Found" now says whether subfolders were searched.
- Requires redactor_common 2026-10-13-02.

## 2026-10-11#01 -- Manga lookup: AniList + MangaUpdates

- **New: Metadata > Look Up > Manga (AniList + MangaUpdates)...** A manga source that needs no key. Both services describe the SERIES, so every volume gets the same answer (a series is asked about once per batch) and the volume number is never touched. AniList and MangaUpdates are paired by title and start year and merged: series title, summary, start date, genres and best-rated tags, author and artist (as Writer and Penciller), the publisher (the English one when known), the volume count of a finished series, the community rating, Manga = YesAndRightToLeft for Japanese manga, an adults-only age rating where AniList flags it, and the AniList page in Web. Other matching series are under Other Matches, the found cover is shown for confirmation only, and if one service is down the other still answers. Requests are spaced to respect AniList's low limit.
- **New Redact step** "Fill empty fields from AniList and MangaUpdates (manga)" (`manga_lookup`, also from the command line with `redact --enable manga_lookup`): fills empty fields only, off by default, with an option to run only on books tagged Manga = Yes. A title found exactly in both services is 95%, in one 85% (Needs review under the default threshold), looser lower.
- Data from AniList and MangaUpdates (credited in the README and CREDITS).

## 2026-10-10#01 -- Command line: second review fixes

- `rename` / `move` take their zero-pad and ASCII defaults from the app's saved Rename choices (`--zero-pad 0` turns padding off); an unknown `%token%` in a pattern is refused instead of rendering as nothing; a pattern that reads nothing for a file (for example `%series%` expanded by cmd in a batch file) skips the file instead of calling it "untitled".
- `set` refuses values with control characters, non-ASCII digits (a superscript two) and line breaks outside Summary / Notes / Review, stores `007` as `7`, and skips a CBR/CB7/CBT (like `rename` and `move`) instead of counting it as a failure.
- `convert`: a failed conversion no longer loses the message that the old name could not be restored; a `.cbz` that is no archive at all is reported as damaged instead of "already a real CBZ"; two sources that would become the same `.cbz` are treated the same in `--dry-run` and in a real run.
- `--trash-original` and `redact` retry a Recycle Bin move that a virus scanner briefly blocks; a `--recipe` file that is not a recipe is refused instead of running the default one; a big batch shows "reading N/M" while it loads.
- Requires redactor_common 2026-10-10-01.

## 2026-10-09#12 -- Command line: review fixes

- There is no undo for the command line: renames, moves and Redact run from it are no longer recorded in the app's rename log (File > Undo Last Rename does not see them). Preview with `--dry-run`; nothing is overwritten and nothing is deleted for good.
- A name containing `[` or `]` is taken literally (it was read as a wildcard, so `Book [2019].cbz` could select other files), a wildcard's matches are filtered by extension like a folder's files, and a folder inside a folder that is a link or junction is not followed (a file was listed twice, and a loop was walked until the path got too long).
- A change of letter case alone (`song` to `Song`) is now a rename on Windows too; a rename or a sidecar rename never replaces an existing file.
- `--json` / `--output` always leave ONE valid, ASCII-only document: if the command fails or is interrupted after it started it still holds what was done so far and an `error` entry (before, the output file was empty). The document also lists the `errors` printed on stderr.
- `--threshold` accepts `0.9`, `90` and `90%`, and refuses an ambiguous `1.5` instead of guessing. A file name with a character such as a superscript two no longer crashes the command.
- Requires redactor_common 2026-10-09-08.

## 2026-10-09#11 -- Command line on the shared building blocks

- No change in what the commands do. `rename`, `move` and `redact` now run on the implementations shared with the other Redactor apps (redactor_common.cli.commands), so they behave the same in every app and are written once.
- Requires redactor_common 2026-10-09-05.

## 2026-10-09#10 -- The command line is the one exe

- The command line of 2026-10-09#09 is now part of `cbzredactor.exe` itself, with no second program: `cbzredactor info ...`, `set`, `convert`, `rename`, `move` and `redact` run the command and never open the window; with no command, or with a file to open, the window starts as before. The separate `cbzredactor-cli.exe` build is gone (it was never released).
- Typed in a terminal the output appears there; `> file` and pipes work; `--output FILE` writes the result (the text, or with `--json` the JSON document) to a file, the reliable way for a script to read it. A windowed exe cannot be waited for by an interactive shell, so scripts use a batch file, `start /wait`, `Start-Process -Wait` or a scheduled task and read the exit code (0 done, 1 some files failed, 2 bad arguments, 70 internal error, 130 interrupted); the README's Command line section shows how.
- The README's Command line section is now the full reference: every command, every option with its default, the field names and their checks, the Redact steps, the JSON output of each command, the exit codes, and worked examples for scripts and scheduled tasks. A test fails if a command, option, step or field is added without being documented.
- Requires redactor_common 2026-10-09-04.

## 2026-10-09#09 -- Command line: cbzredactor-cli

- New `cbzredactor-cli` (a console build beside the app; `python cbzredactor_cli.py` from source) with `info`, `set`, `convert`, `rename`, `move` and `redact`: the same engines the window uses, for scripts and scheduled jobs. It reads the app's settings and saved Redact recipe; `--dry-run` previews the commands that change files, `--json` prints one JSON document, and the exit code says whether files failed (see the README's Command line section).
- Nothing is overwritten and nothing is deleted for good: names that are taken get numbers, an existing `.cbz` is left alone, originals go to the Recycle Bin (or `--trash-dir`), and renames and moves are recorded for File > Undo Last Rename. A file the pattern has no name for is skipped instead of being called "untitled".
- build_exe.bat builds cbzredactor-cli.exe after the app, and the release attaches it.
- Requires redactor_common 2026-10-09-03 (the shared command-line skeleton).

## 2026-10-09#08 -- Redact: a CBR that was already converted

- The Redact step Convert used to fail a CBR/CB7/CBT whose .cbz of the same name already existed. It now carries on with that existing .cbz (the rest of the recipe runs on it and the row becomes it), says so in the log, and leaves the original untouched and never recycled. A .cbz that cannot be read still fails the file, and nothing is ever overwritten by a conversion.

## 2026-10-09#07 -- Loading a CBR that was already converted

- Converting while loading used to fail every CBR/CB7/CBT whose .cbz of the same name already existed ("... already exists -- not overwriting it"). It now loads that existing .cbz instead and says so in the status bar; the original is left alone (never recycled in this case) and the .cbz is not listed twice when it is in the same batch. Nothing is overwritten.

## 2026-10-09#06 -- Rename / Export / Move macros

- Five macro slots, run from the keyboard: **Ctrl+Alt+1** to **Ctrl+Alt+5** (also File > Rename / Export / Move Macros). A macro remembers everything in the Rename / Export / Move window: the pattern, the action (rename in place, export copies to a folder, or move into folders under the library root), the export folder / library root, zero-padding and the ASCII option.
- Fill a slot from the Rename / Export / Move window: set it up, then **Save as Macro** > Save as Macro 1..5 (it shows what a slot already holds; Clear Macro empties it).
- Pressing a hotkey runs the macro immediately on the **selected** files (never on the whole list when nothing is selected), with the usual progress, the rename log for Undo Last Rename, and the same checks as the window (an export macro with no folder says so and does nothing).
- Requires redactor_common 2026-10-09-02.

## 2026-10-09#05 -- Lookups: "Review changes" is a tick box

- The Review Changes page no longer opens by itself after a lookup. Every lookup dialog (Comic Vine, GCD, Bedetheque, ComicRack...) has a **Review changes before applying** tick box above its buttons; ticked, the page opens to choose the fields to apply, unticked (the default, remembered between runs) the results are applied as they stand, overwriting existing values. Undo still restores them. Parse Filename and the other paths keep their review.

## 2026-10-09#04 -- Lookups: a match without a cover says so

- In the GCD (and every other) lookup dialog, the Found cover preview stays empty when the source has no cover image, which looked like no match at all. It now shows a green "Match found (this source has no cover image)"; a search without a match says "No match" and a failed one "Lookup failed".
- Requires redactor_common 2026-10-09-01.

## 2026-10-09#03 -- Lookups save the files they changed

- After any lookup (Comic Vine, GCD online and local, Bedetheque, ComicRack...) applies its metadata, the files it changed are saved straight away, with the usual progress and error report. Undo still works: it restores the old values as unsaved changes. Tools > Preferences > Lookups turns this off, and the files then stay marked as changed until Save All.

## 2026-10-09#02 -- Comic Vine: sortable tables, clearer Stop and Cancel

- The series and issue tables in the Comic Vine lookup sort by clicking a header (Year, Issues, # and Cover Match sort as numbers, not text). A new search or series goes back to the ranked / numbered order.
- The buttons say what they do with your answers so far: **Stop – Keep Matches So Far** and **Cancel – Discard All**.

## 2026-10-09#01 -- Comic Vine: Yes straight from the series list

- When the selected series has the file's number, its cover is already shown, so **Yes – Use This Issue** now applies it right there; the separate "Choose This Series" click is gone. A series without that number leaves Yes greyed out. **Browse Issues** (new, series step only) opens the issue list to pick a different issue, and **Back to Series** returns from it.
- Button order is now Yes, No – Skip This File, Stop Here, Cancel, side by side (No used to sit at the far left).

## 2026-10-08#07 -- Comic Vine: Yes / No / Stop

- The Comic Vine lookup asks one question per file: **Yes – Use This Issue** applies the metadata and moves on, **No – Skip This File** moves on without it. **Stop Here** (was Finish) ends the chain: files already answered Yes keep their metadata, the current file and the rest are left alone. Cancel still discards everything.

## 2026-10-08#06 -- Comic Vine: see the right issue's cover while choosing the series

- Selecting a series in step 1 now shows the cover of the issue with the file's number straight away (with its cover-match figure in the table), or says which numbers the series does have. You can compare series by moving through the list instead of choosing each one first. The series' issues are fetched when it is selected and cached.

## 2026-10-08#05 -- Comic Vine: Finish applies the issue you have selected

- Finish in the Comic Vine lookup used to close the dialog and drop the issue selected for the current file unless Use This Issue had been pressed first, so nothing was applied. It now applies that issue too, then closes. With nothing chosen at all it stays open and says so.

## 2026-10-08#04 -- Shared Recycle Bin fix

- The path normalization for the Recycle Bin now also lives in redactor_common's move_to_trash, so every caller gets it.
- Requires redactor_common 2026-10-08-02.

## 2026-10-08#03 -- Recycle Bin: "[Errno 3] path not found" no longer fails every operation

- The fix from 2026-10-08#01 (a Recycle Bin move that reported an error but had actually moved the file is no longer retried into a failure) only covered Resize Images. Convert, Remove Pages, Clean Up Archives, Move into Folders, Redact and Move Duplicates to the Recycle Bin now use the same retry, so a busy file is retried briefly and a file that is already gone counts as moved.
- The real cause of the "[Errno 3] path not found" on Resize: the path reached the Recycle Bin in the extended-length form with mixed slashes (D:/Download with a long-path prefix), which the Windows shell rejects although the file exists. The path is now normalized to a plain one before the move.

## 2026-10-08#02 -- Comic Vine: choose the series and issue while looking at the covers

- **Import > Look Up via Comic Vine** is rebuilt. The old list of ranked issues that you ticked afterwards is gone; each file is now decided as you browse, in two steps like the ComicRack "Comic Vine Scraper" plugin:
  - **Series:** Comic Vine's matching volumes (series), best fit first -- name words, an issue count that can hold the file's number, a start year not after the file's year, a small penalty for foreign mirror publishers -- with the file's own cover next to the selected series' cover.
  - **Issue:** that series' issues in number order (1, 2, 10, then Annual 1) with the file's number selected. If the series has no such number, the dialog says so and lists the numbers it does have ("1-12, 14").
- **Cover Match:** the file's first page is compared with Comic Vine's covers (a perceptual hash; a wraparound cover is compared by its front half). The look-alike series is preselected and the figure is shown next to each series and issue. It only preselects: nothing is applied until you press Use This Issue.
- The series you choose is remembered for the next file of the same series (it goes straight to step 2; Back to Series changes it). Series, Number and Year can be edited and searched again at any time.
- Skip This File moves on; Finish applies what you have chosen so far. Applying still goes through the overwrite review and Undo as before.
- Removed: the old Comic Vine dialog, its Publisher / Series Year filter fields and "Other Matches" list (the series list replaces them). The Redact step's own Comic Vine lookup is unchanged.
- Requires redactor_common 2026-10-08-01.

## 2026-10-08#01 -- Error messages fit the dialog; a Recycle Bin move that already happened is no longer retried into a failure

- The "Some Files Failed to ..." warnings (load, save, resize, convert, move, clean up...) now wrap each error over several lines, one error per paragraph, so the whole reason is readable instead of running off the dialog's right edge. Up to 5 errors are shown, then "... and N more".
- Resize with "send the original to the Recycle Bin": if the Recycle Bin move reported an error but had actually moved the file, the retry failed with "[Errno 3] path not found" and the whole file was reported as failed. A file that is already gone after a failed attempt is now treated as moved, and the resize completes.
- Requires redactor_common 2026-10-08-01 (wrapped_errors).

## 2026-10-06#01 -- Shared library update

- No change to how the app works. Updates the shared redactor_common library to 2026-10-05-01 so all four Redactor apps ship the same version.

## 2026-10-04#01 -- Refresh drops files that are gone

- Refresh List (F5) now shows only the files that are still on disk: a file that was deleted or moved since it was loaded is removed from the list instead of staying as an error row. New files in the loaded folders are still picked up.

## 2026-10-02#02 -- Turn the pages in the cover preview

- The preview under the metadata fields now has **previous / next** buttons with a "Page 3 / 120" counter, so you can look through a book instead of only seeing its first page. With the preview focused (click it) the **Left/Right arrow keys** turn pages too, and **Ctrl + mouse wheel** works as well.
- Nothing is preloaded: a page is read from the archive (that one entry only) and decoded, shrunk while decoding, in the background only when you turn to it, with a "Loading" placeholder. The last 5 pages you looked at are kept so turning back is instant; selecting a different file starts again at page 1, and with several files (or none) selected the controls are off and the pages are dropped from memory.
- A page that is corrupt, unreadable or absurdly large (over 64 MB) shows "Could not read page N" and the buttons keep working. Pages follow the same natural name order as the rest of the app. The first-page thumbnails in the file list are untouched.
- Only CBZ files can be turned through; CBR/CB7/CBT files waiting for Convert to CBZ are not shown in the panel at all, as before.

## 2026-10-02#01 -- Apply with nothing selected writes to every loaded file

- With no file selected the left-hand panel was switched off and the Apply button read "Apply to 0 Selected" and did nothing, so tags typed into the panel could not be applied. Now, with nothing selected, the panel is live and **Apply to All N Files** (button, Operations menu, Ctrl+Return) writes the fields you filled in to every loaded file (the same "nothing selected = every loaded file" rule the other actions use). Fields you left blank are not touched; it is one Undo step; Save All writes it; the status bar says "Applied to all N files".
- Above 10 files it asks first, naming the fields about to be written. Files still waiting for Convert to CBZ are left out.
- With exactly one file selected the button now reads "Apply to Selected" (disabled; edits there apply live) instead of "Apply to 0 Selected". Selecting files works as before (Apply to N Selected).

## 2026-10-01#08 -- Converted pages are written in name order on every platform

- Converting a CBR/CBT/CB7 to CBZ packed the pages in the order the file system listed them, which is not sorted on Linux, so a converted book could have its pages stored out of order. They are now sorted by name before packing. (Found by the Linux test run of #06/#07.)

## 2026-10-01#07 -- Resize: remembered choices, Recycle Bin, much faster; resize while converting

- **Resize Images remembers what you chose.** Besides width, height, format and
  quality (already kept), the dialog now keeps *in place or export*, the export
  folder, "Only files marked Oversized" and a new **Send the original to the
  Recycle Bin** box, and opens the way you left it. They are all in Tools >
  Preferences > Resize defaults and in Export/Import Settings.
- **Resizing in place now sends the original to the Recycle Bin** (on by
  default; untick to overwrite directly). The resized file is written beside it,
  checked, and only then takes its place; if the Recycle Bin refuses, the
  original is left exactly as it was and the error is shown. Redact's resize
  step already worked this way (its saved file replaces the original, which goes
  to the Recycle Bin).
- **Resize is much faster.** 300 pages of 2400x3600 took 17.5 s here, now
  10.0 s (from a deflated archive 24.9 s, now 11.8 s). The slow parts were:
  the Pillow JPEG "optimize" pass, which ran one page at a time and took about a
  third of the time (files come out about 6% larger without it); a pause between
  batches of pages while the next batch started; resized pages being deflated
  again when the archive was packed (they are stored now, like converted ones);
  every page being fully decoded even when it was already within its limits
  (only its header is read now); and big JPEGs being decoded at full size (the
  decoder now shrinks them while decoding). More page threads are used on bigger
  machines (up to 12). Cancel still stops it and leaves no half-written file.
- **Converting can resize in the same step.** When a batch converts CBR/CBT/CB7
  files to CBZ (on load, the table's Convert, Convert from disk, the Collection
  report's Convert) you are asked *once per batch* "Resize pages in the same
  step?", with your Resize defaults shown and editable. It is one pass (extract,
  resize each page as it is packed, one check), not a conversion followed by a
  second rewrite: 100 pages took 4.4 s instead of 8.2 s. "Remember my choice" is
  saved as Tools > Preferences > Conversion > Resize pages while converting
  (Ask / Always / Never), so the convert-on-load flow does not ask forever.
  Redact never asks: it resizes while converting only when that is set to
  Always. Progress and Cancel work as before.

## 2026-10-01#06 -- Converting CBR/CBT/CB7 to CBZ: progress, Cancel, and much faster

- **No more frozen window while converting.** Every conversion (on load, from
  the table, Tools/Repair > Convert to CBZ, the Collection report's Convert,
  and the Convert step of Redact) now runs in the background under one
  progress dialog that shows the file name, "n of m" for a batch, a bar driven
  by the bytes processed (a busy bar when the archive's size can't be read
  up front) and the same text in the status bar. Even a single huge CBR now
  shows it.
- **Cancel** stops the batch and never leaves a half-written file: the .cbz is
  written under a temporary name and only renamed into place once it is
  complete and verified; extracted files are removed. A CBR is extracted by
  an external RAR tool in one go that cannot be interrupted, so a Cancel
  there takes effect as soon as that extraction ends (the dialog stays up and
  says so); CBT stops between files.
- **Several times faster.** Page images (JPEG, PNG, WebP, ...) are now stored
  as they are instead of being deflated a second time, which was most of the
  time for no size gain; pages are streamed in chunks rather than read whole
  into memory. A 450 MB, 300-page archive converts in about 5 s instead of 17
  s here. Because stored pages are copied, not recompressed, every later
  rewrite of the converted file (Save, Clean Up, Redact's later steps) is also
  much faster (0.5 s instead of 10 s for the same file).
- The same checks as before still run (the result opens, every entry passes
  its CRC check, and it has as many pages as were extracted); errors and
  messages are unchanged.

## 2026-10-01#05 -- Fuller right-click menu, and it works on unconverted rows

- **The right-click menu now offers every command that works on the selected
  files**, in the same order as the other Redactor apps: Rename File | Look Up,
  Organize, Bulk Edit, Repair | Redact, Convert | Remove from List. New:
  *Organize* also holds Parse Filename and Read Filename Tags; the new *Bulk
  Edit* submenu has Search and Replace, Change Case and Auto-Number; the new
  *Repair* submenu has Validate and Fix, Resize Images, Tag Low-Res Scans,
  Remove Credit Pages and Clean Up Archive Contents. They are the menu-bar
  commands themselves, so shortcuts and enabled state match. Whole-library
  tools (Find Duplicates, Collection, Compare Library with GCD) stay in the
  menus only.
- **Fixed: right-clicking a CBR, CBT or CB7 row (for example in the Size
  column) showed no menu at all**, so there was nowhere to choose Convert to
  CBZ. The menu now opens for those rows, with Rename, Organize, Redact,
  Convert and Remove from List; editing commands appear once a real CBZ is
  in the selection.

## 2026-10-01#04 -- Preferences dialog (Tools > Preferences, Ctrl+,)

- **New Tools > Preferences...** (shortcut Ctrl+,) gathers the everyday
  settings on four pages, each with a plain-language note under every control,
  OK / Cancel / Apply and "Reset to Defaults" for the page you are on:
  *Filenames* (ASCII-safe filenames, zero-pad numbers and width up to 10
  digits, Auto-Numbering padding), *Conversion* (what to do with CBR/CBT/CB7
  files on load, move originals to the Recycle Bin), *Resize defaults* (max
  width and height, quality, output format) and *Paths* (GCD local database,
  ComicRack library database, library root folder).
- Nothing about where settings are stored changed: older settings carry over
  as they are and Export / Import Settings keeps working. The Comic Vine key
  and GCD password stay in Tools > API Keys. The dialogs that check or build
  the GCD and ComicRack databases, and Conversion Settings, are still in the
  Tools menu.
- Known Credit Pages' menu shortcut letter is now D (P went to Preferences).
- Uses redactor_common 2026-10-01-06 (shared Preferences framework).

## 2026-10-01#03 -- Clean Up no longer renames pages unless asked (in Redact)

- **Clean Up Archive Contents is now three separate options**, each with a
  checkbox and a plain-language note in the dialog: *Remove junk files*, *Move
  pages out of folders* and *Rename pages to 001, 002, ...*. The dialog opens
  with all three ticked, exactly what the command always did, remembers your
  choice, and the file list follows the checkboxes. A file nothing would change
  is not listed; if every option would be a no-op the file is left untouched.
- **Moving pages out of folders keeps their own names** where that is safe.
  Where two pages would get the same name (compared without regard to letter
  case) a short sequence number goes in front ("003 - 001.jpg"); if the names
  still would not sort in reading order, every page gets its number. Page
  order never changes. Renaming alone keeps pages in their folders ("Folder/001.jpg");
  if that would change the order, the pages go to the top level instead and the
  review list says so. ComicInfo.xml is moved to the top level only together
  with folder flattening.
- **Redact's "Clean up archive contents" step gets the same three options**
  (recipe editor): remove junk on, move pages out of folders on, **rename pages
  off**. A Redact run therefore no longer renames pages to 001, 002 ... unless
  the recipe turns that on. The step still leaves an archive alone, and never
  reports it changed, when nothing applies.
- **Behaviour change for saved recipes:** a recipe stored before this version
  has no options for this step, so it takes the new defaults (junk and folders
  on, page renaming OFF). Previously such a run also renamed pages; tick *Rename
  pages* in the recipe editor to get that back.
- The manual command with all three ticked is unchanged. A junk-only cleanup
  no longer reorders the entries inside the archive.

## 2026-10-01#02 -- Old-encoding page names and nested ComicInfo.xml

- **Archives from older tools keep their page and folder names.** A ZIP entry
  name without the "UTF-8" flag was read as DOS cp437, so a page called
  `Märchen 01.jpg` showed as `MÃ¤rchen 01.jpg`, and the first Save wrote that
  mangled name back. Now: names whose bytes are really UTF-8 (many tools omit
  the flag) are shown correctly in the page list and sorting, and Save writes
  them flagged as UTF-8, which repairs the file for every reader. Names in a
  local code page (Shift-JIS, GBK, cp1252 ...) can't be decoded without
  guessing, so they are kept byte for byte: Save, Remove Pages, Clean Up and
  Resize write the entry with its original name bytes and flags. They still
  look odd in the app, but are never changed. (A Clean Up renames pages to
  plain numbers as before.)
- **One rule for finding ComicInfo.xml.** The collection scan accepted a
  ComicInfo.xml inside a subfolder while the editor only looked at the archive
  root, so the report could say "tagged" for a file the editor showed blank.
  Both now use the same rule: a root ComicInfo.xml (any letter case) wins;
  otherwise a nested one is read; with several nested ones the shallowest is
  read, then alphabetical order, and the row's Status tooltip says which.
- **Behaviour change on Save / Remove Pages:** a nested ComicInfo.xml that was
  read is written at the archive root and the nested copy is removed, so there
  are never two. When a root one exists, nested ones are left untouched.
- The scan stamp's page check now ignores whichever ComicInfo.xml the editor
  reads, and uses the repaired names. A file with a nested ComicInfo.xml or
  legacy-named pages that was already stamped may show "(changed since)" once.

## 2026-10-01#01 -- One shared archive-rewrite routine

- **Save, Remove Pages, Clean Up and Resize Images now share one rewrite
  routine** (`core/zip_rewrite.py`) instead of four near-identical loops that
  had drifted apart. Nothing you can see changes; what it guarantees is the
  same for all four: the original is replaced only by a finished, checked
  copy, the temp file is removed on every kind of failure (damaged,
  encrypted or unsupported entries, full disk, cancel), the archive comment
  and every entry's date, attributes, compression and creating system are
  carried over, and any zip-level problem is reported as a normal error.
- Slightly broader error handling: a truncated or damaged compressed entry
  (EOF/LZMA errors) is now reported as an unreadable file rather than a crash.

## 2026-09-30#20 -- Adopt redactor_common 2026-09-30-15

- **Adopt redactor_common 2026-09-30-15:** Redact saves retry briefly when
  Windows antivirus/indexer briefly locks a file.

## 2026-09-30#19 -- Validate results are stamped into the file

- **Validate / Fix Issues now records when a file was checked.** The result
  (OK, or ISSUES while something is left to fix) and the time are kept inside
  the CBZ, in a small `<RedactorScan>` element in ComicInfo.xml, so the record
  follows the file when it is copied. It is held in memory after the check,
  marks the file unsaved like any edit, and is written when you Save. Other
  readers (ComicRack, Kavita, ComicTagger) skip the element.
- **Status column:** shows `OK · 2026-09-30 14:05` instead of a bare `OK`
  (tooltip has the full time). If the pages changed since, it says
  `(changed since)`; if that can't be told, `(unverified)`. ISSUES rows are
  tinted orange. Opening a file never marks it unsaved.
- The page check is the central-directory list (name, CRC, size) of every entry
  except ComicInfo.xml, so saving metadata keeps a stamp current while
  replacing, removing, renaming or resizing pages makes it stale.
- **Redact:** the Fix ComicInfo issues step stamps the final status into the
  file it saves. A stamp alone never makes Redact rewrite a file it had
  nothing else to change. A pending scan stamp no longer blocks Remove Pages,
  Clean Up or Redact as "unsaved changes".

## 2026-09-30#18 -- Export / Import Settings

- **File > Export Settings... / Import Settings...** now work. They save and
  load one file, `cbzredactor-settings.json`, so a new install or a second
  computer can pick up your setup. You choose which sections to export, and
  Import shows what would change before applying anything.
- **Travels by default:** Redact recipe, Rename / Parse Filename pattern
  history, rename and numbering defaults (ASCII, zero-pad), column layout
  (order, visibility, widths), Genre and Language lists, Converting to CBZ
  settings, Resize Images defaults. Column changes apply at once; the rest is
  picked up the next time it is used.
- **This computer only (unticked):** GCD and ComicRack database paths, the
  library root and the last-used folder.
- **Never included:** the Comic Vine key and GCD password (nor the GCD
  username), the unencrypted-secret-file choice, and Known Credit Pages
  (a file of learned page thumbnails, not plain settings).

## 2026-09-30#17 -- Save All on Ctrl+S, F1 is free, zoom keys untangled

- **F1 no longer opens About.** F1 is the standard "Help contents" key on every
  platform; About is still in Help. (No alias: F1 is reserved for Help.)
- **Zoom In / Zoom Out** in the View menu share the keys (Ctrl++ and Ctrl+-)
  of the toolbar's zoom buttons instead of binding them a second time, which
  would have made Qt ignore both. **Reset Zoom** is **Ctrl+0**.
- **Ctrl+S now saves every changed file**, the same as Save All. There is no
  separate save-selected command any more: File has **Save All** (Ctrl+Shift+A,
  with **Ctrl+S kept as a second key for one release**) and **Save As...**
  (Ctrl+Shift+S, one file). The toolbar has a single Save All button. With
  nothing changed, Save All shows a short message in the status bar instead of
  a dialog.
- Tests check that no key is bound to two actions anywhere in the window.

## 2026-09-30#16 -- Command palette

- **Ctrl+K** (or View > Command Palette) opens a command palette: type a few
  letters to find any menu command, see which menu it lives in and its
  shortcut, and press Enter to run it. Greyed-out commands are listed but
  cannot be run.
- A test now checks the whole menu bar against the shared menu rules (heading
  order, unique mnemonics, no shortcut bound twice, standard shortcuts,
  canonical labels).

## 2026-09-30#15 -- New menu layout

- The menus now follow the shared Redactor layout: **File, Edit, View, Metadata,
  Repair, Tools, Help**. The keyboard shortcuts are unchanged, only the places
  in the menus moved.
- **Load Files / Load Folder** are now **Open Files / Open Folder**. **Save All
  Changed** is **Save All** (File). **Remove Files** is **Remove from List**.
  **Rename / Export Files** is **Rename / Export / Move** (it still holds the
  Move into folders mode). **Search/Replace**, **Case Conversion** and
  **Auto-Numbering** are now **Search and Replace**, **Change Case** and
  **Auto-Number**, in Edit next to Undo, Redo, Apply to N Selected and Redact.
- **Refresh List** moved from File to View. View also gets **Show Metadata
  Panel** and **Zoom In / Zoom Out / Reset Zoom** (Ctrl+0).
- **Metadata** holds Parse Filename, Read Filename Tags, a **Look Up** submenu
  (Comic Vine, Grand Comics Database, GCD Local Database, ComicRack Library,
  Bedetheque) and, new as menu entries, **Credit Pages** and **Number Issues**.
- **Repair** holds Validate and Fix, Resize Images, Tag Low-Res Scans, Remove
  Credit Pages, Clean Up Archive Contents, Convert to CBZ and Find Duplicates.
- **Tools** holds everything that used to be under Settings, plus a
  **Collection** submenu (Scan Collection Folder, Collection Report and Compare
  Library with GCD, which were the Collection menu and Import). There is no
  Collection menu, Import menu, Operations menu or Settings menu any more.
- **API Keys** is one dialog for the Comic Vine key and the GCD account.
  Converting to CBZ settings is now **Conversion Settings**.
- The toolbar is Open Files, Open Folder | Save, Save All | Apply | **Redact**
  (bold) | Undo, Redo | Panel, zoom. The right-click menu is shorter: Rename
  File, Look Up, a new **Organize** submenu (Rename / Export / Move, Number
  Issues, Credit Pages), Convert to CBZ, Redact and **Remove from List**.
- Export Settings and Import Settings appear in File, greyed out until this
  app has settings to export.
- Needs redactor_common 2026-09-30-13.

## 2026-09-30#14 -- Redact keeps the patterns it was saved with

- The Redact recipe editor now shows a **pattern trail** for the four pattern
  steps (Rename, Move into folders, folder path, filename): the pattern in
  effect and where it comes from, a dropdown of your recent Rename / Export /
  Parse Filename patterns, a preview on the first loaded file (or a built-in
  sample), and a **Use fallback** button.
- A saved recipe **keeps the pattern it was saved with**. Changing the Rename /
  Export pattern later no longer steers Redact, and nothing has to be
  recreated. The first time you open Edit Redact Recipe (before any save) each
  pattern is pre-filled with today's pattern, so pressing OK pins it. A blank
  pattern still follows the newest saved one; Use fallback clears it back to that.
- Redact's step that reads the filename uses the pattern stored in the recipe
  as is; blank still tries your saved patterns newest first.
- Needs redactor_common 2026-09-30-12.

## 2026-09-30#13 -- Read metadata from the folder path

- **Parse Filename** now understands folders. A pattern with a "/" such as
  `%series%/%title% %number%` or `%publisher%/%series% (%year%)/%series% %number%`
  matches the file name with its last part and the folders above it with the
  earlier parts, counted from the library root (the same root Rename / Export's
  "Move into folders" remembers). The preview shows a confidence and the parts
  that matched. Patterns without a "/" work as before.
- Redact has a new step, **Fill empty fields from the folder path**, before the
  filename and lookup steps. It fills only empty fields, applies a result the
  parser is sure of at the confidence threshold, and lists a weaker one under
  Needs review with the parts that did not match. It does nothing (with a note)
  until a library root is set and the file is inside it. Leave its pattern blank
  to use the newest saved pattern with a "/".
- Import > Read Filename Tags is unchanged (filename only).

## 2026-09-30#12 -- Move into folders

- **File > Rename / Export Files** has a third mode, **Move into folders
  under a library root**. The pattern may contain "/" to make sub-folders
  (for example `%publisher%/%series%/%series% %number%`); the preview shows
  each file's new path, and nothing is ever overwritten (a taken name gets
  "(2)"). The library root is remembered.
- The moves run with progress and per-file error reporting, and are logged as
  one batch: **File > Undo Last Rename** moves the files back and offers to
  remove the folders the move created. Rename and Export work as before.
- Redact's optional **Move into folders** step uses the same pattern and
  library root.

## 2026-09-30#11 -- Redact: one click to convert, clean, fill in and fix

- **Operations > Redact** (Ctrl+Shift+E, also on the toolbar) runs a recipe
  of steps on the selected files, or on all loaded files after asking, with
  no further questions. Each changed file is saved in place, verified, and
  its original goes to the Recycle Bin. It is not on the Undo stack (the
  Recycle Bin is the undo); renames and moves also go to Undo Last Rename.
- **Operations > Edit Redact Recipe...** turns steps on or off, reorders
  them, sets their options and the confidence threshold (default 90%).
  Steps that only guess (filename, lookup, credit pages) apply their guess
  at or above the threshold and list the rest under Needs review.
- Steps, on by default: Convert CBR/CB7/CBT to CBZ (saved under the .cbz
  name), Clean up archive contents, Fill empty fields from the filename,
  Fill empty fields from a database (local GCD / ComicRack first, then
  Comic Vine when a key is saved; offline is a note, not a failure), Fix
  ComicInfo issues, Tag low-res scans. Rename by pattern turns on once a
  rename pattern exists. Off by default: Remove known credit pages (only a
  suggestion), Resize oversized page images (1440 px), Move into folders.
- Files with unsaved edits or a load error are skipped and listed in the
  report, never overwritten.
- redactor_common 2026-09-30-10.

## 2026-09-30#10 -- Comic Vine key and GCD password move to secure storage

- **The Comic Vine API key and the GCD password are now kept in the
  Windows Credential Manager** (macOS Keychain / Linux keyring on those
  systems) instead of the settings file, where they sat as plain text
  and as an easily reversed scramble.
- **Existing keys are moved automatically** at startup and removed from
  the settings file once the secure copy is confirmed. If no secure
  store is available the old value is left in place and keeps working.
- The Comic Vine key and GCD account dialogs use a masked field that
  never shows the stored value (empty = keep it, Remove to delete).
- Where there is no secure store, the app asks whether it may use an
  unencrypted file in your user folder instead, and remembers a yes.
- redactor_common 2026-09-30-07; new dependency: keyring.

## 2026-09-30#09 -- Open in Default App

- Right-click menu gains Open in Default App (redactor_common 2026-09-30-04).

## 2026-09-30#08 -- ComicInfo.xml is parsed more strictly

- A ComicInfo.xml that declares an external entity (a file or network
  reference) is no longer expanded while reading; it is ignored.

## 2026-09-30#07 -- Saving several files and exporting show progress

- **Save with several files selected** now shows a progress dialog (with
  Cancel), like Save All Changed, instead of freezing the window.
- **Rename / Export by Pattern** shows progress while it renames or copies
  files; Cancel stops before the next file.

## 2026-09-30#06 -- Converting foreign archives can't abort the batch

- **A full disk, an entry name Windows can't hold or a corrupt 7-Zip
  stream now fails just that file** with a message; before, it escaped
  and stopped the whole conversion run.
- **A failed Convert no longer leaves a renamed file behind.** A ".cbz"
  that was really a RAR/7z/tar is renamed to its true extension to be
  converted; if the conversion fails it is renamed back, so the list row
  still points at a real file.
- **CBT extraction on older Python** (before 3.12) skips "../" names,
  absolute paths and links instead of extracting them anywhere.
- A ZIP renamed ".cbr" is copied to a temp file first, so a copy cut short
  never leaves a truncated .cbz.

## 2026-09-30#05 -- Saving and resizing can't lose a file

- **Save and Resize replace the original atomically** (`os.replace`). They
  used to fall back to copy-over-the-original when the rename failed.
- **Temp files are cleaned up on every failure**, including Save (which
  left `.tmp_write` behind). An encrypted entry, an unsupported compression
  method or a malformed header is now a normal "could not save" message,
  not an unhandled error.
- **Resize reports a decompression-bomb image as a failed page** and keeps
  the rest of the book going; Resize also keeps the archive comment.
  The Size column no longer gets stuck blank on such a page.
- **Remove Pages / Clean Up**: if the Recycle Bin step succeeded but the
  new file could not be put in place, the rewritten copy is kept and the
  message says where it is.
- redactor_common 2026-09-30-02 (from 2026-09-30-01).

## 2026-09-30#04 -- Zero-padding choices are remembered

- Rename / Export by Pattern remembers the zero-pad checkbox and width,
  and Auto-Numbering remembers its "Zero-pad to" width, until next time.
- redactor_common 2026-09-30-01 (from 2026-09-29-05): the shared dialogs
  that make this possible.

## 2026-09-30#03 -- Every lookup is in the right-click menu

- Right-clicking a file now has a **Look Up** submenu with Comic Vine,
  Grand Comics Database, GCD (Local Database), ComicRack Library and
  Bedetheque, the same entries as the Import menu.

## 2026-09-30#02 -- Resize summary says "from ... to ..."

- The Resize Complete box now reads "Total size went from 188.8 MB to
  202.9 MB (14.1 MB larger)" instead of "188.8 MB → 202.9 MB (-14.1 MB)".
  The old sign was "saved", so a file that grew showed a minus.

## 2026-09-30#01 -- Resize Images no longer freezes the window

- **Resizing runs on a worker thread.** Before, only the gap between two
  files let the window repaint, so one big file froze it for the whole
  re-encode.
- **Progress is per page**: the dialog shows the file and "page N of M"
  with a bar over all pages, and the status bar shows the same. Cancel
  stops within a moment, deletes the half-written temp file and leaves
  that file untouched.

## 2026-09-29#18 -- Collection Report no longer freezes the window on a big collection

- **The report is analysed on a worker thread** with a progress dialog,
  instead of blocking the window (about 30 seconds on a synthetic
  234,000-comic scan).
- **Big tabs (over 2,000 rows) are filled the first time they are shown**,
  with the window already up, instead of all at once when the report
  opens (about 11 seconds of table building before). Small reports open
  as before.

## 2026-09-29#17 -- Collection Report: the Fixes tab shows what it will change

- **The "What changes" column is now next to the fix type**, ahead of
  Folder. It used to sit off-screen to the right, so the tab showed which
  file and which kind of fix but not what would be written.
- A short note above the table explains that two rows for one file
  (set ComicInfo from the name / rename from ComicInfo) are alternatives.

## 2026-09-29#16 -- Collection Report: fewer false duplicates

- **Files with no readable issue number are no longer "duplicates" of each
  other.** A folder of specials or unnumbered issues (Nathan Never "Fuori
  serie", "Daredevil #192 ...") was reported as one big duplicate group.
  They are copies only when the whole file names match ("x.zip" and
  "x.cbz").
- **Each duplicate group is listed once**, not twice.
- **A date in the name ("2005-09") is no longer compared with ComicInfo's
  Number**, so it no longer offers to write the date into Number.

## 2026-09-29#15 -- A scan of another folder no longer replaces the first

- **Each folder keeps its own scan.** Scanning a second folder used to
  overwrite `collection_scan.zip`, so switching folders meant scanning the
  first one all over again. The old scan is now set aside next to it, and
  scanning that folder again picks it up: unchanged comics aren't read
  again.
- **Collection Report asks which folder's scan to open** when more than
  one is kept.

## 2026-09-29#14 -- Cover fingerprints in the collection scan

- **Scan Collection Folder... can fingerprint every cover.** You're asked
  at the start: no fingerprints, fingerprints kept in the scan file, or
  fingerprints also stored in the CBZ files. The Collection Report then
  shows, for duplicates, whether the covers match ("same cover" /
  "covers differ") and lists copies of one issue filed under different
  names (same number, same year, same cover). A cover on its own never
  makes two comics duplicates -- a TPB reuses issue 1's.
- **Stored in the CBZ** means the archive's ZIP comment: no file is
  added to the archive or the folder, no page or ComicInfo.xml changes,
  and other comic programs don't show it. Only the last bytes of the
  file are patched (not a rewrite); a comment that isn't ours is never
  touched; and it stays with the comic when it is moved or renamed.
  Saving, removing pages and cleaning up the archive keep it; a stamp
  whose cover page has since changed is ignored.
- Fingerprints are also remembered by the cover's checksum, so a comic
  that was moved or renamed isn't decoded again on a rescan.

## 2026-09-29#13 -- Convert to CBZ in the report's Fixes

- **Collection Report > Fixes now converts CBR, CB7 and CBT files to
  CBZ.** Each one gets a "Convert to CBZ" row (unticked, with Tick All
  Convert). The new file is verified before the original goes to the
  Recycle Bin, and one whose .cbz name is already taken is skipped and
  listed. The scan and report follow the change.

## 2026-09-29#12 -- Collection Report: far fewer false alarms, and a Fixes tab

Tried against a real collection of 234,000 comics, the report listed
about 77,000 findings, most of them wrong. Now:

- **Moves** 10,345 -> about 550, **split series** 1,702 -> about 25. A
  file is at home when any folder above it is named for its series
  ("Kuifje/1972 (52 issues)"); year, era and imprint folders
  ("DC, New Justice (2018-2021)/Green Lantern" and "DC, All In/Green
  Lantern") are your layout, not a split; the same title from another
  publisher, country or language ("Donald Duck" in Dutch and German) is
  a different series; "v2 Sensational She-Hulk", "Warlands v2 - The Age
  Of Ice" and "Crossovers/_Spider-Verse" folders are read properly.
- **Name vs ComicInfo** 46,993 -> about 2,650. Series compare ignoring
  accents, punctuation, "/" and ":" that a file name can't hold, "vN",
  brackets and extra words ("Thor v5" = "Thor", "Batman - Superman" =
  "Batman/Superman"); when a whole series says the same different thing
  ("Pep" for every "Pep Comics") that's its convention, and only the odd
  file out is reported. Cover date and release date a month or two apart
  (even across New Year) no longer disagree; "1982-24", "233-234",
  "Vol. 10" and Heavy Metal's "200405" agree with ComicInfo's number.
- **Duplicates**: "Part 1" / "Part 2", "(English)" / "(German)" and other
  copies told apart by title or brackets are different comics.
- **Names**: "TPB - v03 - Title", "TPB Vol. 2", "Greg - [Bernard Prince
  09] - Title" and "(Marvel, 2026-)" are read properly. A suggested name
  now keeps the title and the file's own publisher and date instead of
  rewriting them from ComicInfo, and is left out when it would lose an
  extra bracket.
- **New: a Fixes tab** with an Apply button for what can be repaired:
  wrong PageCount, a missing ComicInfo.xml (created from the file name),
  a .cbr that is really a ZIP (renamed .cbz), and, where a file's name
  and its ComicInfo disagree, either ComicInfo set from the name or the
  file renamed from ComicInfo -- tick whichever is right, only one of
  the two can be ticked. Nothing is ticked for you. Renames go in the
  rename log (Undo Last Rename); ComicInfo edits rewrite the archive
  and can't be undone, and you're asked first.

## 2026-09-29#11 -- Numbered TPBs with titles in the Collection Report

- **Fixed: TPBs named like "Zombie Tramp v3 TPB - v03 - Sleazy Rider
  (...)" were all read as the same TPB**, so Collection Report listed
  every TPB from the same year as a duplicate. The "v03" after
  "TPB - " is now read as the TPB's number (the third TPB of Zombie
  Tramp v3) and the rest as its title.

## 2026-09-29#10 -- One damaged comic no longer stops a collection scan

- **Fixed: Scan Collection Folder... could stop partway with an error**
  when one comic's ComicInfo.xml was damaged inside the archive (a
  corrupt or cut-off entry). That comic is now listed as "can't be
  opened" in the scan and report, and the rest of the collection is
  read as normal.

## 2026-09-29#09 -- Faster collection scan

- **Scan Collection Folder... is about 8x faster** on a first scan. It
  now reads several comics at once instead of one after another. Most
  of the time went on waiting -- on Windows, for the virus scanner to
  check each archive the first time it's opened -- and those waits now
  overlap. A rescan is as quick as before (unchanged files aren't
  opened at all).

## 2026-09-29#08 -- The Collection menu, for real this time

- **Fixed: the Collection menu was missing.** Scan Collection Folder...
  and Collection Report... (new in 2026-09-29#06) were never actually
  shown in the menu bar. They are now in their own **Collection** menu,
  between Operations and Settings.
- redactor_common 2026-09-29-05 (from 2026-09-29-04): a menu defined the
  wrong way now stops the app at startup instead of silently vanishing.

## 2026-09-29#07 -- Quitting while a cover loads

- **Fixed: the app could stay running after you closed it.** Quitting (or closing the window) while the selected comic's cover preview was still loading left the process hung forever in the background. It now exits as soon as that load finishes.
- redactor_common 2026-09-29-04 (from 2026-09-29-03).

## 2026-09-29#06 -- Collection scan and report

- **Collection > Scan Collection Folder...**: reads every comic under a
  folder you choose -- path, size, date, format, pages, key ComicInfo
  fields -- into `collection_scan.zip` (one CSV, zipped) next to the
  app. Only when you press it; nothing is watched. Reads only each
  archive's table of contents and ComicInfo.xml, handles paths over 260
  characters, re-reads only changed files on a rescan, and a stopped
  scan keeps what it read.
- **Collection > Collection Report...**: patterns and irregularities in
  the scan, learned from the collection's own layout (series + "vN"
  volume, TPBs with their series, spin-offs in their parent's folder):
  suggested moves, split series, file names breaking their folder's
  pattern (with the Library Organizer name suggested), duplicates, name
  vs ComicInfo disagreements, and formats & missing info. Moves and
  renames are ticked by hand, never overwrite, only run where the
  scanned folder exists, and File > Undo Last Rename takes them back;
  Save List... exports every finding as CSV.

## 2026-09-29#05 -- Validate / Fix Issues

- **Operations > Validate / Fix Issues...**: checks the selected files'
  (or all) ComicInfo.xml and proposes a fix per problem -- PageCount out
  of step with the archive, impossible dates (Year, Month, a Day that
  month doesn't have), scene tags or file extensions left in Series or
  Title (whole bracketed phrases only, as Read Filename Tags, so title
  words are safe), "[nn]" / "#007" in Number, stray spaces, "EN" or
  "en-US" in LanguageISO, Black & White and Manga suggestions from the
  tags; Count lower than Number is reported. Untick anything, Apply:
  one Undo step, written on Save.
- **Fixed: edits to the one selected file could be silently undone.**
  After Search/Replace, Case Conversion, Auto-Numbering or Number
  Issues changed the file shown in the side panel, the panel kept the
  old values -- and clicking another file wrote them back over the
  edit. The panel now reloads after such edits.

## 2026-09-29#04 -- Undo Last Rename

- **File > Undo Last Rename...**: renames are now logged (Rename/Export by Pattern, a filename Search/Replace, Rename File) and the newest one can be taken back -- even after restarting the app. It shows what will be renamed back first, and never overwrites: a file that has moved since, or whose old name is taken again, is skipped and reported. The in-app Undo still covers metadata edits only.
- redactor_common 2026-09-29-03 (from 2026-09-29-02).

## 2026-09-29#03 -- Clean up archive contents; Bedetheque Web link

- **Operations > Clean Up Archive Contents...**: tidies the names inside
  each archive -- pages renamed to plain numbers in reading order
  (001.webp, 002.webp, ...) and taken out of folders, which removes
  release-group names ("Zone-Empire/... (Zone-Empire) p1.jpg") and
  over-long paths; junk removed (Thumbs.db, .DS_Store, __MACOSX, .nfo,
  .sfv, .url, .txt ...). Page bytes, their order and ComicInfo.xml are
  unchanged. A review lists what changes per file (untick any); each
  original goes to the Recycle Bin; files with unsaved edits are
  skipped.
- **Fixed: page order.** Pages are now ordered numerically, as comic
  readers do -- an archive numbered 1, 2, ... 10 no longer reads 1, 10,
  2 (the cover, the credit-page check and page positions all use this
  order). All 49 sample archives had unpadded numbers or folders.
- **Fixed:** macOS "__MACOSX/._name.jpg" leftovers were counted as
  (broken) extra pages.
- **Look Up via Bedetheque** now records the album's Bedetheque page in
  Web, like the Comic Vine and GCD lookups.

## 2026-09-29#02 -- Small fixes

- Message boxes with several wide buttons keep their text next to the icon (on Linux the text could end up in a narrow strip far to the right).
- Removing originals uses redactor_common's shared Recycle Bin helper instead of this app's own copy (no change in behaviour).
- redactor_common 2026-09-29-02 (from 2026-09-29-01).

## 2026-09-29#01 -- ASCII-safe filenames

- **Rename/Export by Pattern: "ASCII-safe filenames"** -- new names use only plain ASCII letters, digits and punctuation: accents removed (é -> e, å -> a), æ -> ae, ø -> o, ß -> ss, typographic quotes and dashes made plain, and anything with no ASCII form (other scripts, emoji, symbols) dropped. For old file systems, network shares, e-readers, car stereos and sync tools that mangle anything else. The preview updates as you tick it, and the choice is remembered.
- redactor_common 2026-09-29-01 (from 2026-09-28-07).

## 2026-09-28#16 -- Shared release notes

No change to the app. The GitHub Release notes (every CHANGELOG section since the previous release) are now built by redactor_common's shared script instead of a copy in this repo (redactor_common 2026-09-28-07, from 2026-09-28-04).

## 2026-09-28#15 -- Linux version

- **A Linux download** alongside the Windows one:
  `cbzredactor-linux-x86_64.tar.gz`, a single self-contained program for
  64-bit desktop Linux (glibc 2.35+: Ubuntu 22.04+, Debian 12+, Fedora
  36+, Mint 21+). Built with Python 3.12 like the Windows version; the
  whole test suite runs on Linux as part of every release build.
- On Linux the settings (and the Known Credit Pages, the ComicRack
  database's default place) live in `~/.config/cbzredactor/`, the
  standard place, instead of next to the program; Windows is unchanged
  (redactor_common 2026-09-28-04).

## 2026-09-28#14 -- Compare your ComicRack library with GCD

- **Import > Compare ComicRack Library with GCD...**: compares the
  converted ComicRack library with the local GCD database and saves the
  difference -- what the library knows that GCD doesn't -- as a database
  plus three spreadsheets (CSV): series not found in GCD, issues not in
  GCD (with the library's own credits, characters, summary and Comic
  Vine link, ready to hand over), and GCD issues that lack credits,
  characters or a summary the library has. About 20-40 s for a
  234k-book library, cancellable.
- Series are matched by name (punctuation, "S.H.I.E.L.D."/"SHIELD", a
  trailing "TPB"/"v2" and GCD's [bracketed] qualifiers don't matter),
  start year, publisher ("DC Comics" = "DC"), language and shared issue
  numbers; a Comic Vine volume whose numbering carried on ("Detective
  Comics (2016)" #934-) is found in GCD's original series, and a run GCD
  splits by era over several series is matched across them -- always
  checked against the issues' publication years. Issue numbers compare
  across both sites' conventions ("6/1976" = "1976-06", "[nn]" = #1).
  Each match records how it was made; unmatched series are reported as
  "not found", since some are named differently rather than missing.
- On the real library: 22,906 of 28,407 series and 188,764 of 227,012
  issues matched; GCD lacks a summary for 71,803 of the matched issues,
  characters for 41,824 and credits for 26,399.
- GCD's dump has no cover images or per-issue cover flags, so covers
  aren't compared.

## 2026-09-28#13 -- Look up in your own ComicRack library

- **Settings > ComicRack Library Database... > Build from ComicRack
  Library...** converts a ComicRack library (its `ComicDb.xml`, plain or
  zipped) into a local database with the same layout as the GCD dump:
  series (Series + Volume + Publisher), issues, credits, characters,
  summaries, and the Comic Vine link and ids. Several files of one issue
  become one entry, taken from the best-tagged copy. File paths, sizes
  and reading history are never copied. About 30-40 s for 234k books,
  with a progress bar and a Cancel that really stops; a cancelled or
  failed build leaves any earlier one untouched.
- **Import > Look Up via ComicRack Library...**: the local lookup
  against that database -- milliseconds per file, offline -- writing the
  issue's own Web link (usually Comic Vine) instead of a GCD page.
- Both local lookups: a blank issue number (common in scene filenames)
  now also finds a #1, since one-shots are numbered #1 on Comic Vine and
  often on GCD.
- redactor_common 2026-09-28-03 (the shared dump importer).

## 2026-09-28#12 -- Local GCD lookup on the shared local-database layer

No visible change. The generic parts of the local GCD lookup -- opening
the file read-only, the in-memory name index, chunked queries, the
session cache, and the Settings dialog -- moved to redactor_common
(2026-09-28-02, core/local_db.py and gui/local_db_settings_dialog.py),
so other sources and apps can reuse them: a converted ComicRack
library, a Calibre library, or other dumps. What stays here is GCD's
own schema, ranking and ComicInfo mapping. Same results and speed on
the real 2026-09-15 dump.

## 2026-09-28#11 -- Cover thumbnails first

Cover thumbnails in the file list no longer wait behind the Size and
Credit Pages columns' background scans (a credit-page check decodes six
pages per file): those scans now run at a lower priority on the shared
background pool, so covers appear first.

## 2026-09-28#10 -- Find duplicates, keep the best copy

- **Operations > Find Duplicates...** (selected files, or all): the
  same comic loaded more than once, grouped, with the best copy
  suggested -- highest page resolution, then most pages (credit pages
  not counted), then the most filled-in ComicInfo, then the biggest
  file. Ticked copies go to the Recycle Bin and leave the list.
- **Matches the story, not just the cover**: visual fingerprints of the
  cover and of a few pages around 1/3 and 2/3 of the way in, compared
  with some slack (ads and credit pages shift page numbers between
  releases). A TPB reusing issue #1's cover is not a duplicate; a
  variant cover of the same issue is, labelled "different cover".
  Files sharing a Comic Vine/GCD link in Web are grouped as well.
- Survives resizing and re-encoding (tested with a real 329-page book
  against a re-encoded, smaller copy missing two pages; 14 unrelated
  books in the same run stayed separate). Fingerprinting runs several
  files at once and is cached, so a second run is instant.

## 2026-09-28#09 -- Find and remove scanner credit pages

- **Right-click > Credit Pages...**: a file's first 2 and last 4 pages
  as thumbnails; tick the scanner credit page ("scanned by
  <group>") and Remove. The page is removed and remembered -- the same
  idea as epubredactor's Junk Cover flag.
- **Credit Pages column** (shown by default): flags every file whose
  first/last pages match a remembered credit page ("last page", "2
  pages"), checked in the background like the Size column; sortable.
- **Operations > Remove Credit Pages...**: finds them in the selected
  files (or all), shows thumbnails for review, removes the ticked ones.
  Files shrink accordingly.
- **Visual matching**: a small image fingerprint, so a group's tag page
  is still recognised after resizing and re-encoding (CbxConverter's
  renamed, resized WebP pages included). Blank pages are never learned.
  Hints for pages not learned yet -- "zzzz_..." names, a scan group in
  the name, an odd page shape -- are shown but never pre-ticked.
- **Safe rewrite**: ComicInfo's PageCount and per-page (<Pages>)
  entries are corrected so page tags stay on the right pages; the
  original file goes to the Recycle Bin; files with unsaved edits are
  skipped until saved.
- **Settings > Known Credit Pages...** lists what's been learned, with
  thumbnails, and Forget for a mistake.

## 2026-09-28#08 -- Look up in your own copy of the GCD database

- **Import > Look Up via GCD (Local Database)...** searches a local copy
  of the Grand Comics Database -- GCD's SQLite data dump, which
  registered comics.org users can download. Milliseconds per file
  instead of seconds, offline, no hourly limit, and structured credits.
  The app never bundles, downloads or writes to it; **Settings > GCD
  Local Database...** explains how to get it and checks the file.
- Word-based series matching that ignores punctuation, so scene names
  find GCD's fuller titles ("M1 - Monster Racing League" -> "M1 Monster
  Racing League", "Mangaverse - Ghostlocke" -> "Marvel Mangaverse:
  Ghostlocke"). Unnumbered one-shots (GCD's "[nn]") match #1 or no
  number, and "[nn]" is never written to ComicInfo.
- Ranking: exact name, then a series start year from the filename
  ("Batman (2016) 045" -> the 2016 series), then the issue's year,
  then English editions ahead of translated reprints (offered under
  Other Matches; picking one is instant).
- Fills writer/penciller/inker/colorist/letterer/editor (combined GCD
  roles such as "pencils and inks" split correctly; free-text credits
  for older entries), title, date, genre, characters, publisher,
  **LanguageISO** and the issue's GCD page in Web. No covers (the dump
  has none).
- Fast without touching the file: series names go into an in-memory
  full-text index on first use (about 1.5 s), and queries steer SQLite
  to the right indexes itself -- the dump ships without index
  statistics, which made a naive credits query take 35 s instead of
  8 ms.

## 2026-09-28#07 -- Lookups no longer freeze the window

Comic Vine, GCD and Bedetheque lookups now run in the background: the
window keeps redrawing and Cancel responds at once, instead of the
whole app freezing for every request (seconds each against GCD). A
progress dialog is now shown even for a single file. Also applies to
Search This Item and picking one of the Other Matches.
(redactor_common 2026-09-28-01.)

## 2026-09-28#06 -- Faster, more reliable GCD lookups

Based on GCD's own API wiki
(github.com/GrandComicsDatabase/gcd-django/wiki/API):

- **Year-filtered searches.** The year from the file (ComicInfo, or the
  filename) is sent with the search, using GCD's own year filter --
  usually one request instead of paging through dozens of
  alphabetically-sorted matches. Falls back to no year if that finds
  nothing. Year is now an editable query field next to Series and
  Number.
- **Scene names find their series.** GCD's name search is a plain
  "contains", so "G.I. Joe - A Real American Hero" never found "G.I.
  Joe: A Real American Hero". A " - " in the name is now tried as ":"
  first.
- **Optional GCD account: Settings > GCD Account...** GCD limits
  anonymous API use per hour; a free account raises the limit (and GCD
  has said anonymous access may be switched off). Includes Test Login.
  The password is stored scrambled in this install's settings file --
  not hashed, because GCD's login needs the real password.
- **Hourly limit / rejected login stop the batch** with a clear
  message; the remaining files are skipped instantly instead of each
  failing on its own.
- **GCD lookups record the issue's GCD page** in the Web field.

## 2026-09-28#05 -- Scene filename parsing, Read Filename Tags, width presets

- **Fixed: online lookups couldn't read `.webp.cbz` names.** Files
  converted by CbxConverter end in `.webp.cbz`; the old guesser only
  stripped the last extension, so every such name came out with no
  issue number (GCD and Bedetheque can't search without one) and a
  series full of tags. Lookups now use a proper filename parser.
- **New filename parser** for scene-style names: series, issue number,
  "3 of 12" counts, `v01` volumes, "001 - Title" issue titles,
  `(Chapter 23)` reading-order markers, and which year is which (a year
  before the number, `Batman (2016) 045`, is the series' start year).
  Clean-up rules for URL escapes, `+`/`_` for spaces and `[]`/`{}`
  brackets.
- **Import > Read Filename Tags**: fills ComicInfo from the filename,
  no pattern to type. Bracketed tags are sorted: scan groups and
  sources into ScanInformation, editions into Format, completeness
  notes appended to Notes. Only whole bracketed phrases count, so title
  words are never stripped. Unrecognised tags are listed, not guessed.
  Per-field review, undoable.
- **Built-in scene-tag dictionary**: pattern rules for the regular
  group shapes (`-Empire`, `-DCP`, `Minutemen-`, `-Novus`, `N covers`,
  `NNNNpx`, ...) plus a cleaned list of ~350 irregular tags, seeded from
  the maintainer's ZenCBR training list.
- **Comic Vine lookups now record the matched issue's Comic Vine page**
  in the Web field.
- **Resize Images width presets**: Standard 1280px, Wide 1440px
  (default), HD 1920px, UHD 2560px, or custom.
- Credits: ZenCBR and CbxConverter, as inspiration (no code used).

## 2026-09-28#04 -- Tag Low-Res Scans

- **Operations > Tag Low-Res Scans**: adds `Low-res scan` to the Tags
  field of every low-res (yellow, under 1000px) book in the selection
  (or the whole list), so low-quality copies can be found and replaced
  later -- here via the Tags column, or in a comic server. Running it
  again removes the tag from books that are no longer low-res (e.g.
  replaced by a better scan). Other tags are kept and ScanInformation
  is never touched. Undoable; written on Save.

## 2026-09-28#03 -- Settings > Converting to CBZ...

- **When loading CBR/CBT/CB7 (or mislabeled) files**, choose:
  - **Add to the list unconverted** -- the new default. Nothing is
    written or removed until you convert from the table.
  - **Convert automatically** -- no prompt.
  - **Ask each time** -- the Convert Now / Add Unconverted / Skip
    prompt, which now has a **"Remember my choice"** box that saves
    Convert Now or Add Unconverted as the setting (Skip is never
    remembered).
- **Move originals to the Recycle Bin after a successful conversion**
  -- off by default, and now one setting for every conversion (load,
  right-click > Convert to CBZ, Import > Convert to CBZ) instead of a
  question each time.

## 2026-09-28#02 -- Ext column, convert from the table

- **New Ext column** (shown by default): the file's extension, plus its
  real format when they disagree -- `CBR → ZIP` (a renamed ZIP), `CBZ →
  RAR`. The real format is read from the file's first bytes.
- **Load prompt now has three choices**: Convert Now, **Add
  Unconverted**, or Skip. "Add Unconverted" lists the files as greyed,
  read-only rows (Status "Needs conversion"; editing, saving, lookups
  and resizing skip them). Sort by Ext, select, then right-click >
  **Convert to CBZ** -- each row is replaced by its .cbz in place.
  **Import > Convert to CBZ** converts the list's unconverted rows (the
  selected ones, or all), and only asks for files from disk when there
  are none.
- **Safer conversion:**
  - The method follows the real format: a ZIP named .cbr is simply
    copied (no unpacking); a .cbz that's really a RAR/7z/tar is renamed
    to its true extension first, then converted.
  - Every converted .cbz is checked (opens, passes CRC checks, same
    number of pages as extracted) before the original can be touched.
  - An existing .cbz is never overwritten; a failed conversion leaves
    no half-written file behind.
  - Originals you choose to remove now go to the **Recycle Bin** (new
    dependency: `send2trash`) instead of being deleted permanently.

## 2026-09-28#01 -- Size column, smarter Resize Images

Resize features modeled on CbxConverter (github.com/tomek-o/CbxConverter),
done in-process with Pillow rather than by wrapping ImageMagick.

- **New Size column** (shown by default): each book's typical page
  width, colored by band -- **yellow** low-res (under 1000px),
  **green** acceptable (1000-1599px), **orange** oversized (1600px+).
  It's the median width of the single (portrait) pages, so double-page
  spreads and a one-off huge cover don't mark a book oversized. The
  tooltip shows the most common widths, typical height and spread
  count. Measured from image headers only (about 50ms for a 200-page
  book), in the background for visible rows; sorting by Size measures
  the rest first.
- **New File Size column** (hidden by default for new installs).
- **Resize Images...:**
  - Default target width is now **1440px** (lands in the green band).
    A width you've already used is still remembered.
  - Optional **height limit**, for tall manga/webtoon pages (not
    doubled for spreads).
  - Optional **output format**: JPEG or WebP. Converting re-encodes
    every page and renames it to the new extension, keeping reading
    order; a page whose new name would clash with another entry keeps
    its format.
  - **"Only files marked Oversized"** option, so a whole list can be
    fixed in one go.
  - Pages are processed in parallel, so big books resize faster.

## 2026-09-23#02 -- shared resizable cover area

The side panel's cover/fields splitter is now redactor_common's shared
`ImagePanelSplitter` + `ImagePreviewBox` (2026-09-23-02), promoted from
this panel and its siblings. Same behavior, plus: after an image has
been dragged large, the pane can be dragged smaller again (the image
label no longer insists on its current size).

## 2026-09-23#01 -- Covers off the GUI thread, table thumbnails

- **Cover thumbnails in the table** (Filename column), loaded lazily:
  only rows on screen ever read or decode a cover, in the background --
  epubredactor's mechanism (a 15k-book table went from ~126s to ~2.6s),
  now shared as redactor_common's `VisibleRowsWatcher` + `AsyncIconCache`.
- **Selecting a file no longer stutters on its cover.** The side panel
  used to decode page 1 at full resolution (often 3000x4500 px) on the
  GUI thread on every selection change; it's now read, downscaled and
  decoded in the background.
- **Refresh List picks up new CBT/CB7 files** too (it only looked for
  .cbz/.cbr), via the shared `folder_refresh`, using the same folder scan
  as Load Folder.
- Startup, crash log, app paths, pattern history, Genre/Language list
  rules and the version bump are the shared implementations now;
  redactor_common pinned to 2026-09-23-01.

## 2026-09-22#02 -- Comic Vine: narrow an ambiguous match by Publisher / Series Year

A common series name (e.g. "Batman") can match several different
Comic Vine volumes -- reboots, imprints, unrelated same-named series
-- that Series + Number alone can't tell apart. The Look Up via Comic
Vine dialog's query-correction panel now has two more fields,
**Publisher** and **Series Year** (the volume's own start year, not
the specific issue's cover date), both purely opt-in and blank by
default. Fill either in for a row and click Search This Item to keep
only candidates from that publisher and/or that volume's start year
(falls back to the full candidate list if nothing matches, rather than
going empty on a typo) -- see `core/comicvine_lookup.py`'s new
`filter_candidates_by_series()`/`fetch_volume_info()`.

## 2026-09-22#01 -- Rename/Export: month always padded, number padding width is selectable

Rename/Export by Metadata Pattern had two padding gaps. `%month%` now
always renders as 2 digits ("02" for February, not "2") -- unlike
`%number%`'s padding, this isn't a per-run choice, it's just always
correct, so there's no checkbox for it. Separately, `%number%`'s
existing zero-pad checkbox now has a width dropdown next to it (2, 3
or 4 digits, e.g. "01", "001", "0001") instead of always padding to a
fixed 2 digits.

Both are built on `redactor_common`'s `RenamePatternDialog`/
`zero_pad_numeric_value()`, generalized to take a configurable width
and a new `always_pad_fields` map (bumped to `2026-09-22-01`) -- see
that project's own changes for details.

## 2026-09-19#01 -- Comic Vine matching quality and "Other Matches Found"

The Comic Vine lookup no longer just applies whatever result Comic
Vine's own loose text search happened to rank first. `core/
comicvine_lookup.py` now re-scores every candidate itself (word-overlap
series-name match, an issue-number sanity check, and a year sanity
check against ComicInfo.xml's own Year or a filename annotation like
"(2016)" -- see the new `core/filename_guess.py:guess_year()`),
roughly following the approach the ComicRack "Comic Vine Scraper"
plugin's own MatchScore uses. The best-scored candidate is still what's
auto-applied, but the next few runners-up are now shown as a pickable
"Other Matches Found" list in the lookup dialog's detail panel (built
on `redactor_common`'s new `resolve_alternative` support, bumped to
`2026-09-19-01`) -- so when the top pick is still wrong, picking the
right one is a click away instead of requiring the Series/Number text
to be corrected and re-searched.

## 2026-09-14#02 -- overwrite-review dialog promoted to redactor_common

No functional change here -- `gui/overwrite_review_dialog.py`
(`OverwriteReviewDialog` + `build_overwrite_review_rows()`) and
`MainWindow._resolve_overwrite_conflicts()`'s own logic moved into
`redactor_common.gui.overwrite_review_dialog` (new
`resolve_overwrite_conflicts()`), since that code had zero
project-specific dependencies to begin with and epubredactor wants the
same per-file, per-field review for its own metadata-lookup dialogs.
`_resolve_overwrite_conflicts()` is now a thin wrapper calling the
shared function. Bumped `redactor_common` to `2026-09-14-01`.

## 2026-09-14#01 -- CBT and CB7 support, plus a conversion prompt

Import > Convert to CBZ (renamed from "Convert CBR to CBZ") now also
handles **CBT** (tar-based comic archives, via Python's stdlib
`tarfile` -- no extra dependency) and **CB7** (7-Zip-based, via the
new optional `py7zr` dependency -- unlike CBR's `rarfile`, no separate
binary to install). All three are still strictly read-only and
converted to a real `.cbz` before anything touches them, same as CBR
always was; see README's "Foreign archive formats" section.

**Loading a CBR/CBT/CB7 now prompts once per batch** ("N file(s) need
to be converted to CBZ -- convert now?") instead of converting
silently the way CBR alone used to -- with an opt-in checkbox to also
delete the original file(s) after a successful conversion (off by
default; a failed conversion never deletes anything).

Also fixes a real bug caught by the new tests: converting an archive
whose entries predate 1980 (tar in particular often defaults to the
epoch, 1970, when no timestamp was set) used to crash outright --
`zipfile` can't represent a pre-1980 date, and the old code derived
each written entry's timestamp from the extracted file's own mtime on
disk. Now stamps the current time instead, which nothing reads back
out of a comic archive's page images anyway.

`core/cbr_convert.py` is gone, replaced by `core/
foreign_archive_convert.py` (one shared module for all three formats).

## 2026-09-13#03 -- Save now shows which file it's on

Saving files...'s existing progress dialog now shows the current
filename too ("Saving: foo.cbz"), via
`redactor_common.gui.run_with_progress`'s new `label_for` param, same
as epub/mp3/video's save dialogs. Bumped `redactor_common` to
`2026-09-13-03`.

## 2026-09-13#02 -- Ctrl+E/Ctrl+I export/import shortcut pairing

Rename / Export Files... moves from Ctrl+Shift+R (this morning's
choice) to **Ctrl+E**, and Parse Filename... from Ctrl+E to **Ctrl+I**
-- a deliberate export/import mnemonic pair for the two directions of
the filename<->metadata relationship, requested explicitly. Applied
family-wide via `redactor_common.gui.standard_shortcuts`.

## 2026-09-13#01 -- hotkey audit: Redo, real F2, and family-wide alignment

Full audit of keyboard shortcuts across the whole Redactor family
against Qt's own Windows-standard bindings (verified via
`QKeySequence.keyBindings()`, not assumed). Real changes here:

- **New Redo** (Ctrl+Y, Operations menu and toolbar, right after Undo)
  -- `redactor_common.core.undo.UndoManager` gained real redo support.
- **F2 now directly renames the one selected file** (Explorer
  convention) -- same action the right-click "Rename File..." already
  did, now also reachable by keyboard. The pattern-based batch tool
  ("Rename / Export Files...") moves to **Ctrl+Shift+R** to make room
  -- matches videoredactor's own existing convention for the same
  shape of feature.
- **Parse Filename... moves from F3 to Ctrl+E** -- F3 is
  `QKeySequence::FindNext` (search) everywhere else; a metadata tool
  had no business sitting on it.
- **Search/Replace... gains Ctrl+H** (`QKeySequence::Replace`).
- **About gains F1** (`QKeySequence::HelpContents`).
- **Exit's shortcut hint removed** -- Alt+F4 already closes this (or
  any) app at the OS level, verified with a real launch-and-close
  test; the explicit Ctrl+Q hint wasn't adding anything.

New shared `redactor_common.gui.standard_shortcuts` module is now the
source of truth for all of the above, imported instead of literal key
strings, so this doesn't drift again.

## 2026-09-10#06 -- Quick "Number Issues" on right-click

- **New "Number Issues..." in the table's right-click menu** -- the
  quick, one-prompt version of Auto-Numbering: just asks for a
  starting issue Number and numbers the selected files +1 per row, no
  field picker or preview (Operations > Auto-Numbering... is still
  there for that). Decimal-capable, so a special issue at "3.5" works
  directly. Built on `redactor_common.gui.quick_series_number`,
  promoted from epub's own quick right-click Number Series. Bumped
  `redactor_common` to `2026-09-10-04`.

## 2026-09-10#05 -- Auto-Numbering

- **New "Operations > Auto-Numbering..."** -- assigns a sequential
  number to a chosen field across the selected files, in table order
  (start value, increment, zero-padding, and a separator for non-
  numeric fields, e.g. "01 - Pilot"). Number/Count/Volume/Alternate
  Number/Alternate Count/Story Arc Number get numeric (direct-write)
  treatment -- everything else is prefixed onto its existing value
  instead. Built on `redactor_common.gui.auto_numbering_dialog`,
  promoted from video (the only sibling project that had a generic
  version of this -- epub's "Number Series" is narrower). Same
  explicit-selection-required convention as Case Conversion/Search-
  Replace here. Bumped `redactor_common` to `2026-09-10-03`.

## 2026-09-10#04 -- smaller download

No functional changes. The built .exe is now noticeably smaller
(~67.2MB -> ~54.7MB, about 19%) because UPX compression -- already
configured in the PyInstaller spec (`upx=True`) but never actually
installed in the build environment, so it had silently done nothing on
every release so far -- is now genuinely wired into `build_exe.bat`.
Same fix applied across the whole Redactor family.

## 2026-09-10#03 -- Look Up via Bedetheque

New lookup source for francophone comics: `Import > Look Up via
Bedetheque...` searches [Bedetheque](https://www.bedetheque.com/), the
reference database for French-language "bande dessinée," by Series +
Number (like GCD, unlike Comic Vine's free-text search) -- best for
BD titles Comic Vine and GCD tend to have thin or no coverage of.

Analyzed three community scraper projects first (givka/bedetheque-scraper,
vsoeiro/bedetheque, maforget/Bedetheque-Scrapper-2), then verified
everything directly against the live site rather than trusting them --
two are years old, one archived, and the site's been redesigned since:
all three documented an individual-issue URL scheme that no longer
exists. What's still accurate, cross-validated by all three and
confirmed live, is the underlying "Label : Value" field structure a
real issue page uses.

Bedetheque sits behind Cloudflare -- a plain HTTP request gets 403 on
every page. Uses the optional `cloudscraper` package (mimics a real
browser's TLS fingerprint and solves the JS challenge programmatically)
rather than bundling a real headless browser -- lighter dependency, no
browser binary to ship in the PyInstaller build. You'll get a clear
"install cloudscraper" message if it's missing, not a crash. Same
review-then-Apply flow as the other two lookups, including the
side-by-side Current/Found cover comparison and the editable Series/
Number correction form.

11 new tests in `test_bedetheque_lookup.py`, using response shapes
captured directly from the live site.

## 2026-09-10#02 -- Per-file, per-field review before any overwrite

Replaced the old all-or-nothing "Overwrite All / Keep Existing /
Cancel" choice (shown whenever a lookup or Parse Filename would
overwrite an existing value) with a real per-file, per-field review:
"we need per field. There could be instances where we want some
fields, but not all." This is now the standard confirmation step for
every metadata-writing path that could clobber existing data -- not an
opt-in extra.

- New **Review Changes** dialog (`gui/overwrite_review_dialog.py`):
  every field a change would touch, for every affected file, shown
  side by side with its current value, each with its own Apply
  checkbox -- grouped by file so a file with several changed fields is
  reviewed as a whole. A field that's currently blank starts ticked
  (nothing to lose); a field that would actually replace a different,
  non-blank value starts unticked, requiring a deliberate per-field
  opt-in. You can accept some fields from an import and reject others
  on the very same file.
- A batch with nothing to overwrite still skips the dialog entirely --
  there's nothing to review when nothing would be clobbered, same as
  before.
- Built on `redactor_common.gui.preview_table.PreviewTableController`
  (the same "before/after + Apply checkbox" shape Search/Replace and
  Case Conversion already use), extended there with an optional
  grouping column and a per-row default-checked state specifically for
  this. Bumps the `redactor_common` pin to `2026-09-10-02`.

12 new tests across `test_overwrite_review_dialog.py` and a rewritten
`test_main_window_overwrite.py` (the old QMessageBox-button-clicking
tests no longer apply -- replaced with tests that exercise the real
dialog's default-checked logic and per-field selection, not a mocked
stand-in for it).

## 2026-09-10#01 -- quick single-file rename

Double-click a Filename cell (or right-click a single selected file >
Rename File...) to fix a typo in one filename directly, without going
through the pattern-based "Rename / Export Files..." batch tool.
epubredactor already had this (its own local copy); mp3redactor added
it too and promoted the reusable part to `redactor_common`
(`gui/rename_single_file.py`, tag `2026-09-10-01`, bumped here) --
cbzredactor consumes that shared function rather than writing another
local copy.

- Renames on disk immediately (extension kept automatically, current
  name pre-filled), refuses illegal characters/reserved Windows names/
  an already-existing filename with a clear message rather than a raw
  exception or a silent overwrite. A physical file operation -- not
  pushed onto the undo stack, same as Save/the batch rename tool.
- Right-click menu only offers it when exactly one book is genuinely
  selected (checked via `self._selected_rows`, not `_target_books()`'s
  own "select one, some, or fall back to everything loaded" fallback
  used elsewhere in this menu) and never for a book that failed to load.

Verified end-to-end against a real `.cbz` file on disk (not mocked): a
real double-click dispatch, a real rename, correct no-op on every
other column, and correct context-menu gating for a real single
selection vs. no selection. Full suite: 139 passed. No new permanent
test file -- this project's GUI layer has no automated test coverage;
the underlying `rename_file_on_disk()`/`validate_filename_stem()` logic
is already covered by `redactor_common`'s own test suite.

## 2026-09-07#01 -- redactor_common adoption fixes: row tinting, path-too-long handling

A cross-repo review of `redactor_common` adoption across all four
Redactor apps found this project was the only one without row color-
tinting or path-too-long protection, and still had an inline duplicate
of the shared QMessageBox fix. Fixed:

- **Row color-tinting** -- a file's whole row now tints amber (unsaved
  change, or a page-count mismatch that'll be corrected on save) or
  red (failed to load), via `redactor_common.gui.colors`, matching
  epub/mp3/video. Previously the Status column was plain text only.
  Also adopted `TABLE_SELECTION_STYLESHEET` for its current-cell focus
  outline (safe now -- see the `redactor_common` fix below).
- **Path-too-long protection** -- `CbzBook.save()`/`resize_images()`'s
  failure messages now route through `redactor_common.core.
  save_errors.describe_save_error()`, explaining Windows' 260-
  character path limit clearly instead of a raw exception string.
  Also fixed a related gap while in this code: the final `shutil.move()`
  rename step used to sit OUTSIDE the try/except entirely, so a
  failure there (a real possibility -- the temp file's `.tmp_write`/
  `.tmp_resize` suffix is longer than the final path) would propagate
  raw and uncaught instead of setting `save_error` at all.
- Inlined QMessageBox max-width stylesheet -> the shared
  `redactor_common.gui.qmessagebox_style.apply_message_box_style()`.
- Bumped the `redactor_common` pin to `2026-09-07-01`, which also
  fixes a real bug at the source: `colors.py`'s
  `TABLE_SELECTION_STYLESHEET` used to hardcode a selected row's own
  background/text color, silently overriding `apply_theme()`'s
  WCAG-verified, light/dark-aware selection colors -- moot for this
  app specifically (it never imported `colors.py` before now), but
  the fix is what makes adopting the stylesheet here safe today.

6 new tests across `test_row_status_color.py` and `test_cbz_file.py`.

## 2026-09-06#08 -- Fixed: side panel collapse button getting stuck

"button to collapse left field does not include cover. Pushing the
button afterwards does nothing. leftbar is stuck."

Root cause: the cover box sat directly in the panel's own splitter as
a plain `QGroupBox`, not wrapped in a `QScrollArea` the way the field
groups already are. A `QGroupBox`'s `minimumSizeHint()` is inflated by
its own title text width -- "Cover (First Page)" alone forced roughly
a 254px floor, and neither `setMinimumWidth()` nor `setMinimumSize()`
can override that (confirmed directly; `minimumSizeHint()` is a
separate, un-overridable computation `QSplitter.setSizes()` clamps
against). So collapsing looked like it worked -- the field list
visibly shrank via its own scroll area's much smaller floor -- while
the cover silently held the whole panel open at ~262px, nowhere near
the 70px target. Since the resulting width was still bigger than
`collapsed_width`, `is_collapsed()` incorrectly reported `False` right
after "collapsing", so the next click tried to collapse again instead
of restoring -- the stuck button.

Fixed by wrapping the cover box in a `QScrollArea` too (a
`QScrollArea`'s own `minimumSizeHint()` stays small regardless of its
content's) -- purely a minimum-size trick, the cover still renders at
full size normally, only shrinking with a scrollbar if the panel is
dragged narrower than the cover's own natural width.

4 new tests in `test_main_window_panel_collapse.py`, verified to
actually fail against the old code before the fix.

## 2026-09-06#07 -- Remember last directory for Load Files/Folder

Both dialogs previously always opened wherever Qt/Windows defaulted to
-- now they start from the last directory actually used, persisted
across restarts (`gui/app_settings.py`'s `load_last_directory()`/
`save_last_directory()`, same shape as the epub tool's equivalent).
Reported alongside the same gap in mp3redactor, which got its own
fix using its plain-configparser settings instead of QSettings.

## 2026-09-06#06 -- Lookup dialogs: side-by-side cover comparison

"The scrapers need more usability... show the existing cover page of
the comic ... and the one from the scraper ... so that we can see that
they are the same comic." Both `Import > Look Up via Comic Vine...` and
`Import > Look Up via Grand Comics Database...` now show the selected
row's file's own **Current** cover right next to the source's
**Found** one, so a wrong match (different series, wrong issue) is
obvious at a glance instead of only surfacing after Apply.

Promoted to `redactor_common.gui.lookup_dialog.LookupDialogBase` as a
new optional `get_local_cover(item) -> bytes | None` parameter (tag
`2026-09-06-05`) -- backward compatible for any future consumer that
doesn't supply one (that side just reads "No local cover"). Both
cbzredactor dialogs pass `book.read_first_page_bytes()`. Cover preview
size halved per slot (220x320 -> 170x250) to fit two side by side; the
dialog's own default size grew (1020x600 -> 1150x640) to keep both
comfortably readable.

3 new tests in `test_lookup_dialog_covers.py`.

## 2026-09-06#05 -- Genre picker redesign, uniform selection theme, sortable columns, panel scroll fix

Four separate real-use complaints, fixed together:

- **Genre/Language quick-pick redesign**: "the genre list gets too
  long to see the apply button." The flat `QMenu` behind the "+"
  button had no search and no real scroll affordance once enough
  custom genres piled up (Settings > Add/Remove Genres...), so it
  could overflow the screen entirely. Replaced with
  `redactor_common.gui.quick_pick_dialog.QuickPickDialog` (new,
  promoted): a fixed-size dialog with a filter box and a genuinely
  scrolling list, so OK/Cancel stay visible no matter how long the
  list gets. Genre stays multi-select (pick several, appended at
  once); Language stays single-select (replaces the field).
- **Uniform, dark-mode-safe selection** ("Selection is shit, can't see
  what is selected in dark mode... want uniform behaviour across the
  apps"): none of the four Redactor apps ever set an explicit style or
  palette, so each just inherited whatever the native platform style's
  own dark-mode approximation happened to render -- often low-contrast
  for a selected row. New `redactor_common.gui.theme.apply_theme(app)`
  switches to the Fusion style + an explicit palette (light or dark,
  auto-detected from the OS), with a Highlight/HighlightedText pair
  verified against the real WCAG contrast formula rather than
  eyeballed. Wired into all four apps' `main.py` (one line each) since
  "uniform" was the explicit ask, not just a cbzredactor fix. Found and
  fixed a genuine landmine along the way: epub/mp3/video each still had
  a stale, untracked `redactor_common/` leftover (pure `__pycache__`
  droppings from before their migration to the pip dependency) sitting
  in their project root, silently shadowing the real installed package
  for any newly-added module whenever Python resolved imports with
  that project's own directory on `sys.path` -- exactly how `main.py`
  normally runs. Deleted in all three (zero `.py` sources, zero
  git-tracked files -- safe to remove outright).
- **Click a column header to sort by it** -- click again to reverse.
  Deliberately does NOT use `QTableWidget.setSortingEnabled(True)`
  (Qt's own item-based sort would silently break every "table row N is
  `self.books[N]`" assumption throughout `gui/main_window.py` -- save,
  remove, bulk edit, lookups, and more all index into `self.books` by
  row). Instead sorts `self.books` itself and rebuilds the table from
  it, the same pattern `_rebuild_table()` already uses for Refresh/
  Clear/Remove -- so that invariant never breaks. Numeric-natured
  columns (Number/Count/Volume/Year/Month/Day/Pages/Community Rating)
  sort numerically, not lexicographically ("9" before "10"). A sort
  stays applied across a subsequent Load/Refresh (new arrivals get
  folded back into it, not just tacked onto the end).
- **Field panel now actually scrolls with the mouse wheel**: the
  `QScrollArea` itself was never broken (verified directly -- it always
  computed a correct scroll range), but the Age Rating/Manga/Black &
  White/Community Rating combo/spin boxes silently consumed the wheel
  event to change their own value instead of letting it reach the
  scroll area, the moment the cursor happened to be hovering over one
  of them while scrolling -- a well-known Qt gotcha for any
  `QScrollArea` containing a combo/spin box. Fixed with
  `_ScrollSafeComboBox`/`_ScrollSafeDoubleSpinBox`, which ignore the
  wheel unless they actually have focus.

17 new tests across `test_main_window_sort.py`,
`test_metadata_panel_scroll.py`, and
`test_metadata_panel_quick_pick.py`; 7 more in `redactor_common`'s own
`tests/test_theme.py` (the WCAG contrast checks).

## 2026-09-06#04 -- Resize Images..., with double-page-spread detection

New feature, not a fix: shrinking an extremely large CBZ's page images
down to a target max width, requested with the explicit constraint
that it be "smart enough" not to crush a double-page spread down to
single-page detail.

- **Operations > Resize Images...** -- target max width + JPEG quality,
  resize in place or export copies to a folder (originals untouched).
  Uses [Pillow](https://python-pillow.org/) (new dependency), not an
  external ImageMagick install -- a deliberate choice: this project
  already has one "you need an external tool on PATH" pain point (CBR
  conversion's unrar requirement, still on the backlog to fix by
  bundling a portable binary) and a pure-Python library avoids adding
  a second one, bundling straight into the existing PyInstaller build.
- **Double-page spread detection**: a page wider than it is tall
  (landscape or square) is treated as a spread -- true for a two-page
  spread scanned/exported as one image, false for virtually any real
  single comic/manga page. A detected spread gets **double** the
  target width rather than being squeezed to the single-page target,
  so each half keeps the same effective per-page resolution a normal
  page would.
- Only ever shrinks, never upscales -- a page already at or under its
  (possibly-doubled) target is returned completely byte-for-byte
  unchanged, not just "same dimensions after a pointless re-save".
- No preview-before-commit table (unlike Rename/Export, Parse
  Filename, etc.): accurately estimating file-size savings means
  decoding/re-encoding every page once already, which is exactly the
  expensive extra pass this feature exists to help avoid paying twice
  on the huge files it's meant for. Instead: an upfront warning in the
  dialog, and a real (not estimated) pages-resized/skipped/failed +
  total-size-before/after report once it's actually run.
- No Undo: unlike every other Operations entry, this rewrites pixel
  bytes to disk -- there's no in-memory original left to restore from,
  unlike a metadata edit. Deliberately not wired into undo_manager.
- New `core/image_resize.py` (pure per-page logic, Pillow-based) and
  `CbzBook.resize_images()` (core/cbz_file.py) -- the one deliberate
  exception to this project's "images are always copied byte-for-byte"
  guarantee, and only ever runs when explicitly asked for, never as a
  side effect of Save.

17 new tests across `test_image_resize.py` and `test_cbz_resize.py`.

## 2026-09-06#03 -- Column visibility now drives the side panel too

A "sanity check" question from the user surfaced three real gaps left
over from the previous pass's "every field is a column" work:

- **Hiding a column now hides that field's edit row in the side panel
  too**, and un-hiding it brings the row straight back --
  `ComicInfoPanel.set_visible_fields()` (new), wired from
  `MainWindow._sync_panel_visible_fields()` on construction and every
  time column visibility changes (header right-click, Settings >
  Add/Remove Columns...). This is epub's own long-standing
  `tag_panel.set_visible_fields()` pattern, ported here for the first
  time -- it was never in `redactor_common`, and still isn't (see
  below); cbzredactor's own version deliberately hides/shows widgets
  rather than rebuilding rows from scratch like epub's does, since this
  panel never needs epub's per-field bulk-edit checkboxes and the
  simpler approach has zero risk of losing an in-progress edit mid-hide.
- **No data loss from hiding a field**: a hidden field still exists in
  the data model and is still written to by a lookup apply, Parse
  Filename, Search/Replace, or Case Conversion -- only the on-screen
  row disappears. `load_metadata()`/`apply_to_metadata()`/
  `bulk_changed_fields()` were never filtered by visibility to begin
  with; the new tests in `test_panel_column_visibility.py` pin this
  down explicitly instead of leaving it merely implied.
- **Every field with real metadata can now be used as a filename
  %placeholder%** in Rename/Export and Parse Filename, not just the
  old curated 7-field subset (Series/Number/Title/Volume/Year/
  Publisher/Writer) -- `FILENAME_PLACEHOLDERS` is now built from the
  same `_FIELD_LABELS` dict the columns and panel already share, so a
  field like Genre or Story Arc can be exported into a filename.
- Direct answer to "is the column/show edit field logic part of
  redactor_common?": **no** -- confirmed by reading epub's actual
  `tag_panel.set_visible_fields()`, which is epub-local and never
  promoted. Not promoted from here either yet: cbzredactor's simpler
  hide-don't-rebuild mechanic and epub's rebuild-and-reorder one solve
  the same problem differently enough that generalizing both into one
  shared implementation isn't a clean fit yet -- deferred until a third
  Redactor app needs this and the actual common shape becomes clearer.

4 new tests in `test_panel_column_visibility.py`.

## 2026-09-06#02 -- v2.1 draft fields, every field as a column, ComicRack/ComicTagger comparison

Prompted by a real ComicRack column-chooser screenshot: most of those
columns turned out to be fields already editable in the side panel but
never exposed as table columns, not a genre-list problem specifically.
Also researched a related open question directly against source rather
than guessing:

- **ComicRack vs. ComicTagger**: confirmed against ComicTagger's own
  `comicapi/tags/comicrack.py` that its comma-separated multi-value
  convention (Genre/Characters/Teams/Locations/StoryArc/credits)
  matches what this app already does. Real differences found: Web is
  space-separated multiple URLs for ComicTagger (harmless here, this
  app doesn't enforce any separator); ScanInformation gets a
  ComicTagger-specific file-hash convention (`sum:{hash}`) this app
  doesn't replicate, just edits as plain text like anything else.
- **Four v2.1 draft fields added** (confirmed against the Anansi
  Project's actual v2.1 draft XSD): Translator, Tags, StoryArcNumber,
  GTIN. Not finalized, but already understood by ComicTagger and
  Kavita, and purely additive -- a v2.0-only reader just ignores what
  it doesn't recognize, same tolerance this app already extends to any
  other unrecognized element.
- **ScanInformation exposed in the form** -- it already round-tripped
  correctly on save, but had no editable field at all until now.
- **Every ComicInfo field is now an available table column** (45 total,
  up from 6), not just Filename/Title/Series/Number/Pages/Status --
  matching ComicRack's own "everything is an optional column"
  philosophy. A brand-new install still only shows the original 6 by
  default (DEFAULT_HIDDEN_COLUMNS); once you've saved any column
  visibility choice at all (including "show everything"), your own
  choice always wins over that default.

2 new tests for the v2.1 fields (round-trip, correct schema-order
placement).

## 2026-09-06#01 -- Undo, Search/Replace, Case Conversion, list management, correct toolbar

Still finishing the walk through redactor_common's full toolkit from
the previous pass -- Search/Replace, Case Conversion, and Undo were
still missing, and the toolbar didn't match the family's actual shape.
Bumped redactor_common pin to 2026-09-06-01 (adds `core/undo.py`,
generalized from epub's original `EpubBook`-specific version).

- **Undo** (Ctrl+Z / toolbar / Operations menu): a bounded 5-deep
  in-memory undo stack covering bulk edit, lookup-apply, Parse
  Filename, Search/Replace, and Case Conversion. Excludes physical
  file operations by design (see redactor_common's own module
  docstring for why).
- **Search/Replace...** and **Case Conversion...** (Operations menu):
  built on `redactor_common.gui.search_replace_dialog`/
  `case_conversion_dialog`, working across the full ComicInfo field
  set (Search/Replace can also target the filename itself, performing
  a real on-disk rename on accept).
- **Remove Files** (Delete), **Refresh List** (F5/Ctrl+R), **Clear
  List** (File menu): list-management actions that were entirely
  missing. Found and fixed a real bug while building `remove_selected`:
  `CbzBook` is a plain `@dataclass` (value-based `__eq__`, therefore
  unhashable) -- an initial set-membership-based removal crashed
  outright with a real book, and would have silently removed multiple
  identical-looking books with a less lucky test case. Fixed to
  exclude by row index instead; regression-tested.
- **Toolbar corrected** to match epubredactor's actual shape: Load
  Files, Load Folder, Save, Apply (bulk edit -- now a shared QAction
  with the Operations menu, dynamic "Apply to N Selected File(s)"
  label, not a button embedded in the panel), Undo, then a Panel
  toggle and table-font zoom control (`redactor_common.gui.
  zoom_toolbar.TableZoomController`) pushed to the far right.

7 new tests cover the unhashable-book fix, clear-list confirmation
(prompts when dirty, skips the prompt when nothing is, respects both
Yes/No), and undo restoring metadata + the dirty flag together.

## 2026-09-05#08 -- Column management, Rename/Parse Filename, Genre/Language lists, cover layout fix

The rest of the shared Redactor-family toolkit this project had
skipped in its initial build -- bumped redactor_common pin to
2026-09-05-05 (adds `manage_list_dialog.py`, promoted from epub):

- **Columns**: drag a header to reorder, right-click for a show/hide
  checklist or "Add/Remove Columns...". Order/visibility/widths all
  persist across restarts, keyed by column name (not index) via
  `redactor_common.core.table_settings`. Right-click a row for "Open
  Containing Folder"/"Copy Path".
- **Rename / Export Files...** (File, F2) and **Parse Filename...**
  (Import, F3): the mp3tag-style `%field%` pattern engine
  (`redactor_common.gui.rename_pattern_dialog`/`parse_filename_dialog`),
  wired to a curated subset of ComicInfo fields (series, number, title,
  volume, year, publisher, writer). Parse Filename's results go through
  the same overwrite-conflict protection as a lookup. Both share one
  pattern history.
- **Genre/Language quick-pick + management**: a "+" button next to the
  Genre and Language (ISO) fields opens a curated default list (new
  `core/comic_genres.py`/`core/comic_languages.py`) plus your own
  custom entries; Settings > Add/Remove Genres.../Add/Remove
  Languages... manages them (hide a default without deleting it,
  restore all hidden defaults, add/remove custom ones) via the newly-
  promoted `ManageListDialog`.
- **Cover layout fixed**: was above the field form in a fixed-height
  box; now below it, in a resizable splitter -- matching epubredactor's
  own "Bulk Edit Tags above, Cover Image below, draggable divider
  between them" convention, which this had inverted for no reason.

All of the above -- table_settings, rename/parse-filename, and the
genre/language management pattern -- were already fully generic pieces
of `redactor_common` (or, for `manage_list_dialog.py`, a genuinely
generic piece of epub that had just never been promoted) that this
project's first build simply hadn't wired up yet.

## 2026-09-05#07 -- Toolbar, multi-select bulk editing, lookup query correction

Four real usability gaps reported by the user in one go:

- **Missing top toolbar**: added one (Load Files / Save / Save All
  Changed) above the table, reusing the same QActions the menus use.
- **Only one file selectable at a time**: the table is now multi-select
  (ctrl/shift-click). Selecting 2+ files switches the metadata panel
  into **bulk edit** mode -- every field starts blank, and only the
  ones you actually fill in get applied to every selected file at once
  via a new "Apply to N Selected Files" button (blank = unchanged, not
  cleared). Save, and both lookup dialogs, now operate on the whole
  selection instead of just one file.
- **GCD lookups failing**: traced to `core/filename_guess.py` not
  handling real-world scene-release filenames at all -- anything with
  trailing metadata like `Batman 001 (2016) (Digital) (Empire).cbz`
  extracted no number whatsoever (the pattern required the number to
  be the literal last thing in the filename), and GCD's search requires
  both series AND number to search at all. Fixed to strip trailing
  bracketed/parenthesized groups before looking for the number.
- **No way to correct a bad guess, and the Comic Vine cover preview
  was tiny**: both fixed at the shared `redactor_common.gui.
  lookup_dialog.LookupDialogBase` level (see that repo's own changelog,
  pinned to tag `2026-09-05-04`) -- a large per-row cover preview
  replaces the old in-table icon, and an editable Series/Number
  correction form lets you fix a wrong guess and re-search just that
  row via "Search This Item", without restarting the whole batch. This
  is what actually makes GCD usable even when the filename guess still
  isn't perfect after the parsing fix above.

## 2026-09-05#06 -- Side panel moved to the left; fixed a stuck collapse toggle

- Moved the metadata side panel (cover thumbnail + ComicInfo.xml form)
  from the right side of the window to the left, with the file table on
  the right -- matches epubredactor's and videoredactor's own layout,
  which this had inverted for no real reason.
- Found and fixed a real bug while re-verifying the panel's collapse
  toggle after the move: it visibly shrank on click but never actually
  reached its target width, so the toggle button got stuck and
  couldn't expand the panel back open. Root cause was in
  `redactor_common.gui.collapsible_splitter.CollapseToggleButton`
  itself (missing `setMinimumWidth()` -- see that repo's own changelog
  for detail) -- fixed there (pinned to tag `2026-09-05-03`) so every
  consuming project's collapse toggle benefits, not just this one.
- Also bumped `PANEL_COLLAPSED_WIDTH` from 32 to 70: the cover
  thumbnail's own 60px minimum width means 32 was never actually
  reachable regardless of the button fix -- see the constant's own
  comment in `gui/main_window.py`.

## 2026-09-05#05 -- Migrate lookups onto redactor_common's shared template

The Comic Vine and GCD lookups had independently arrived at the same
shape epubredactor's own Google Books/Calibre/Open Library lookups
already used -- promoted the shared parts into redactor_common
(pinned to tag `2026-09-05-02`) rather than letting a third/fourth/
fifth copy of the same boilerplate accumulate:

- `core/comicvine_lookup.py` and `core/gcd_lookup.py` now build their
  network calls on `redactor_common.core.lookup_client`'s
  `fetch_json()`/`fetch_bytes()`/`make_default_fetch()` instead of
  each keeping its own copy of the HTTPError/URLError/JSON-decode
  translation (one copy for API calls, a second for cover-image
  downloads). No behavior change -- all existing tests pass unchanged.
- `gui/comicvine_lookup_dialog.py` and `gui/gcd_lookup_dialog.py` are
  now thin `redactor_common.gui.lookup_dialog.LookupDialogBase`
  subclasses supplying only `search_one()` -- the shared table/
  progress-dialog/checkbox/Apply plumbing moved out entirely. Combined
  line count for both dialogs dropped from ~460 to ~195.
- epubredactor's three lookup dialogs are the same shape this was
  generalized from but are NOT migrated -- deliberately scoped to
  cbzredactor only, to avoid regression risk in a repo developed
  elsewhere until this usage proves the abstraction out.

## 2026-09-05#04 -- Warn before a lookup overwrites existing metadata

- Applying any lookup's results (Comic Vine, GCD, and any future
  source -- enforced once in MainWindow._resolve_overwrite_conflicts(),
  not per-dialog) now checks whether it would overwrite a field that
  already has a different, non-blank value. If so, asks once: Overwrite
  All, Keep Existing (fill blanks only), or Cancel -- instead of
  silently clobbering hand-typed or previously-looked-up data.

## 2026-09-05#03 -- Grand Comics Database lookup

- `Import > Look Up via Grand Comics Database...`: same review-then-
  Apply flow as Comic Vine, against comics.org's open API (no API key
  needed). Aggregates credits/genre/characters from an issue's "comic
  story" entries only (covers, text stories, and credits pages are
  real GCD data but not what a ComicInfo.xml field is meant to hold),
  strips GCD's own "(credited)"/"(uncredited)"/translation annotations
  down to bare names, and reads publisher directly from the issue
  response (no second request needed, unlike Comic Vine).
- GCD's search results come back alphabetically, not by relevance --
  confirmed live that searching "Watchmen" #1 buries the real 1986
  series behind dozens of "Before Watchmen: ..." spin-offs purely
  because of sort order. search_gcd() now follows pagination (capped)
  and promotes an exact series-name match to the top when found on any
  page, rather than trusting page 1 alone.
- Refactored the shared "guess series/number from a book's metadata or
  filename" logic out of the Comic Vine dialog into
  core/filename_guess.py so both lookup dialogs (and any future one)
  use the same tested implementation instead of two copies.

## 2026-09-05#02 -- Comic Vine lookup, rebrand, app icon

- Rebranded as "The ƆBZ Redactor" (Ɔ = LATIN CAPITAL LETTER OPEN O, a
  "reversed C" -- same reversed-letter mark as epubredactor's Ǝ).
- Added a real app icon (assets/icon.png master, assets/icon.ico
  multi-resolution) and wired it into the window/taskbar icon and the
  PyInstaller build.
- `Import > Look Up via Comic Vine...`: searches Comic Vine by
  Series + Number (or a filename guess), fetches full issue credits
  and a best-effort publisher name, shows a cover thumbnail for visual
  confirmation only, and applies chosen fields on Apply -- same
  review-before-apply table pattern as epubredactor's lookup dialogs.
  Needs a free API key, entered via Settings > Comic Vine API Key...
  and stored locally.
- Scoped (not yet built): Metron, Grand Comics Database, and MangaDex
  as additional lookup sources -- see README's "Other metadata
  sources" section.

## 2026-09-05#01 -- Initial scaffold

- First working version: load one or more `.cbz` files, view/edit
  ComicInfo.xml fields (identity, story, credits, publication,
  classification, summary/notes/review), and save back into the
  archive without touching the page images.
- Sidebar shows the first page as a cover thumbnail.
- PageCount is always recomputed from the archive's actual image count
  on save; a mismatch against the stored value is flagged in the file
  list before saving.
- `Import > Convert CBR to CBZ` converts RAR-based archives to CBZ
  ahead of editing (requires an external unrar/unar/bsdtar tool on
  PATH -- not bundled yet, see README's "CBR support" section).
- Deferred to a later version: per-page `<Pages>` tagging
  (FrontCover/Story/BackCover/...) -- existing `<Pages>` data is
  preserved untouched on save, just not yet exposed for editing.
