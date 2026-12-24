# The ƆBZ Redactor (CBZ Redactor)

CBZ Redactor is a desktop program for Windows and Linux. It shows and edits the details in your CBZ comic files: title,
series, number, credits, publisher and more. It keeps them in the file `ComicInfo.xml` inside each comic
([about this format](https://anansi-project.github.io/docs/comicinfo/intro)).

It is one of the Redactor programs, with EPUB Redactor, MP3 Redactor, Video Redactor and Folder Redactor.

## Your files

> **Warning:** Make a backup of your comics before you use the program on them. It changes your files in place, and some
> changes have no way back.

- **Save All** replaces the old details in the file. It makes no copy. The pages stay the same.
- **Look Up** saves the found details at once. You can turn this off in **Tools > Preferences… > Lookups**.
- **Redact** starts at once and saves each file in place. The original goes to the Recycle Bin (Trash on Linux).
- **Resize Images** in place replaces the pages. The original goes to the Recycle Bin, unless you turn that off.
- **Rename** and **Move** work at once. **File > Undo Last Rename** reverses them.

**Edit > Undo** reverses changes to the details. It does not reverse a save, a resize, a conversion or **Redact**.

## CBR, CB7, CBT and EPUB

The program edits only CBZ files. It lists other comics as rows that you cannot edit. To convert them, choose
**Repair > Convert to CBZ…**.

> **Warning:** Choose what happens to your originals before you convert. The choice is in **Tools > Preferences… >
> Conversion**. The default keeps them where they are. **Redact** always sends them to the Recycle Bin.

You can keep the originals, send them to the Recycle Bin, or move them to a quarantine folder with an undo log. On the
same page you can make the program convert files when you open them, or ask you each time.

## History

The program can remember the old details of each file, also after you close it. This is off until you turn it on in
**Tools > Preferences… > History**. Then **Tools > History…** can put old values back.

- It records **Save**, **Redact** and the command line.
- It keeps text only, not page pictures.
- It is in the file `cbzredactor_journal.jsonl`, in the same folder as the settings.
- If you rename, move or convert a file, its history goes with it.
- **Delete History…** sends the history file to the Recycle Bin.

## Help

The full guide is on [GitHub](https://github.com/Erlbon/cbzredactor#readme).
Questions, bugs and ideas: [open an issue](https://github.com/Erlbon/cbzredactor/issues).
