# The ƆBZ Redactor (CBZ Redactor)

CBZ Redactor is a desktop program for Windows and Linux. It shows and edits the details (metadata) in your CBZ comic
files: title, series, number, credits, publisher and more. It can also convert, rename, sort and clean up comic files.

It is one of the Redactor programs. The others are
[EPUB Redactor](https://github.com/Erlbon/epubredactor), [MP3 Redactor](https://github.com/Erlbon/mp3redactor),
[Video Redactor](https://github.com/Erlbon/videoredactor) and
[Folder Redactor](https://github.com/Erlbon/folderredactor).

## Download

Get the [latest release](https://github.com/Erlbon/cbzredactor/releases/latest):

| File | For |
| --- | --- |
| `cbzredactor-setup.exe` | Windows, with an installer |
| `cbzredactor.exe` | Windows, one file that you can start from any folder |
| `cbzredactor-linux-x86_64.tar.gz` | Linux, 64-bit |

[Screenshots](https://erlbon.github.io/cbzredactor/) are on the website. [CHANGELOG.md](CHANGELOG.md) lists what is
new in each release.

**To start it on Linux:**

1. Unpack the file.
2. Run `./cbzredactor/cbzredactor`.

## What it can do

- **Edit** every ComicInfo field of one comic, or of many comics at the same time.
- **Look up** details in Comic Vine, Grand Comics Database, Bedetheque, AniList and MangaUpdates.
- **Convert** CBR, CB7, CBT and comics made into EPUB files to CBZ.
- **Rename** and **move** files by a pattern, such as `%series% %number% - %title%`.
- **Repair** wrong details, clean up archive contents, remove credit pages and find duplicates.
- **Resize** page images that are too large.
- **Redact**: do many of these jobs in one run, with one button.
- **Check a collection** for files in the wrong folder and for missing details.
- Do the same work from the [command line](#command-line).

## What you need

- Windows, or 64-bit desktop Linux with glibc 2.35 or newer: Ubuntu 22.04, Debian 12, Fedora 36, Mint 21, or later.
- For CBR files: a program that can read RAR files. See
  [Convert other formats to CBZ](#convert-other-formats-to-cbz).
- For Comic Vine: a free API key. See [Look up details](#look-up-details).

You do not need to install Python or Qt.

## Before you start: your files

> [!WARNING]
> Make a backup of your comics before you use the program on them. The program changes your files in place, and some
> changes have no way back.

The way back depends on what you do:

| What you do | What happens to the file | The way back |
| --- | --- | --- |
| **Save**, **Save All** | The new details replace the old ones in the same file. The pages stay the same. | No copy is made. See [Undo and History](#undo-and-history). |
| **Look Up** | The program saves the found details at once. | The same as **Save**. |
| **Redact** | The changed file replaces the original. | The original goes to the Recycle Bin (Trash on Linux). |
| **Clean Up Archive Contents**, **Remove Credit Pages** | The changed file replaces the original. | The original goes to the Recycle Bin. |
| **Resize Images**, in place | The smaller pages replace the original pages. | The original goes to the Recycle Bin, unless you turn that off. |
| **Convert to CBZ** | The program makes a new CBZ file. | You choose what happens to the original. The default keeps it. |
| **Rename**, **Move** | The file gets a new name or a new folder. | **File > Undo Last Rename**. |
| **Delete Files**, **Find Duplicates** | The file leaves its folder. | The file goes to the Recycle Bin. |

Some network drives and removable drives have no Recycle Bin that the program can trust. Then the program keeps the
original file and tells you.

## Open and edit comics

1. Press **Open Files** or **Open Folder**.
2. Select one or more comics in the list.
3. Change the fields in the panel at the side.
4. Press **Save All**.

> [!WARNING]
> Check your changes before you save. **Save All** replaces the old details in each file, and the program makes no copy.
> The way back is **Undo** and a new save, or **History** if you turned it on before.

A CBZ file is a ZIP file with one picture for each page. The details are in a file named `ComicInfo.xml` inside it.
If a comic has no such file, the program makes one when you save.

- **Save** never changes a page picture. It copies each page byte for byte.
- **Save As…** writes a new file and does not change the comic that you opened.
- The program counts the pages again at each save. You cannot edit the page count.
- To save only the files that you selected, right-click and choose **Save Selected**.
- **File > Preview…** shows the pages of one comic. It changes nothing.
- With one comic selected, the panel also shows its first page as the cover.
- **Include Subfolders** makes **Open Folder** and **Refresh List** look in subfolders too.

The program can edit all the fields of ComicInfo 2.0. It can also edit Translator, Tags, StoryArcNumber and GTIN from
the 2.1 draft. It cannot edit the type of each page (cover, story and so on), but it keeps that information.

### Edit many comics at the same time

1. Select the comics.
2. Fill in only the fields that you want to change.
3. Press **Apply** (Ctrl+Enter).
4. Press **Save All**.

- A field that you leave empty does not change.
- If you select other files before you press **Apply**, the program applies what you typed to the first files.
- With nothing selected, **Apply** changes every file in the list. If there are more than 10, the program
  asks first.

### Review changes

If a change replaces a value that is already there, the program shows the old and the new value side by side.

- A field that was empty starts with a tick.
- A field that has a value starts without a tick. Tick it to replace the value.

This review comes with **Apply**, **Parse Filename…** and **Read Filename Tags**. It does not come with a lookup, unless
you ask for it. See [Look up details](#look-up-details).

### Edit text in many files

- **Edit > Search and Replace…** (Ctrl+H) finds and replaces text in a field, or in the file names.
- **Edit > Change Case…** changes between capital and small letters.
- **Edit > Auto-Number…** gives the comics numbers in order.
- **Metadata > Number Issues…** numbers the selected comics from a start number, in the order of the list.

The first three show the result before you accept it. You can undo a change to a field, and you must save it.

> [!WARNING]
> Check the preview before you replace text in file names. The program renames the files at once. The way back is
> **File > Undo Last Rename**.

The **+** button beside **Genre** and **Language** opens a list to choose from. Change these lists in **Tools >
Genres…** and **Tools > Languages…**.

### Undo and History

**Edit > Undo** (Ctrl+Z) reverses the last change to the details, up to 50 changes back. If you saved the change, press
**Save All** again after **Undo**.

**Undo** does not reverse a save, a file name change, a resize, a conversion or **Redact**. The Undo list is cleared
when you use **Redact**, **Refresh List**, **Remove from List**, **Clear List** or **Delete Files**.

**History** keeps the old details, also after you close the program. It is off until you turn it on:

1. Open **Tools > Preferences… > History**.
2. Tick **Keep a history of tag changes**.

Then **Tools > History…** lists each change to the details, with the newest first.

> [!WARNING]
> Check the old values before you press **Restore Old Values...**. The program writes them to the file at once. This
> change also goes in the history, so you can reverse it in the same way.

- The history keeps changes from **Save**, **Save As** over a file, **Redact**, **Restore Old Values...** and the command line.
- It keeps text only. It does not keep page pictures.
- It keeps the newest 50,000 changes, and none older than 90 days.
- If you rename, move or convert a file, its history goes with it.
- It is in the file `cbzredactor_journal.jsonl`, in the same folder as the settings.
- **Delete History…**, on the same page, asks first and then sends that file to the Recycle Bin.

## Look up details

Select the comics and choose a source in **Metadata > Look Up**:

| Source | Best for | What it needs |
| --- | --- | --- |
| **Comic Vine…** | Most comics in English | A free API key |
| **Grand Comics Database…** | Old, rare and international comics | Series and number. An account is optional. |
| **GCD Local Database…** | The same data, fast and offline | A copy of the database that you download |
| **ComicRack Library…** | Comics that you tagged in ComicRack | Your ComicRack library file |
| **Bedetheque…** | Comics in French (bande dessinée) | Series and number |
| **Manga (AniList + MangaUpdates)…** | Manga series | Nothing |

> [!WARNING]
> Tick **Review changes before applying** in the lookup window if your files already have details. Without it, the found
> details replace the old ones and the program saves the files at once. No copy is made. The way back is **Undo** and
> a new save, or **History** if you turned it on before.

To stop the save after a lookup, clear **Save the files right after a lookup applies metadata** in **Tools >
Preferences… > Lookups**.

The program reads the series and the number from the file name if the fields are empty. If it reads them wrongly,
correct them in the lookup window and search again.

### Comic Vine

1. Get a free key from [Comic Vine](https://comicvine.gamespot.com/api/).
2. Enter it in **Tools > API Keys…**.
3. Select the comics.
4. Choose **Metadata > Look Up > Comic Vine…**.
5. Choose the series. The program shows your cover beside the cover from Comic Vine.
6. Choose the issue, and press the green **▶** button to use it.

The other buttons:

| Button | What it does |
| --- | --- |
| **◀◀** | Go back. |
| **▶▶** | Go to the next file and use nothing for this one. |
| **▶\|** | Use this issue, and do the same for the next files in the series. It stops at a file that does not fit. |
| **■** | Stop, and keep what you used until now. |
| **✕** | Close, and use nothing. |
| **Use Series Only** | Copy only the details of the series, for an issue that Comic Vine does not have yet. |

**Cover Match** tells you how much the two covers look alike.

### The other sources

- All of them show your cover beside the found cover, if the source has covers. The two local databases have none.
- **Other Matches Found** lists the other answers.
- Correct the series or the number, and press **Search This Item**, to search again for that file only.
- **Grand Comics Database…** has a limit for each hour. A free GCD account in **Tools > API Keys…** raises the limit.
- If the limit is reached, the program stops and tells you.
- For a common series name, check the answer with care. The database can have many series with the same name.
- Data for manga comes from [AniList](https://anilist.co) and [MangaUpdates](https://www.mangaupdates.com).
- **Manga** finds the series, not one volume. All the volumes of a series get the same details, and keep their number.
- The program shows a found cover only to help you choose. It never puts the cover in your file.

**To use GCD offline:**

1. Open **Tools > GCD Local Database…**.
2. Follow the steps in that window to download the database (about 2 GB, 7 GB unpacked).
3. Choose the `.db` file.

The program never changes this database file.

**To use your ComicRack library:**

1. Open **Tools > ComicRack Library Database…**.
2. Press **Build from ComicRack Library...**.
3. Choose `ComicDb.xml` from ComicRack.

The program makes its own database from that file. It leaves out file paths and reading history. If a comic is in the
library more than once, it uses the copy with the most details.

### Details from the file name

- **Metadata > Parse Filename…** (Ctrl+I) reads the details from a file name with a pattern that you choose.
- **Metadata > Read Filename Tags** needs no pattern. It reads the series, number, count, volume, title and year.

**Read Filename Tags** also sorts the text in brackets:

| Text in the name | Goes to |
| --- | --- |
| Scan groups and sources, such as `Digital` or `c2c` | **ScanInformation** |
| Editions, such as `TPB` or `One Shot` | **Format** |
| Notes about missing pages, such as `missing ifc` | **Notes** |
| A year before the number, as in `Batman (2016) 045` | **Volume** (the year that the series started) |

At the end, the program lists the text that it does not know. It does not guess.

## Redact: many jobs in one run

**Redact** works through a list of steps, the recipe. By default it converts files to CBZ, cleans up the archives and
fills empty fields. It also repairs wrong details and tags low-resolution scans.

> [!WARNING]
> Select only the files that you want to change before you press **Redact**. It starts at once, without a question, and
> saves each file in place. The original goes to the Recycle Bin. **Undo** cannot reverse it: restore the original from
> the Recycle Bin.

1. Save your changes. **Redact** skips a file that has changes that you did not save.
2. Select the comics. With nothing selected, the program asks if you want to redact all the files.
3. Press **Redact** (Ctrl+Shift+E).
4. Read the report.

The program does not use a guess that it is less than 90% sure of. It lists the guess under **Needs review**. If the
Recycle Bin does not take an original, the program keeps the original beside the new file. The report tells you.

**Edit > Edit Redact Recipe…** turns steps on and off, and changes their order. These steps are off until you turn
them on:

- Remove known credit pages
- Resize oversized page images
- Fill empty fields from AniList and MangaUpdates (manga)
- Rename by pattern
- Move into folders

The clean-up step does not give the pages new names, unless you turn on that option in the recipe.

If a step renames or moves a file, **File > Undo Last Rename** reverses the new name or folder.

## Rename, export and move files

**File > Rename / Export / Move…** (Ctrl+E) makes the file names from the details. A pattern such as
`%series% %number% - %title%` tells it what to write. You can use every ComicInfo field.

> [!WARNING]
> Check the preview before you press **Apply**. The program renames or moves the files at once. If a
> name is taken, the new name gets a number. The way back is **File > Undo Last Rename**.

1. Select the comics.
2. Press Ctrl+E.
3. Type the pattern, or choose an old one.
4. Choose what to do under **Action**: rename in place, export copies, or move into folders.
5. Check the preview.
6. Press **Apply**.

- To make folders, use `/` in the pattern: `%publisher%/%series%/%series% %number%`.
- **Save as Macro…** keeps your choices in one of five slots. Press Ctrl+Shift+1 to Ctrl+Shift+5 to run a slot.
- To rename one file by hand, press F2 or double-click its name.
- **File > Move to Folder…** (Ctrl+Shift+M) moves the selected files to one folder. It skips a name that is already there.
- If you move a file to another drive, the program copies and checks it. Then the original goes to the Recycle Bin.

## Convert other formats to CBZ

The program edits only CBZ files. It shows CBR, CB7, CBT and EPUB comics in the list, but you must convert them before
you can edit them. The program reads the real format from the file, not from its name.

> [!WARNING]
> Choose what happens to your originals before you convert. Open **Tools > Preferences… > Conversion**. The default keeps
> them where they are. You can also send them to the Recycle Bin, or move them to a quarantine folder with an undo log.
> **Redact** always sends the original to the Recycle Bin.

1. Select the files that say **Needs conversion**.
2. Choose **Repair > Convert to CBZ…**.

- The program checks each new CBZ before it touches the original. It counts the pages and tests the archive.
- It never replaces a CBZ file that is already there.
- If a conversion fails, the original stays.
- If a `.cbz` file is not a ZIP file inside, the program first gives it its real extension. Then it converts it.
- An EPUB file converts only if at least 9 of 10 pages are pictures. For other books, use EPUB Redactor.

**Tools > Preferences… > Conversion** also has these choices:

| Setting | Choices |
| --- | --- |
| **When a file needs converting** | **Ask me**, **Convert automatically**, or **Never convert** (the default: only list the file) |
| **What happens to the original after a verified conversion** | Move it to a quarantine folder, send it to the Recycle Bin, or keep it (the default) |
| **Leave files modified in the last** | Do not convert new files when you open them. |
| **Dry run first** | List what the conversion does, and change nothing. |
| **Resize pages while converting** | **Ask once per batch** (the default), **Always resize**, or **Never resize** |

If you resize during a conversion, the new file has smaller pages. The old size is only in the original.

What each format needs:

- **CBR**: a program that can read RAR files, such as `unrar`, `unar`, `bsdtar` or `7z`. The folder of that program must
  be in your `PATH`. [WinRAR](https://www.win-rar.com/) and [7-Zip](https://www.7-zip.org/) are two such programs.
- **CB7**, **CBT** and **EPUB**: nothing more.

## Repair comics

Select the comics first. With nothing selected, these commands work on all the files in the list.

### Validate and fix the details

**Repair > Validate and Fix…** finds problems in the details, and shows a repair for each one:

- a wrong page count
- a date that is not possible
- file name text in the series or the title
- a number such as `#007` or `[nn]`
- a language code such as `en-US`
- extra spaces
- **Black & White** or **Manga** not set, although the tags say so

Clear the tick for each repair that you do not want. The repairs are normal changes: you can undo them, and you must
save them.

### Clean up archive contents

**Repair > Clean Up Archive Contents…** tidies the names inside each comic. It has three choices, all on:

- give the pages plain numbers, in reading order: `001`, `002` and so on
- take the pages out of folders
- remove files that are not pages, such as `Thumbs.db`, `.nfo` and `.url`

> [!WARNING]
> Check the list before you press **Clean Up**. The program writes each file again, and sends the original to the
> Recycle Bin. **Undo** cannot reverse it: restore the original from the Recycle Bin.

The pages and their order stay the same. The program puts pages in number order: 2 comes before 10.

### Remove credit pages

Some scans have a page with the name of the scan group. The program can learn such a page and find it in other files.

> [!WARNING]
> Look at each picture before you remove a page. The program removes the page from the file and sends the original to the
> Recycle Bin. **Undo** cannot reverse it: restore the original from the Recycle Bin.

1. Right-click one comic and choose **Credit Pages…**. The program shows its first 2 and last 4 pages.
2. Tick the credit page.
3. Press **Remove Ticked Pages**. The program remembers the page.
4. Look at the **Credit Pages** column. It marks each file in the list that has a page that you removed before.
5. Choose **Repair > Remove Credit Pages…** to remove the page from those files.

The program compares the pictures, so it also finds a page that has another size. It does not remember empty pages. To make it forget a page, open
**Tools > Known Credit Pages…**.

### Resize page images

**Repair > Resize Images…** makes large pages smaller. It never makes a page larger.

> [!WARNING]
> Choose **Export** if you want to keep the original pages. In place, the smaller pages replace the originals. **Undo**
> cannot reverse it. If you clear **Send the original to the Recycle Bin**, you cannot get the original pages back.

- The default width is 1440 pixels. You can also choose 1280, 1920, 2560 or your own width.
- A double page can have twice that width.
- You can set a maximum height, the quality, and JPEG or WebP as the new format.
- **Only files marked Oversized** leaves out the other files.
- A page that is small enough stays the same, unless you choose a new format.

The **Size** column shows the usual page width of each comic:

| Colour | Page width |
| --- | --- |
| Yellow | Low: less than 1000 pixels |
| Green | Good: 1000 to 1599 pixels |
| Orange | Large: 1600 pixels or more |

**Repair > Tag Low-Res Scans** adds the tag `Low-res scan` to the yellow comics, so that you can find them later. Run it
again to remove the tag from comics that are no longer yellow. Save the files to keep the change.

### Find duplicates

**Repair > Find Duplicates…** finds the same comic more than once in the list, also with another size or format. It
suggests which copy to keep: the one with the largest pages, then the most pages, then the most details.

> [!WARNING]
> Compare the covers before you accept. Each file with a tick at **Remove** goes to the Recycle Bin. Restore it from
> there if you change your mind.

A collected edition with the same cover as issue 1 is not a duplicate. A copy with a variant cover is, and the program
says so.

## Remove files from the list, or delete them

- **File > Remove from List** and **File > Clear List** change only the list. The files stay on the disk.
- **View > Refresh List** (F5) reads the files and folders again. Changes that you did not save are lost. It asks first.
- **File > Delete Files (Recycle Bin)…** (Shift+Del) sends the selected files to the Recycle Bin. It asks first.
- The Delete key asks if you want **Remove from List** or **Delete Files (Recycle Bin)**.

> [!WARNING]
> Check your selection before you delete. If you choose **Delete Files (Recycle Bin)** after the Delete key, there is no
> second question. Restore a file from the Recycle Bin to get it back.

The program does not delete a file that has changes that you did not save.

## Check a whole collection

The program can make a list of all the comics in a folder, and report what is wrong. It does not watch the folder.

> [!WARNING]
> Choose **Don't fingerprint covers** or **Fingerprint covers (kept in the scan file)** if you do not want your comics
> to change. The third choice writes a cover fingerprint into each CBZ file. No copy is made and you cannot undo it.

1. Choose **Tools > Collection > Scan Collection Folder…**.
2. Choose the folder of your collection.
3. Choose what to do with the covers.
4. Choose **Tools > Collection > Collection Report…**.

A new scan reads only the files that changed. If you stop a scan, the next one continues from there. The list is in
`collection_scan.zip`, in the same folder as the settings. The CSV file in it opens in Excel. You can scan on one
computer and copy the ZIP file to another.

The report changes no files. It has these pages:

| Page | What it lists |
| --- | --- |
| **Moves** | Files that are not in the folder of their series |
| **Split series** | One series in more than one folder |
| **File names** | Names that do not follow the pattern of their folder |
| **Duplicates** | The same comic more than once |
| **Name vs ComicInfo** | A file name and details that do not agree |
| **Formats & missing** | Wrong formats, missing details or pages, and paths longer than 260 characters |

The column **Fix with** names the command that repairs each problem. **Save List...** writes the report to a CSV file.

**Tools > Collection > Compare Library with GCD…** compares your ComicRack library with your GCD database. It saves a
list of what is missing in GCD. It needs both [local databases](#the-other-sources).

## The list and the window

- Click a column header to sort. Click again to reverse the order.
- Drag a header to move a column. Right-click a header to hide or show columns, or use **Tools > Columns…**.
- Every ComicInfo field can be a column. If you hide a column, the panel hides that field too.
- Drag the line above the cover to make the cover larger or smaller.
- **Ext** shows the real format when the name is wrong: `CBR → ZIP` is a ZIP file with the name `.cbr`.
- A yellow-brown row has changes that you did not save, or a wrong page count. The program could not read a red row.

**View > Command Palette…** (Ctrl+K) finds every command by its name.

| Shortcut | Command |
| --- | --- |
| Ctrl+O | Open Files… |
| Ctrl+Shift+O | Open Folder… |
| Ctrl+Shift+P | Preview… |
| Ctrl+S or Ctrl+Shift+A | Save All |
| Ctrl+Shift+S | Save As… |
| F2 | Rename File… |
| Ctrl+E | Rename / Export / Move… |
| Ctrl+Shift+M | Move to Folder… |
| Ctrl+Shift+1 to Ctrl+Shift+5 | Rename / Export / Move Macros |
| Shift+Del | Delete Files (Recycle Bin)… |
| Ctrl+Z, Ctrl+Y | Undo, Redo |
| Ctrl+Enter | Apply to Selected |
| Ctrl+Shift+E | Redact |
| Ctrl+H | Search and Replace… |
| Ctrl++, Ctrl+-, Ctrl+0 | Zoom In, Zoom Out, Reset Zoom |
| F5 or Ctrl+R | Refresh List |
| Ctrl+K | Command Palette… |
| Ctrl+I | Parse Filename… |
| Ctrl+, | Preferences… |

### Settings

- On Windows the settings are in `cbzredactor_settings.ini`, in the same folder as the program.
- On Linux they are in `~/.config/cbzredactor/`.
- **File > Export Settings…** and **File > Import Settings…** copy the settings to another computer.
- **Help > Check for Updates…** looks for a new release. On Linux it opens the download page.

## Command line

The program is also a command-line tool. Start it with one of the commands below, and it does the work without a
window. Without a command, or with only a file or a folder, it opens the window.

```
cbzredactor info     PATH...  [--fields LIST | --all]
cbzredactor set      PATH...  -s FIELD=VALUE ... [--clear FIELD ...] [-n]
cbzredactor convert  PATH...  [--resize] [--trash-original] [-n]
cbzredactor rename   PATH...  [-p PATTERN] [--zero-pad N] [--ascii] [-n]
cbzredactor move     PATH...  -p PATTERN [--root FOLDER] [--copy] [--zero-pad N] [--ascii] [-n]
cbzredactor redact   [PATH...] [-n] [--recipe FILE] [--enable STEP] [--disable STEP] [--threshold N]
                              [--trash-dir FOLDER] [--list-steps]
```

> [!WARNING]
> Run each command with `--dry-run` first. The commands change files at once and ask no questions. The command line has
> no Undo, and **Undo Last Rename** does not know its changes.

The command line never replaces another file. It uses the same settings, recipe and API keys as the window. It has no
other functions of the window than these commands. If **History** is on, it records the changes from `set` and `redact`.

`cbzredactor --help` lists the commands. `cbzredactor COMMAND --help` lists the options of one command.

### Options every command has

| Option | Meaning |
| --- | --- |
| `PATH...` | One or more comic files, folders or wildcards (`D:\Comics\Saga*.cbz`). |
| `-R`, `--no-recurse` | Look only at the files directly in the folder, not in its subfolders. |
| `--json` | Print one JSON document instead of text. See [JSON output](#json-output). |
| `-q`, `--quiet` | Show no progress and no warnings. Errors are still shown. |
| `-o FILE`, `--output FILE` | Write the result to FILE. This is the most reliable way for a script to read a result. |
| `-n`, `--dry-run` | Show what the command does, and change nothing. `info` does not have this option. |
| `-h`, `--help` | Show the help for the program or for one command. |
| `--version` | Show the version. Use it without a command. |

How the program reads `PATH`:

- In a folder it looks for `.cbz`, `.cbr`, `.cb7`, `.cbt` and `.epub` files, also in subfolders.
- It does not follow a subfolder that is a link or a junction.
- It always uses a file that you name.
- A wildcard finds only files with these extensions.
- It reads `[` and `]` in a name as normal characters.
- It reports a path that matches nothing. If no path matches, it stops with exit code 2.

Progress lines such as `[3/20] name.cbz` go to stderr. Results go to stdout.

### info

`cbzredactor info PATH... [--fields LIST | --all]`

Shows the real format of each comic (`zip`, `rar` and so on), the number of pages, the status and the fields. It
changes nothing.

| Option | Meaning |
| --- | --- |
| `--fields LIST` | The fields to show, with commas: `--fields series,number,year`. Default: `series, number, title, year, publisher`. |
| `--all` | Show every field that has a value. |

The status is `ok`, `needs conversion`, or the reason why the program cannot read the file. The exit code is 1 if it
cannot read a file. A file that needs conversion is not a failure.

### set

`cbzredactor set PATH... -s FIELD=VALUE [-s ...] [--clear FIELD ...] [-n]`

Sets or clears fields and saves each comic in place.

> [!WARNING]
> Check the new values with `--dry-run` first. `set` replaces the old details in the file and makes no copy. The only
> way back is **History**, if you turned it on before.

| Option | Meaning |
| --- | --- |
| `-s FIELD=VALUE`, `--set FIELD=VALUE` | Set a field. Repeat it for more fields. An empty `VALUE` clears the field. |
| `--clear FIELD` | Clear a field. Repeat it for more fields. |
| `-n`, `--dry-run` | Show the old and the new value of each field, and save nothing. |

You can set these fields: Title, Series, Number, Count, Volume, AlternateSeries,
AlternateNumber, AlternateCount, Summary, Notes, Year, Month, Day, Writer, Penciller, Inker, Colorist, Letterer,
CoverArtist, Editor, Translator, Publisher, Imprint, Genre, Tags, Web, LanguageISO, Format, BlackAndWhite, Manga,
Characters, Teams, Locations, ScanInformation, StoryArc, StoryArcNumber, SeriesGroup, AgeRating, CommunityRating,
MainCharacterOrTeam, Review, GTIN.

- Capital letters are not important. You can also write `cover_artist`, `cover-artist` or `"cover artist"`.
- You cannot set PageCount. The program counts the pages.
- If you give a field to both `-s` and `--clear`, the program clears it.

The program checks all the values before it changes a file. A wrong value stops the command with exit code 2:

- Count, Volume, AlternateCount, Year, Month and Day must be whole numbers. Month is 1 to 12, and Day is 1 to 31.
- `007` becomes `7` in these fields.
- CommunityRating must be a number from 0 to 5.
- BlackAndWhite, Manga and AgeRating must be a value from the ComicInfo standard.
- Only Summary, Notes and Review can hold line breaks and tabs. No field can hold other control characters.

The result for each file is `changed`, `unchanged`, `planned` (dry run), `skipped` or `failed`. The program skips a
file that needs conversion. `rename` and `move` skip it too.

### convert

`cbzredactor convert PATH... [--resize] [--trash-original] [-n]`

Converts CBR, CB7, CBT and EPUB comics to CBZ files in the same folder. It also converts a `.cbz` file that is another
format inside.

> [!WARNING]
> Do not use `--resize` and `--trash-original` together if you want to keep the full page size. The large pages are then
> only in the Recycle Bin. Without `--trash-original` the original stays where it is.

| Option | Meaning |
| --- | --- |
| `--resize` | Make the pages smaller too, with the settings in **Tools > Preferences… > Resize defaults**. |
| `--trash-original` | Send the original to the Recycle Bin when the new file is ready. If that fails, the original stays and a warning tells you. |
| `-n`, `--dry-run` | Show which files the command converts, and change nothing. |

- If the CBZ file is already there, the result is `skipped` and nothing changes.
- If two files in one run have the same new name, the program skips the second file.
- A file that is already a real CBZ is `skipped`.
- A `.cbz` file that is damaged or is not a comic is `failed`.
- If a `.cbz` file is another format inside, the original gets its real extension.

Results: `converted`, `skipped`, `planned`, `failed`.

### rename

`cbzredactor rename PATH... [-p PATTERN] [--zero-pad N] [--ascii] [-n]`

Gives each comic a new name from its fields, in the same folder.

> [!WARNING]
> Check the new names with `--dry-run` first. The command line has no Undo for a rename.

| Option | Meaning |
| --- | --- |
| `-p PATTERN`, `--pattern PATTERN` | The new name without the extension. Default: `%series% %number% - %title%`. Put quotes around it. |
| `--zero-pad N` | Write the number with N digits: `--zero-pad 3` gives `001`. `0` turns it off. Default: the choice in the Rename window. |
| `--ascii` | Use only ASCII letters: é becomes e, and æ becomes ae. Other symbols are left out. The choice in the Rename window also turns it on. |
| `-n`, `--dry-run` | Show the new names, and rename nothing. |

- The tokens are the field names in small letters: `%series%`, `%number%`, `%title%`, `%year%`, `%writer%` and so on.
- The month always has two digits.
- If a name is taken, the new name gets `(2)`, `(3)` and so on.
- A file that already has the name is `unchanged`. A change of only capital letters is a rename.
- If all the fields in the pattern are empty, the file is `skipped`.
- A token that does not exist, such as `%tittle%`, stops the command with exit code 2.
- The pattern cannot contain `/` or `\`. Use `move` to make folders.
- In a batch file, write `%%` for each `%`: `-p "%%series%% %%number%%"`.

### move

`cbzredactor move PATH... -p PATTERN [--root FOLDER] [--copy] [--zero-pad N] [--ascii] [-n]`

Moves or copies each comic into folders in your library folder. Use `/` in the pattern to make subfolders:
`"%publisher%/%series%/%series% %number%"`.

> [!WARNING]
> Check the new folders with `--dry-run` first. The command line has no Undo for a move. Between two drives, the program
> copies and checks the file, and then sends the original to the Recycle Bin.

| Option | Meaning |
| --- | --- |
| `-p PATTERN`, `--pattern PATTERN` | You must give this option. The path in the library folder, with `%field%` tokens. |
| `--root FOLDER` | The library folder. It must exist. Default: the one from the Rename window. |
| `--copy` | Copy the files, and leave the originals where they are. |
| `--zero-pad N`, `--ascii` | The same as for `rename`. |
| `-n`, `--dry-run` | Show where each file goes, and change nothing. |

The program makes folders that do not exist. A name that is taken gets `(2)`. It refuses a path that is too long or
outside the library folder. If the pattern gives no name for a file, that file is `skipped`.

### redact

`cbzredactor redact [PATH...] [-n] [--recipe FILE] [--enable STEP] [--disable STEP] [--threshold N] [--trash-dir FOLDER] [--list-steps]`

Does the same work as **Redact** in the window. See [Redact](#redact-many-jobs-in-one-run).

> [!WARNING]
> Run `redact` with `--dry-run` first. It saves each file in place. The original goes to the Recycle Bin, or to the
> folder in `--trash-dir`. The command line has no Undo: restore the original from there.

| Option | Meaning |
| --- | --- |
| `-n`, `--dry-run` | Show what the command does, and write nothing. It leaves out four steps: see below. |
| `--recipe FILE` | Use the recipe in this JSON file. Default: the recipe from the window. |
| `--enable STEP` | Turn a step on for this run. Repeat it for more steps. |
| `--disable STEP` | Turn a step off for this run. Repeat it for more steps. |
| `--threshold N` | How sure the program must be before it uses a guess: `0.9`, `90` or `90%`. It refuses a number between 1 and 5. |
| `--trash-dir FOLDER` | Move the originals to this folder, not to the Recycle Bin. |
| `--list-steps` | Show the steps and if they are on, then stop. It needs no `PATH`. |

Steps: `convert_to_cbz`, `clean_contents`, `remove_credit_pages`, `resize_images`, `path_tags`, `filename_tags`,
`lookup`, `manga_lookup`, `validate_fix`, `tag_low_res`, `rename`, `move_into_folders`.

- These steps are off by default: `remove_credit_pages`, `resize_images`, `manga_lookup`, `rename` and `move_into_folders`.
- A dry run leaves out `convert_to_cbz`, `clean_contents`, `remove_credit_pages` and `resize_images`. The report says so.
- A dry run still asks the online databases.
- The program uses the environment variable `COMICVINE_API_KEY` as the Comic Vine key. If it is not set, it uses the saved key.
- `manga_lookup` needs no key. Its option `only_manga` in the recipe limits it to comics with Manga set to Yes.
- The program lists guesses below the threshold under "needs review" and does not use them. They are not failures.

### JSON output

`--json` prints one document: `{"results": [...], <summary fields>, "warnings": [...], "errors": [...]}`. It contains
only ASCII characters. Other characters are `\uXXXX`, which every JSON reader understands.

If a command stops with an error, the document is still complete. It holds the results until then, and an `error` entry.

| Command | Each entry in `results` | Summary fields |
| --- | --- | --- |
| `info` | `path`, `format`, `pages`, `status`, `has_comicinfo`, `fields` (name to value) | `files`, `failed` |
| `set` | `path`, `status`, `changes` (field to `{old, new}`), `message` | `files`, `failed`, `dry_run` |
| `convert` | `path`, `status`, `new_path`, `message` | `files`, `failed`, `dry_run` |
| `rename` | `path`, `status`, `new_path`, `message` | `files`, `failed`, `dry_run`, `pattern` |
| `move` | `path`, `status`, `new_path`, `message` | `files`, `failed`, `dry_run`, `root` |
| `redact` | `file`, `path`, `status`, `applied`, `needs_review` (step, value, confidence, reason), `failures`, `notes`, `skipped`, `not_saved` | `files`, `failed`, `needs_review`, `cancelled`, `confidence_threshold`, `run_notes`, `dry_run` |
| `redact --list-steps` | `step`, `label`, `enabled` | `confidence_threshold` |

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done. Skipped and unchanged files are not failures. |
| 1 | The command ran, but some files failed. |
| 2 | A wrong option, an unknown field or step, or no files found. The reason is on stderr. |
| 70 | An error in the program (a bug). The details are on stderr. |
| 130 | You stopped it with Ctrl+C. |

### Scripts and scheduled tasks on Windows

`cbzredactor.exe` is a program with a window, and Windows does not wait for such a program in a terminal. In a script,
do these three things:

1. Write the result to a file with `--output`.
2. Wait for the program to stop.
3. Read the exit code.

> [!WARNING]
> Change the folders in these examples to your own before you run them. The `redact` and `convert` lines change files:
> the originals go to `D:\Trash` and to the Recycle Bin.

```
:: Batch file: cmd waits for the program, and %errorlevel% is the exit code
cbzredactor.exe info "D:\Comics" --json --output "%TEMP%\comics.json"
if errorlevel 1 echo some files failed

:: Command prompt: start /wait waits and keeps the exit code
start /wait cbzredactor.exe redact "D:\Incoming" --quiet --trash-dir "D:\Trash"

# PowerShell: wait with Start-Process, then read .ExitCode
$p = Start-Process cbzredactor.exe -ArgumentList 'info','D:\Comics','--json','-o','C:\Temp\comics.json' -Wait -PassThru
$p.ExitCode
(Get-Content C:\Temp\comics.json -Raw | ConvertFrom-Json).results | Where-Object status -ne 'ok'

# PowerShell: Out-Null also waits
cbzredactor.exe convert "D:\Incoming" --trash-original | Out-Null; $LASTEXITCODE
```

Task Scheduler waits for the program and records its exit code. On Linux you do not need any of this.

### Examples

The lines with `-n` change nothing. The other `set`, `convert` and `redact` lines change files.

```
cbzredactor info "D:\Comics\Saga" --all                          show what is in a folder
cbzredactor set "D:\Comics\Saga" -s Publisher="Image Comics" -n  preview a change; run it again without -n
cbzredactor set book.cbz --clear Notes --clear Review            clear two fields
cbzredactor convert "D:\Incoming" --resize --trash-original      convert, make pages smaller, recycle originals
cbzredactor rename "D:\Comics\Saga" -p "%series% %number% (%year%)" --zero-pad 3 -n
cbzredactor move "D:\Incoming" -p "%publisher%/%series%/%series% %number%" --root "D:\Library" -n
cbzredactor redact "D:\Incoming" --disable lookup --disable move_into_folders --trash-dir "D:\Trash"
cbzredactor redact --list-steps --json
```

## Help and contact

Questions, bugs and ideas: [open an issue](https://github.com/Erlbon/cbzredactor/issues).

- [CREDITS.md](CREDITS.md) lists the programs and databases that CBZ Redactor uses.
- [docs/DEVELOPING.md](docs/DEVELOPING.md) tells you how to run it from source, build it and test it.
- The [Anansi Project](https://anansi-project.github.io/docs/comicinfo/intro) describes the ComicInfo format.

## Licence

CBZ Redactor is free software under the [GNU General Public License, version 3 or later](LICENSE).
