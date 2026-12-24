# The Ⅎolder Redactor (Folder Redactor)

The Folder Redactor is a desktop program for Windows. It drafts short Markdown notes for the folders of a media library,
such as `artist.md` and `series.md`. The Pluteus media server shows these notes. You look at each draft, and the program
writes only the notes that you choose.

## Download

[Download the latest release](https://github.com/Erlbon/folderredactor/releases/latest). There are two files, and both
are the same program:

- `folderredactor-setup.exe` installs it for you only, with a Start menu entry.
- `folderredactor.exe` is one file that runs from any folder.

The [project page](https://erlbon.github.io/folderredactor/) shows more about the program.
[CHANGELOG.md](CHANGELOG.md) lists what changed in each version.

## What it can do

- **Make notes** for music, video, book and comic folders, from your files and from services such as MusicBrainz, TMDB,
  Open Library and Wikipedia.
- **Show your library as a tree**, with a light on each folder that has a note, has a draft or has none.
- **Find the folders that still need a note**, with **Scan**.
- **Edit a note** in the window.
- **Undo** the notes that it wrote, if you turn on History first.
- **Run from a script**, with the `notes` command.

In a library, the program writes only `.md` notes. It does not rename, move or change your media files.

## What you need

- Windows (64-bit).
- An internet connection for the lookups.
- For films and series: a TMDB key (free).
- For more music results: a Discogs token (free, optional).

Type the keys in **Tools > API Keys**.

## Before you start

> [!WARNING]
> Turn on History in **Tools > Preferences** before you write notes. Without it, the program cannot undo what it wrote.
> Undo does not work on a network drive or a USB stick.

A new note never replaces a note that is already in the folder. Two actions do replace a note: saving an edit, and
refreshing an older note. The old note then goes to the Recycle Bin. If the disk has no Recycle Bin, the old note stays
and the program tells you.

## Main tasks

### Make notes

1. Choose **File > Open Library Folder** (Ctrl+Shift+O), and select your library.
2. Select a folder in the tree.
3. Click **Look Up** (Ctrl+L). An amber light shows each folder with a draft.
4. Read the drafts. F8 goes to the next one.
5. Untick the drafts that you do not want.
6. Click **Write N ticked notes** (Ctrl+Enter).

If a draft is not certain, the program lists the candidates above the note. Double-click the right one.

### Edit a note

> [!WARNING]
> Check the text before you save. **Save** replaces the note on disk, and the old text goes to the Recycle Bin.

1. Select a folder that has a note.
2. Click **Edit** (F4), and change the text.
3. Click **Save**.

### Refresh older notes

> [!WARNING]
> Read **Before / after** before you write a refreshed note. It replaces the note on disk, and the old note goes to the
> Recycle Bin.

1. Tick **Notes > Look Up Options > Also Refresh Outdated Notes**.
2. Click **Look Up**.
3. Tick the drafts that you want, and click **Write N ticked notes**.
4. Read the question, and click **Yes**.

[ABOUT.md](ABOUT.md) describes all the functions. The program shows the same text in **Help > About**.

## Command line

This command shows what the program would write for a music library. It writes nothing:

```
folderredactor notes D:\Music
```

> [!WARNING]
> Run the report before you add `--write`. The command writes the notes and asks no questions. With `--update --write` it
> also replaces older notes, and the old notes go to the Recycle Bin.

The command works for music and video. [ABOUT.md](ABOUT.md#command-line) lists all the options.

## Help and contact

Questions, bugs and ideas: [open an issue](https://github.com/Erlbon/folderredactor/issues).

To work on the code, read [docs/DEVELOPING.md](docs/DEVELOPING.md).

## Licence

GPL-3.0-or-later. See [LICENSE](LICENSE). [CREDITS.md](CREDITS.md) lists the services and libraries that the program uses.
