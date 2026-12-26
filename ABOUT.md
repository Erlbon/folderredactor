# The Ⅎolder Redactor (Folder Redactor)

The Folder Redactor is a desktop program for Windows. It works on the folders of a media library, not on the files in
them. It drafts the short Markdown notes that the Pluteus media server shows for a folder: `artist.md`, `album.md`,
`author.md`, `series.md` and `about.md`.

A draft comes from the names and tags of your files, and from online services such as MusicBrainz, TMDB and
Wikipedia. You look at each draft. The program writes a note only when you tell it to.

- It works for music, video, book and comic libraries.
- In a library it writes only `.md` notes. It does not rename, move or change your media files.
- Its settings, saved answers and history are beside the program, not in your library.

It is one of the Redactors, with the EPUB Redactor, MP3 Redactor, Video Redactor and CBZ Redactor. A check of folder
names is planned. It is not in the program yet.

## Installing and updating

There are two downloads of the same program:

- `folderredactor-setup.exe` installs it for you only, with a Start menu entry. It does not need administrator rights.
- `folderredactor.exe` is one file that runs from any folder.

To get a new version, choose **Help > Check for Updates**. **Tools > Preferences** has a check once a day, which is off
at first. The installed copy runs the new installer and starts again. The one-file copy replaces itself. If an update is
not possible, the program says why and offers the release page.

An update keeps your settings, history and crash log. They also stay in the program folder when you uninstall.

## The window

The left side shows the folders of your library as a tree. The right side always shows the note of the selected folder.
The program lists the folders inside a folder when you open it, so a large library opens fast.

Each folder has a light. The lights have different shapes and colours:

- ● green: the folder has a note. Another program or a person can also have made it.
- ◐ amber: a draft waits for you, or an older version of the program made the note.
- ✎ green: a person edited the note. Look Up does not replace it.
- ○ hollow grey: the folder has no note.

Letter folders (`H`, `A-C`, `0-9`) have no light, because they do not get a note.

Under the tree, **Local files** shows the cover, the albums, the tracks and the tags of a music folder. To hide it, use
**View > Folder Panel**.

The right side shows the draft of the folder. If there is no draft, it shows the note on disk. It has three views:

- **Preview** (Ctrl+1): the note as a reader sees it.
- **Raw** (Ctrl+2): the Markdown text.
- **Before / after** (Ctrl+3): the old note and the new draft. It is available when a draft replaces a note.

## Opening a library

Do one of these:

- Choose **File > Open Library Folder** (Ctrl+Shift+O).
- Choose a folder in **File > Recent**.
- Drop a folder on the window.
- Give the folder on the command line: `folderredactor.exe D:\Music`.

## Making folder notes

1. Select a folder in the tree.
2. Click **Look Up**, or press Ctrl+L.
3. Read the drafts. An amber light shows a folder with a draft. F8 goes to the next one.
4. Untick each draft that you do not want.
5. Click **Write N ticked notes**, or press Ctrl+Enter.

You can also press Enter in the tree. It writes the draft of the selected folder and goes to the next draft.

Look Up runs in the background, so you can read the first drafts while it works. The line at the bottom shows the
progress. **Cancel** stops after the current folder and keeps the drafts that are ready.

A *confident* draft is ticked when it arrives. An uncertain draft has no tick box until you choose the right match. Each
new note has `status: draft` in it.

Pluteus knows five note names: `artist.md`, `author.md`, `series.md`, `album.md` and `about.md`. If a folder has one of
them, in any letter case, the program does not write a new note there.

### What Look Up looks at

**Notes > Look Up Options** has these settings:

- **This Folder and Below**: looks also at the folders below the selected one, for the ticked kinds of note. When it is
  off, Look Up uses only the selected folder. The program does not go into a folder that is a link to another place
  (a Windows junction or a symbolic link). A drive that you mounted in a folder counts as a link too.
- The kinds of note for music, video, books and comics. For music, only artist notes are ticked at first.
- **Also Refresh Outdated Notes**: see **Replacing older notes** below.

The program finds out from the file names if a folder holds music, video, books or comics. If it cannot tell, it uses the
kind of the library or the kind you used last. If there is none, it asks you.

### Which folders still need a note

Click **Scan**, or choose **Notes > Scan for Notes**. The tree opens down to each folder below the selected one that has
no note. A count after a folder name shows how many are left. A scan looks nothing up and writes nothing.

### Choosing the right match

When a draft is not certain, **Match** opens above the note and lists the candidates. Double-click the right one, or
select it and press Enter. The program then builds the draft from it.

**Notes > Tick Best Guesses** uses the best candidate of each uncertain folder, if there is one, and ticks it.
The match is not confirmed, so read these drafts before you write them. Each one says **Best guess** above the note.

### Editing a note

> **Warning:** Check the text before you save. **Save** replaces the note on disk. The old text goes to the Recycle Bin.
> A network drive or a USB stick has no Recycle Bin. There the program does not save, and the old note stays.

1. Select a folder that has a note.
2. Click **Edit**, or press F4.
3. Change the text.
4. Click **Save**. **Cancel** throws your changes away.

After that, the note counts as edited by you. Look Up does not replace it.

### Replacing older notes

The program can make a new draft for a music or video note that an older version made. The older notes of the MP3
Redactor and the Video Redactor count too.

> **Warning:** Read **Before / after** before you write these drafts. Writing replaces the note on disk. The old note
> goes to the Recycle Bin. A network drive or a USB stick has no Recycle Bin. There the old note stays.

1. Tick **Notes > Look Up Options > Also Refresh Outdated Notes**.
2. Click **Look Up**.
3. Read the drafts and tick the ones that you want. The program does not tick them for you.
4. Click **Write N ticked notes**, and answer the question.

The program does not replace a note that a person edited or another program made. The very first versions put no mark
in their notes, so the program cannot know if you edited those. The question tells you how many there are.

There is one other change. With this option, an `about.md` of a music genre can get one `layout:` line, also when it is
your own note. See **Where Pluteus finds the artists** below. Every other line stays the same, and
the old note goes to the Recycle Bin.

### Undo and History

**Edit > Undo** (Ctrl+Z) takes back the last note that you wrote or saved since you
started the program. **Tools > History** lists all the notes that
the program recorded, and can undo each one.

> **Warning:** Turn on History before you write, if you want Undo. History is off at first, and the program cannot undo a
> note that it did not record. To turn it on, use **Tools > Preferences** or **Tools > History**.

- Undo moves the new note to the Recycle Bin. If the new note replaced an older one, the older text comes back.
- Undo works only while the note is exactly as the program wrote it.
- Undo does not work on a network drive or a USB stick, because they have no Recycle Bin. There you must delete a new
  note yourself.

**Delete History** in **Tools > Preferences** moves the record to the Recycle Bin. After that, you cannot undo the notes
in it.

## Music

| Folder | Note |
| --- | --- |
| An artist folder, with album folders in it | `artist.md` |
| An album folder, with music files in it or in folders such as CD1 or Disc 2 | `album.md` |
| A genre or collection folder, with artist folders in it, or with a name such as `Soundtracks` or `_Name` | `about.md` |

The program reads MP3, FLAC, M4A, Ogg and Opus files. It asks MusicBrainz and Wikipedia. It also asks Discogs, if you
saved a Discogs token.

A match is confident only when two things are true. The albums in your folder are in the discography of that artist, and
no other artist fits as well.

To make album notes, tick **Albums** in **Look Up Options**. They are slower, with about four requests for each album.

For an uncertain folder, **Match** has these controls:

- The candidates, and how many of your albums each one has.
- **Build this folder as**: artist, album, or genre or collection. You can also skip the folder.
- **Look up by link**: paste the page at MusicBrainz, Discogs, Wikipedia or Wikidata. The program reads no other sites.
- **Create a minimal note from the tags**: a short note with no online source. The note says so.
- **Genres covered** (genre folders): change the list, and look the folder up again.

A box set with disc folders is one album. It gets one `album.md` in the folder of the box, and Pluteus then shows it as
one album. The folders in the box get no notes.

A folder of a classical composer, such as `[1685 - 1750] - Johann Sebastian Bach`, gets its note from Wikipedia. The
article must have the same years.

### Where Pluteus finds the artists

A genre or collection `about.md` has a line that says how the folders below it are sorted. Pluteus reads the line, and
does not have to open each folder. Examples:

| Line | Meaning |
| --- | --- |
| `layout: letter/artist/album` | Letter folders, then artists: `0 - Bands/H/Hellbillies` |
| `layout: country/artist/album` | Country folders, then artists |
| `layout: artist/album` | Artist folders |
| `layout: album` | Album folders directly in a collection: `6.2 - Compilations` |

A folder such as `0 - Bands`, whose name is not a genre, gets a short `about.md` with only this information.

## Video

| Folder | Note |
| --- | --- |
| A series folder, with episodes named `S01E02` in it or in Season folders | `series.md` |
| A film folder, with one film in it (a second part or a trailer is allowed) | `about.md` |

A folder of many films gets no note. The program looks at the folders in it instead.

Look Up asks TMDB. You need your own TMDB key, see **API keys** below. A match is confident only when TMDB has exactly
one title with the name and year of the folder. A film folder with no year in its name is always uncertain. For a series, the
seasons and episodes must also fit.

If several series have the same name, the air dates or the number of episodes can show the right one. The introduction
comes from Wikipedia, only when Wikidata links the article to the same title.

## Books

| Folder | Note |
| --- | --- |
| An author folder, such as `Banks, Iain M.` | `author.md`: the author's life and books |
| A series folder in an author folder | `series.md`: the books in reading order |
| A genre folder, above the author folders | `about.md`: a short paragraph from Wikipedia |

One book gets no note. The lists come from Open Library. For science fiction, fantasy and horror you can also use an
ISFDB database that you made in the EPUB Redactor. Select it in **Tools > Preferences**, under **Look Up: books**.

An author match is confident only when a book in your folder is on the author's list. Different authors can have the same
name, so check the candidates of an uncertain folder.

## Comics

| Folder | Note |
| --- | --- |
| A series folder, with comic files in it | `series.md`: years, credits, publisher, genres and albums |
| A folder above the series: a publisher, a country or a name that starts with `_` | `about.md`: years and a paragraph from Wikipedia |

The credits come from `ComicInfo.xml` in your comics. The program reads it only from `.cbz` files. For other comic files
it uses the file names. A series with 100 albums or more gets no list of albums.

## Preferences

**Tools > Preferences** has these settings:

- **History**: record the notes that the program writes, so that you can undo them.
- **Look Up**: keep the answers of earlier lookups, and start a note with the Wikipedia introduction.
- **Look Up: music**: ask Discogs for every artist, leave out the singles, and read Norwegian number words as numbers.
- **Look Up: books**: the ISFDB database.
- **Check for a new version once a day**.

**Tools > Clear Lookup Cache** deletes the saved answers. The next Look Up asks the services again.

The log for troubleshooting is off at first. It has only counts, scroll positions and folder names. **Delete Log** deletes
it, and it does not go to the Recycle Bin.

## API keys

**Tools > API Keys** holds a Discogs token (music) and a TMDB key (films and series). Both are free. MusicBrainz,
Wikipedia and Open Library need no key.

The program keeps the keys in the credential store of your system. If there is no such store, it asks before it uses a
file that is not encrypted. The environment variables `DISCOGS_TOKEN` and `TMDB_API_KEY` replace the saved keys.

> **Warning:** Do not remove a key that another Redactor uses. The Redactors share these keys, so **Remove** takes the
> key away from all of them. To get it back, you must type it again.

## Coming from the MP3 Redactor or the Video Redactor

Folder notes were in those two programs before. The notes that they wrote count as notes of this program.

- At the first start, the program offers to share their Discogs token and TMDB key with all the Redactors. The old
  programs keep their copies.
- **File > Import from mp3redactor or videoredactor…** also copies their note settings and saved answers. Choose the
  folder of the old program. The import does not change what you set here.

## Command line

`folderredactor.exe` is also the command line. If the first argument is a command, it runs the command and opens no
window. Else the window opens.

There is one command, `notes`. It makes notes for music and video libraries. Use the window for books and comics.
`folderredactor --help` lists the commands, and `folderredactor notes --help` lists the options.

| Option | Meaning |
| --- | --- |
| `-h`, `--help` | Shows the help of the program or of a command. |
| `--version` | Shows the version. |
| `--check-update` | Shows as JSON what this copy would do with the newest release. It downloads and changes nothing. |
| `--update` | Downloads, checks and installs the update, with no window. It must come before any command. |
| `--release-tag vX` | With `--check-update` or `--update`: use release `vX`, not the newest one. |
| `--result-file PATH` | With `--check-update`, `--update` or `--version`: also write the answer to PATH. |

Each command also has these options:

| Option | Meaning |
| --- | --- |
| `--json` | Print one JSON document, not text. |
| `-q`, `--quiet` | Print no progress and no warnings. |
| `-o FILE`, `--output FILE` | Write the result to FILE. |

> **Warning:** Give a new file name to `--output` and `--result-file`. They replace a file with that name and do not ask.
> The old file does not go to the Recycle Bin.

### notes

`folderredactor notes PATH... [options]`

Without `--write`, the command is a report. It lists each folder, how certain the match is, and what it would write.
Example:

`folderredactor notes D:\Music --kind artist,album`

> **Warning:** Run the report before you add `--write`. The command asks no questions. `--write` makes a new note for each
> confident match. `--update --write` also replaces older notes of this program, and the old notes go to the Recycle Bin.
> You can undo the notes in **Tools > History** only if History was on before the command.

Without `--update`, a folder that already has a note stays as it is. The report lists uncertain folders with their
candidates, and `--write` does not write them. Music uses the Discogs token, and video needs the TMDB key.

**Options for all libraries**

| Option | Meaning |
| --- | --- |
| `--media MEDIA` | `music`, `video` or `auto` (the default). `auto` looks at the file names in each PATH. Run music and video separately. |
| `-R`, `--no-recurse` | Look only at the folders you name, not at the folders below them. |
| `--kind KIND` | Which notes to make. See the list below the tables. |
| `--write` | Write the drafts of the confident matches. |
| `-n`, `--dry-run` | Write nothing, also with `--write`. |
| `--include-uncertain` | With `--write`: also write uncertain matches, from the best candidate. It never replaces an older note with one. The report marks them. Read these notes afterwards. |
| `--update` | Also list the notes that an older version made. With `--write`, replace them. |
| `--update-legacy` | With `--update --write`: also replace notes of the very first versions. The program cannot know if you edited those. |
| `--no-cache` | Do not use the saved answers. Ask the services again. |
| `--no-wikipedia` | Make notes without the Wikipedia introduction. |
| `--show-drafts` | Print each draft, or put it in the JSON document. |

`--update` does not replace a note that a person edited or another program made. With `--kind genre` it can add the
`layout:` line to such an `about.md`. On a network drive or a USB stick the old note stays, and the report says that the
change failed.

**Options for music**

| Option | Meaning |
| --- | --- |
| `--link FOLDER=URL` | The right page for a folder that the search does not find. FOLDER is a name or a path. URL is a page at Wikipedia, MusicBrainz, Discogs or Wikidata, or a MusicBrainz id. You can use it more than once. |
| `--genres FOLDER=GENRE,GENRE` | The genres of a folder whose name does not say them. The program checks each one on Wikipedia. You can use it more than once. |
| `--discogs WHEN` | `fallback`: only when MusicBrainz or Wikipedia is not enough. `always`: for every artist. `never`: do not ask. The default comes from **Tools > Preferences**. |
| `--no-discogs` | The same as `--discogs never`. |
| `--no-musicbrainz` | Do not ask MusicBrainz, for example when it is slow. The program then asks Discogs for every artist. |
| `--no-singles` | Leave the singles out of the discography. This is faster. |
| `--norwegian-numbers` | Read en, to, tre, fire, fem, ni and ti as numbers when the program compares titles. |

Examples:

- `--link "Leningrad=https://en.wikipedia.org/wiki/Leningrad_(band)"`
- `--genres "1.61 - Ska=Ska,Ska punk"`

**Values of `--kind`**

- Music: `artist` (the default), `album`, `genre`, `both` (artist and album) or `all`. You can also join them with
  commas: `artist,genre`.
- Video: `series`, `movie` or `both` (the default).

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done. An uncertain folder is not an error. |
| 1 | The command ran, but some items failed. For example, there was no key or no network. |
| 2 | An argument is wrong. The reason is on stderr. |
| 70 | An internal error (a bug). The details are on stderr. |
| 130 | You stopped it with Ctrl+C. |

### Using it from scripts and scheduled tasks

`folderredactor.exe` is a program with a window, so a shell does not always wait for it or show its output. In a script,
write the result to a file with `--output`, wait for the program, and read the exit code.

- In a batch file, cmd waits by itself.
- In a cmd window, use `start /wait`.
- In PowerShell, use `Start-Process folderredactor.exe -ArgumentList ... -Wait -PassThru`, then read `.ExitCode`. You can
  also pipe the program to `Out-Null`, and PowerShell waits.

## Help and contact

Questions, bugs and ideas: [open an issue](https://github.com/Erlbon/folderredactor/issues).
