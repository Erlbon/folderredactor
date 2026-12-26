# Changelog

## 2026-12-26#02 -- the newest shared library

- The family's shared library moves to redactor_common 2026-12-26-02. It refuses to give the Recycle Bin a file from a folder
  whose name ends in a dot or a space. This program already handled that itself, so your notes work as in 2026-12-26#01.

## 2026-12-26#01 -- fixes from a review of the whole program

**Your notes**

- **Edit, Save and Undo work in folders whose name ends in a dot or a space**, such as `R.E.M.` or `Banks, Iain M.`. Before,
  they failed, and with a folder of the same name without the dot beside it, the wrong note could be meant.
- **Edit > Undo goes on to the note before.** After one Undo, it stopped at the same note.
- **Drafts of the library that you had open before are dropped.** One that arrived late was ticked in the new library, and
  Write put it in the old one.
- **The program does not follow linked folders.** Through a Windows junction it could write notes outside the library.
- **A guess never replaces an older note.** `notes --include-uncertain --update --write` did that.
- When a save fails at the last step, no empty note is left behind.

**Matches**

- **A film folder with no year in its name is uncertain now**, also when TMDB has only one film with that name.
- **An author is confident only when a book in the folder is on the author's list.** An Open Library author that you choose
  gets their own books. Before, the note could list the books of another author with the same name.
- **Wikipedia articles must have the whole name.** A folder `_Arc` got the article about Archie Comics. The same is fixed for
  book genres and book series.
- **A best guess is called a best guess.** Before, the program said "Confident" and "chosen by you".

**The window**

- **One bad answer does not stop a Look Up.** That folder gets no note, and the rest go on.
- **A match that you choose during a Look Up is built after the current folder**, not after the last one.
- **The window closes in a few seconds** while a slow answer or a slow drive is still busy. Before, it could freeze and crash.
- **Writing several notes shows the progress and can be cancelled.** After a scan, a slow drive does not freeze the window.
- The program does not ask to save when you typed nothing, and it keeps the non-breaking spaces of a note.

## 2026-12-24#01 -- plain English, and a change to a note is no longer lost

- **Help > About is written again** in short, plain sentences. It now also describes book and comic notes, and it has a
  warning before each step that replaces a note.
- **The questions say what happens to your notes.** This is new for unsaved changes in a note and for drafts that are
  not written. When Write only adds the `layout:` line to a note, the question now says that.
- **Messages are clearer.** They say that a USB stick has no Recycle Bin, like a network drive. **Delete Log** and
  **API Keys** say what is removed. Notes about comics no longer show internal numbers.
- **A change to a note is no longer lost.** Before, the text that you had not saved disappeared if a Look Up draft for the
  same folder arrived, or if you used **Edit > Undo**. Now your text stays until you click **Save** or **Cancel**.
- The help of the `notes` command says that `--update` is the only way to replace an older note.

## 2026-12-19#01 -- a composer note keeps the folder's spelling

First check of the composer notes (2026-12-02 run): the notes had taken Wikipedia's spelling of the name, replacing the library's own (`Sergei Vasilievich Rachmaninov` became `Sergei Rachmaninoff`).

- **The note title is the folder's name.** Wikipedia only identifies the composer; its page stays the link and the credit, and the reason
  line says when its title differs from the folder's. The library's spelling is the user's choice, valid variants included.
- **Longer names are searched shorter too.** `Jakob Eberst Offenbach` found nothing under the full name; the first and last word, and the
  last name alone, are tried as well (the life span and name checks still keep namesakes out).

## 2026-12-11#01 -- the erlbon logo in the About box

- **The About box has a bottom row**: "made by erlbon" on the left and the erlbon logo in the right corner. Both open
  https://erlbon.github.io. The logo is the new one, black on a light theme and white on a dark one.
- The family's shared library moves to redactor_common 2026-12-11-01, which brings it.

## 2026-12-02#04 -- classical composers and the PCDM periods

First run over `3 - Classical` (2026-12-02): composers wrote nothing and the period folders got the wrong articles.

- **A composer folder is identified by Wikipedia.** `[1685 - 1750] - Johann Sebastian Bach` / `Joseph Haydn [1732 - 1809]` /
  `[1937 - dd] - Philip Glass` (a life span of someone born before 1950) is an artist folder whatever the albums' tags say
  (they are by performers). The note is Wikipedia's introduction; the article is accepted only when its lead names a music
  role, the name is related to the folder's, and it carries the folder's birth and death years (a namesake with other years is
  refused). When Wikipedia finds nothing, the discography match still gets its turn.
- **`[1685 - 1750] - Name` is a name, not an album year range**; the name is `Name`. The folders below a composer
  (`RV 012 ...`, `Chamber/1 Instrument`) are sorting folders, no notes of their own (a composer folder that holds work folders
  was a genre level and hid every composer in its period folder).
- **PCDM period folders** (`3.091` to `3.098`, class 3.09x of the music classification) are named by their code: the note is
  the article of the period (`3.094` = Baroque music, `3.096` = Romantic music ...), not a search for the word ('Romantic'
  found the poetry, 'Contemporary' a kind of Christian music).

## 2026-12-02#03 -- MusicBrainz down: the run goes on; a nickname is the same artist; punctuation

- **A run no longer gives up when MusicBrainz is down.** After two folders in a row it could not look up, MusicBrainz is
  dropped for the rest of the run and the folders are looked up with Discogs (token saved) and Wikipedia; the folder that
  was the second failure is asked again. The next Look Up / command run asks MusicBrainz again (`new_run`). With no other
  source left the run stops early as before.
- **A folder named differently from its tags is an artist folder when the names are related** (`Pink` holding P!nk's albums,
  `Polly Jean Harvey` / `PJ Harvey`, `Postmodern Jukebox` / `Scott Bradlee's Postmodern Jukebox`: shared words or close
  letters). It was "level unclear" and nothing was written; the discography match still has to verify it. An unrelated
  name (`Compilation Box` holding Queen) stays unclear.
- **Names that differ only in punctuation or spacing agree** (`Tatu` = `t.A.T.u.`).
- The per-user notes cache's SQLite side files are ignored by git.

## 2026-12-02#02 -- the year suffix of a library, year-range album folders, "skipped" instead of "not found"

First full-scale run over a 0 - Bands library (2026-12-02) showed three things:

- **`Pearl Jam (1990 - dd)` is `Pearl Jam`.** The library's open-ended year range (`dd`, also `now`, `present`) is taken
  off the folder name like `(1961-2012)` already was; before, the albums tagged "Pearl Jam" were "not the folder's name"
  and the level came out unclear (nothing written).
- **`[1968 - 1972] - Title` is an album folder** (a year range in the brackets, like `[1972]`), no longer taken for an
  artist.
- **Folders not looked up because a service could not be reached** get the status `skipped` (and `skipped_unreachable` in
  the JSON, a SKIPPED line in the summary) instead of `no-match` counted as "not found".

## 2026-12-02#01 -- notes --no-musicbrainz

- **`folderredactor notes --no-musicbrainz`** (music): never asks MusicBrainz, for when it is slow or refusing
  connections (HTTP 503, connection resets that made a run skip the rest of its folders). Discogs (with a token saved)
  and Wikipedia answer alone; Discogs is asked for every artist, as if MusicBrainz had found nothing. Tested with
  `tests/test_music_cli.py`.

## 2026-11-28#02 -- redactor_common 2026-11-28-01: the fixes from its code review

- **redactor_common pinned to 2026-11-28-01** (was 2026-11-21-02). It brings the fixes of its code review for files at risk
  (a cross-volume move compares every
  byte before the original goes to the Recycle Bin; the undo log never writes over a file it could not read), crashes
  and wrong results, and the release and update tools. Also MusicBrainz retries when it is busy, and Discogs and
  MusicBrainz find compilations tagged with a series name.
- **pywin32 is now a requirement on Windows.** redactor_common refuses to move files to the Recycle Bin without it,
  since send2trash's older back-end can delete a file too large for the bin outright.

## 2026-11-28#01 -- Look Up for books and comics; a magazine run split by year is one series

- **Look Up now works on a books library**: `author.md` with the biography and the
  books grouped by series, then the other books; `series.md` in reading order; a genre's `about.md` with a short
  Wikipedia paragraph. Book lists come from the local ISFDB database when the author is in it (Preferences > Look Up:
  books), else from Open Library. Single books get no note.
- **Look Up now works on a comics library**. The notes come from the comics' own
  `ComicInfo.xml` and the folder names only: no Comic Vine and no Bedetheque.
  `series.md` has the years from the folder name, the credits, publisher and genres from ComicInfo, and an album list
  when the series has fewer than 100 albums. A publisher, country or `_grouping` gets an `about.md` with its years and a
  Wikipedia paragraph: English first, then the country folder's language. With no page it gets the title and years only.
  Only `.cbz` files are opened; `.cbr` and `.cb7` are known by their file names.
- Look Up Options has ticks for the book and comic kinds, and Scan for Notes follows them for books and comics too.
- **A magazine run split by year folders is one series**: `Robbedoes (1938-2005)/1943 (35 issues)`
  and the 23 other runs like it get one `series.md`; the year folders get none.

## 2026-11-21#09 -- A small country follows the countries beside it

- **Serbian, Swiss and Croatian are groupings now,** with their publishers and series below. They have a few loose
  albums next to creator folders and publishers without an underscore, so they looked like one series with extras.
- The rule: a folder with loose comics and two or more folders of comics is a grouping when most
  of the folders beside it (at least three) are groupings. A series with one `Hors série` or `Annuals` folder stays a
  series whatever is beside it (`_Spirou/Spirou Et Fantasio` among `Robbedoes` and `Spirou`).
- Re-scan of all 18 EU countries: only those three changed; the other 15 are as in 2026-11-21#08.

## 2026-11-21#08 -- Loose comics no longer turn a country or a publisher into one series

- **Found by a scan of `594 - EU` on the share.** 16 of the 18 countries have a few comics lying loose in the country
  folder, and publishers such as `_Egmont` have them next to their series. A folder with comic files in it counted as a
  series with everything inside it, so `59481 - Norwegian` was one "series" and its publishers and 30 series vanished.
- Now an underscore folder (`_Egmont`, `_Semic`) is always a grouping, and so is a folder with loose comics whose folders
  are mostly groupings (underscore folders, or folders of series). Their loose comics get no note until they are filed in
  a series folder. A series with an `Annuals` or `Extras` folder of comics stays one series.
- Re-scan of all 18 EU countries: 15 come out with their publishers and series. Serbian, Swiss and Croatian are still one
  series each: their few folders are creators and publishers without an underscore, so the rule does not reach them.

## 2026-11-21#07 -- Loose books in a fiction genre no longer turn it into an author

- **Found by a scan of `800 - Fiction` on the share.** One loose `100 Must-Read Fantasy Novels.pdf` in `Fantasy` made
  Fantasy "the author" and all 300 author folders under it "series". `Crime/Other` (49 authors) and `LitRPG` (39 loose
  new books above its sub-genres) had the same fault.
- A folder with books lying loose in it is now a genre when most of the folders in it are named like authors
  (`Surname, Given`), or are sub-genres full of such folders (`LitRPG/Isekai`). The loose books get no note. Only
  author-named folders count, so the rule is for fiction: non-fiction subject folders (`Physics`, `History`) are
  judged as before.
- Re-scan of eight fiction genres (Fantasy, Romance, Classics, LitRPG, Crime, Western, Humour, Plays): every author,
  series and genre at its right level; Western, Humour and Plays unchanged.

## 2026-11-21#06 -- A wrong library guess fails a test instead of hanging it

- Tests only, no change to the app. The tests' box helper now also answers the window's own "What does this library
  hold?" box (Cancel unless the test gives an answer) and keeps it, so a test whose library is guessed wrong fails at
  once. Before, that box waited for a click and the test run hung.

## 2026-11-21#05 -- Music levels fixed from a scan of the real share

Scan on five letters of `0 - Bands` (R, Q, B, I, Y) showed four kinds of misreads. They are fixed:

- **A letter folder is never an artist.** Started at `0 - Bands/R`, Scan wanted an `artist.md` for "R". A letter,
  digit, `#` or range folder in which most folders are artists is now a grouping, even when a few bands in it keep
  their songs loose. A band really called "X" that holds its albums is still an artist.
- **An album with named disc folders is one album.** A folder whose name starts with a year in brackets
  (`[2006] - `, `[2004.04.20] - `, `[2018-03-02] - `) is always an album, and every folder inside it is one of its
  discs, whatever it is called (`Bonus Disc`, `1979-1983 Volume One`, `Live at the Fillmore March 16 2004`, a lone
  `Remixes`). Without a year, `Bonus Disc`, `Part 2`, `... Volume One` and the album's own name with a number after it
  count as discs too, but only when no other folder inside holds music.
- **Sorting folders inside an artist get no note.** `Big Black/Bootlegs`, `Big Black/Rare Stuff`,
  `Beautiful South/Singles`: any folder of albums directly inside an artist folder is skipped, and the albums in it are
  that artist's albums.
- **A band with its songs loose under a letter is an artist.** `R/Rammsund` gets `artist.md`, not `album.md`.
- Found while building: a folder that holds more bands than albums (`Rock` with one band whose songs are loose) is
  not an artist, and a band with loose singles next to its albums is not an album of the folder above.
- Re-scan of the five letters: 24 misread folders before, none after. Scan reads a little more per letter folder
  now (R took 10 s instead of 5 s over Tailscale).

## 2026-11-21#04 -- Look Up and Write work in folders whose names end in a dot (redactor_common 2026-11-21-02)

- **`R.E.M.` gets its notes now.** Look Up reads the tags and the cover of the files inside such a folder (and its
  `folder.jpg`), and writing the note works: the shared note writer used to answer "The folder does not exist".
- The library's music/video/books/comics guess also looks inside such folders (it used to see nothing there and ask).
- One helper for all of it, now in redactor_common (`core/long_paths.py`); this app's own copy is gone.
- Still not possible there: refreshing an outdated note (the old note is kept, and the result says the Recycle Bin
  could not take it), and most likely Undo of a written note (not tried). Both go through the Recycle Bin, which
  Windows will not use for such a name.
- Moved to redactor_common 2026-11-21-02 (from 2026-11-18-01).

## 2026-11-21#03 -- Music and video scans read names that end in a dot

- **`R.E.M.` is no longer skipped.** The music and video scans (Look Up's and Scan's) now read folders whose names
  end in a dot, and find the notes in them. Windows used to cut the dot off and find nothing there, so such a folder
  was missed, or counted as having no note when it had one. Book and comic scans and the tree already did this
  (2026-11-21#02); all of them now share one helper (`core/long_paths.py`).
- Not changed yet: reading the tags of the files inside such a folder and writing a note into it still go through
  ordinary paths. (Done in 2026-11-21#04.)

## 2026-11-21#02 -- Scan for Notes on books and comics

- **Scan works on book and comic trees.** The folder's files tell what it is (`.epub`, `.pdf`, `.mobi` and the other
  book formats; `.cbz`, `.cbr`); if they cannot tell, you are asked: Music, Video, Books or Comics. Folder names and
  structure only, no file is opened. Look Up for books and comics is not built yet and says so.
- **Comics:** a folder that holds comic files is a series (`series.md`); everything inside it belongs to it. The
  folders above series (publisher, lineage like `3.23 - Imprint`, country, continent, `_Crossovers`) get `about.md`.
  Letter folders, a folder named only `_`, and the top folder when it is a place (`741.59 - Comic Books`) get none.
- **Books:** a folder named "Surname, Given" with books in or below it is an author (`author.md`); a folder of books
  inside an author is a series (`series.md`); a folder of books outside any author is the author itself (`Plato`). The
  folders above authors are genres (`about.md`). Calibre's one-folder-per-book layout (the book beside a
  `metadata.opf`) counts as the author's books, with no note per book. Letter folders, `_`, and the top folder when it
  is a place (`eLib`, `Books`) get none.
- **Folder names that end in a dot** (`Tolkien, J.R.R.`) are read now: in the tree (its light, its subfolders) and in
  the book and comic scans. Windows used to cut the dot off and find nothing there.

## 2026-11-21#01 -- Scan for Notes: which folders are left

- **Scan** (the button beside Look Up, or Notes > Scan for Notes) goes through the selected folder and everything
  below it, for example `0 - bands`, and shows which folders still need a note. It uses the same rules as Look Up (the
  kinds ticked under Look Up Options, and Also Refresh Outdated Notes). Nothing is looked up and nothing is written.
- When it is done, the tree opens down to every folder left. Letter folders with nothing left stay closed. Each folder
  above the ones left gets a grey count after its name ("5 left"); a folder with nothing left below it says "all done".
  The bottom line gives the totals: "Scanned 0 - bands: 312 left without a note, 1,240 have a note" (with the outdated
  ones counted apart when that option is on).
- A note written or saved later takes its folder off the counts at once. It runs in the background with the folder in
  hand in the bottom line; Cancel stops it and leaves the tree as it was.

## 2026-11-19#01 -- redactor_common 2026-11-18-01

- Moved to the family's newest shared code (from 2026-11-08-02). **Help > Check for Updates falls back to GitHub's own API** when a release download fails, instead of giving up. The column-header menu's top entries can be on/off switches. No other change to the app.

## 2026-11-13#01 -- One service that is down no longer blocks the rest

- **Look Up asks again.** After two folders in a row could not reach a service, every later Look Up answered "skipped:
  the services could not be reached" for as long as the library stayed open, also when the service was back. The early
  stop now ends with the run it belongs to.
- **A pasted Wikipedia link works while MusicBrainz is down.** For an artist it used to fail on the MusicBrainz id the
  article names; it now builds from Discogs when the article names a Discogs id and the token is set, else a thin draft
  from the article itself, and the reasons say MusicBrainz could not be reached. For an album the failed MusicBrainz
  search no longer ends the lookup before the article (or Discogs) is used.
- Command line: a folder given a `--link` is looked up also after the run stopped early for the other folders.

## 2026-11-10#01 -- One window: the library tree and the note pane

The window review of 2026-11-10 (`docs/ui-review-2026-11-10.md`).

- **No separate notes window any more.** The library is a tree on the left; the note of the selected folder is
  always open on the right. The "which folder?" question, the locked progress window, the review window with its two
  views and the summary boxes are gone.
- **A light on every folder**, told apart by shape as well as colour: ● green a note, ◐ amber a draft waiting (or an
  outdated note of ours), ✎ green a note you edited, ○ hollow grey no note. Letter folders get none. A folder's
  children are listed when it is opened, and the note states are read by a background thread: no walk of the library.
- **Look Up** (Notes > Look Up, Ctrl+L) works on the selected folder: on its own as whatever it is, or with This
  Folder and Below for the kinds ticked under Look Up Options (also: Also Refresh Outdated Notes). It runs in the
  background; each draft lands in the tree as it is ready and can be judged while the rest are looked up. The bottom
  line says how far it is, with Cancel. Music or video is told from the selected folder's files.
- **The note pane** shows the folder's draft, else its note on disk, else "No note"; Preview / Raw / Before-after
  switch at the top (Ctrl+1/2/3) and stay put from folder to folder. For a draft that is not settled the **Match** strip
  opens above the note (candidates: double-click or Enter builds the note; level, link, minimal note from the tags,
  genres); it folds away once the draft can be written.
- **Local files** (cover, albums, tracks, tags) moved under the tree (View > Folder Panel).
- **Writing:** tick boxes in the tree (confident drafts come ticked), one Write N ticked notes button (Ctrl+Enter),
  Enter in the tree writes the selected draft and goes to the next one waiting, F8 goes to the next waiting folder.
  Tick All Confident, Tick Best Guesses and Untick All are in the Notes menu. The "replace an older note?" question
  stays; the summary box went to the status bar.
- **Edit a note in the pane** (Edit, F4): Save writes it while the note on disk is still what was read, the old text to
  the Recycle Bin; it then reads as edited by you and Look Up leaves it alone. Moving away with unsaved changes asks.
- **Edit > Undo** takes back the last note written or saved here (with Tools > History on).
- **The greyed Clean Up menu is gone.** The folder-name check comes back, built, in this window: a naming mark per
  folder in the tree, the fix in the pane, Check Names beside Look Up. Notes > Refresh Old Notes and Switch View went
  with the old window; View > Command Palette no
  longer also says "not built yet".
- Tools > Preferences: the Create Notes groups are called Look Up.

## 2026-11-08#05 -- The first release (v0.1)

- **Release notes of their own** (`docs/releases/v<build>.md`, named in `pyproject.toml`): the release tool takes them
  instead of only this version's CHANGELOG section. The first ones say what the program does as a whole.
- The notes' lookup cache from a run from source (`folderredactor_notes_cache.sqlite`) is ignored by git, like the
  other files beside the program.

## 2026-11-08#04 -- `notes --update` refreshes notes again

- **Fixed:** `folderredactor notes PATH --update` ran the program's own update check ("GitHub lists no published
  release", exit 2) instead of refreshing the old notes, since 2026-11-08#03. The update flags (`--check-update`,
  `--update`) now count only when no command name comes first; after `notes` they are the command's own options.
  The release tool's calls (`--version`, `--check-update`, `--update`, each with `--release-tag` / `--result-file`)
  are answered as before.

## 2026-11-08#03 -- An installer, and updates through the family's update framework

- **A per-user installer**, `folderredactor-setup.exe` (Inno Setup 6, no administrator rights, a Start menu entry),
  around a one-folder build that starts faster than the one-file exe. The one-file `folderredactor.exe` stays the
  portable download. `build_exe.bat` builds both, and the installer, with this repo's `.venv`; no UPX.
- **Updates through the family's update framework** (redactor_common `docs/update-framework.md`): every build says
  how it was put on the PC (the installer writes `windows-installer` beside the program, the one-file exe carries
  `windows-exe`), and Help > Check for Updates installs the file the release's `update-manifest.json` names for that
  channel, after checking its size and checksum; when it cannot, it says why instead of only offering the release
  page. The installer includes the family's installer contract (start again after a silent update, wait for the
  program to let go of its files).
- **`--check-update` and `--update`** on the command line (`--release-tag vX`, `--result-file PATH`): what this copy
  would do with a release, as JSON, or do it with no window. The release tool's gate asks the previous release this.
- `pyproject.toml` holds the release tool's configuration (`python -m redactor_common.release publish`).

## 2026-11-08#02 -- redactor_common 2026-11-08-02

- **redactor_common 2026-11-08-02** (was 2026-11-06-03), the family's one pin: the update framework (an update
  manifest in every release, the declared update channel, the shared installer contract, the release tool and its
  gate) and the update check falling back to GitHub's API when a release download fails. Nothing here uses it yet;
  the next check-in moves this app onto it.

## 2026-11-08#01 -- The notes tell pluteus where the artists are

pluteus builds no index of a library: music apps find the artists and albums from the folder notes. Two things more are
written for that.

- **`layout:` in every genre or collection `about.md`**: the levels below the folder down to the album, from the folders
  alone. `0 - Bands` above its letter folders says `letter/artist/album`, a genre above country folders
  `country/artist/album`, a genre of artist folders `artist/album`, a collection of albums (`6.2 - Compilations`) `album`.
  The line sits in the front matter before the stamp, and the stamp covers it.
- **A folder above letter, country or sub-genre folders is a genre level now** and gets its `about.md` (not the folder
  you scan from when that is the library root). `0 - Bands` (a name that is no genre) gets a short `about.md` that only
  says how it is sorted; so does a collection by name (`Compilations`, `Soundtracks`) when Wikipedia has no genre article
  for it. Letter folders still get no note.
- **An `about.md` that is already there without the line** (yours or ours) is offered when "Also review notes made by an
  older version" is ticked (`--update` on the command line): on a yes the one line is added to its front matter, every
  other line kept (`status: draft` and your own keys too); the note as it was goes to the Recycle Bin and History can undo
  it. A note of ours nobody edited still counts as ours afterwards. A note edited between the look and the yes is left alone.
- **Box sets**: a box whose albums sit in disc folders (`Box/Disc 1 - .../[1953] - Album/songs`) is one album. It gets
  one `album.md` in the box folder, which makes pluteus show the whole box as one album under the artist; the disc folders
  and the albums inside them get none (before, each disc folder was taken for an artist). The box is looked up by its own
  title (an `Artist - ` in front dropped), not by the album tags of the albums inside it.

## 2026-11-06#07 -- The Redactors' shared keys

- **The API keys are shared by the Redactors**: one entry per service in the credential store
  (`<name>@redactor/shared`) instead of one per program. A key saved in Tools > API Keys is the key for every Redactor
  that uses it, and each row says which others those are. Read: the environment variable, then the shared key, then this
  program's own key from before. Remove takes the key away for all of them (and this program's old copy).
- **The first-start offer now shares** the keys still kept by one program only (mp3redactor's Discogs token,
  videoredactor's TMDB key, or this program's own from before) instead of copying them into this program; the old
  entries stay for the Redactors that do not read the shared keys yet. When this program had its own copy, that one is
  shared, so sharing never changes the key in use here. Never silent; File > Import offers it again.
- **redactor_common 2026-11-06-03** (was 2026-11-06-02): the shared key store (`secret_store.get_key` / `set_key` /
  `unshared_keys` / `share_keys`, the family's key registry, `SecretField(shared=True)`), and the Discogs client reads
  the shared token.

## 2026-11-06#06 -- The full check

- **Checked on the built exe**: the window starts and opens a library; the command line, run as ABOUT.md says for
  scripts, drafted and wrote the artist and album notes of a real ffmpeg-encoded library (MP3 and FLAC albums, live
  MusicBrainz and Wikipedia), never overwrote them on a second run, refused a music option for video and reported a
  missing TMDB key with exit code 1.
- **Fixed, found by that check**: `notes` with a music folder and a video folder in one call scanned the video folder as
  music and said nothing; PATHs that hold music and video are now refused with a message (run them separately, or say
  `--media`).
- **`build_exe.bat` builds with this repo's own `.venv`** (made at the redactor_common pin by `venv_sync.py`) instead of
  installing the requirements into the shared Python, which breaks the other repos' pins. README's commands say the same.
- ABOUT.md: how to draft old notes again (the folder question's "Also review notes made by an older version"), and the
  one-kind-per-run rule of `--media`.

## 2026-11-06#05 -- One `notes` command for music and video, the old apps' settings and keys

- **`notes` does music too**: one command for both, as mp3redactor's and videoredactor's were. `--media auto` (the
  default) tells them apart by the file names; a real mix asks for `--media music` or `--media video`, and a folder
  without any media file goes by the `--kind` words. Music has mp3redactor's options (`--link`, `--genres`, `--discogs`,
  `--no-discogs`, `--no-singles`, `--norwegian-numbers`); they are refused for video. Checked live on real encoded files:
  the same result as mp3redactor's own command.
- **Music's engine options are settings** (`[notes.music]`) with switches in Tools > Preferences: ask Discogs for every
  artist, leave the singles out, Norwegian number words. The window and the command line both follow them (a flag wins
  for one run).
- **Opening a library says what kind it is** ("a music library", "a video library"), and Notes > Create Notes uses that.
- **File > Import from mp3redactor or videoredactor…**: their Create Notes settings and saved lookup answers, from the
  folder the old program is in, filling only what is not set here; and their API keys. At the first start the keys are
  offered once (never copied without a yes).
- Tests: mp3redactor's command-line notes tests moved (its own test file and the command-line tests of nine others),
  plus tests of the media choice and the import. A test that renamed a folder of freshly written files (Windows can hold
  such a folder for a moment) now makes its folders under their final names.

## 2026-11-06#04 -- Music notes in the window, on mp3redactor's review page

- **Notes > Create Notes works for music libraries**: artist, album and genre / collection notes, with mp3redactor's
  "What to create" choices (artist notes only at first). The window works out from the library's file names whether it
  is music or video (when it cannot tell: the kind used last time, else it asks).
- **The review page is mp3redactor's**, now redactor_common's shared page: the template for every
  media type. Video gets it too: the list never jumps after a pick (rows update in place, the scroll position stays), a
  line under the list says why a row cannot be ticked, notes from the first versions are flagged, and a candidate that
  cannot be used says why.
- **Music's extras on that page**: Build this folder as (artist, album, genre / collection, skip), Look up by link
  (checked before anything is fetched), Create a minimal note from the tags, Genres covered, the Local files tab
  (cover, tracks and tags as the files carry them), Tick best guesses, and "Create the album notes for these artists too"
  after artist notes.
- **Tools > Preferences**: "Log the review list for troubleshooting" (off by default) with a Delete Log button.
- **redactor_common 2026-11-06-02** (was 2026-11-06-01), the release that made mp3redactor's page the shared one.
- Tests: the music window-flow scenarios of mp3redactor, rewritten for this window (it opens a library folder instead of
  loading files into a table), and the Local files view's own tests; one driving helper for the music and video
  window-flow tests.

## 2026-11-06#03 -- The music engine, on one engine core with video

- **The music engine moved from mp3redactor** (`core/music/flow.py`, with its request cache, phase timer, time
  estimates and review rules): artist, album, genre and collection notes from MusicBrainz, Wikipedia and Discogs,
  verified by the albums really in the folder. No menu or command runs it yet: the music review page and the music
  side of Notes > Create Notes and `notes` follow.
- **One engine core for every media type** (`core/notes_engine.py`): music and video now run, write, record in History
  and undo through the same functions, and ask Wikipedia at one pace together. What a media type's engine must
  provide is written down there.
- **Fixed:** when History was on and could not record a written video note, the write raised an error instead of
  carrying on (it called a History function this app does not have). Now the note stays written and the failure is
  logged. A test covers both media.
- Music and video share one lookup cache file; `[notes.music] kinds` remembers which music notes to make (artist notes
  by default).
- Tests: mp3redactor's ~190 engine tests moved with the engine and pass on files of this app's own (MP3 mostly); its
  tests of the review page and the command line follow with those.

## 2026-11-06#02 -- Music notes: the modules moved from mp3redactor, every format read

- **The music notes' modules moved from mp3redactor** into `core/music/`: the folder levels (artist, album, genre,
  collections, alphabetical groupings), the title normaliser ('Seven' = '7'), match scoring, the artist test, 'Look up by
  link', the MusicBrainz and Discogs reads, the note text and 'What is in this folder'. Unchanged apart from their names.
  No menu or command uses them yet: the engine and the review page follow.
- **Every common music format is read**, not only MP3: FLAC, M4A (AAC and ALAC), Ogg Vorbis and Opus, through mutagen
  (`core/music/tags.py`), with the cover inside the file in each format. An MP3 whose audio is damaged still gives its tags.
  Checked on files ffmpeg encoded and tagged, as well as on the tests' own.
- **Notes written by mp3redactor count as current**: same note format, so they will not be offered for a refresh.
- The review list's troubleshooting log (`core/notes_debug.py`) moved too: off by default, `FOLDERREDACTOR_NOTES_DEBUG=1`
  or `[notes] debug_log`, written next to the settings; its Preferences tick box comes with the review page.
- Tests: tiny real MP3, FLAC, M4A, Ogg and Opus files are built from bytes in `tmp_path` and tagged with mutagen (no
  encoder, no binary fixtures); mp3redactor's engine-free music tests moved with the code.

## 2026-11-06#01 -- Folder notes for video libraries (moved from videoredactor)

- **Notes > Create Notes works for video libraries**: `series.md` in a series folder, `about.md` in a film folder,
  from TMDB and (only when Wikidata links it to the title's IMDb id) a Wikipedia introduction, reviewed yes/no on
  the shared review page before anything is written. The engine, its rules and its tests moved from videoredactor
  unchanged (`core/video/`, `gui/video_notes.py`); music notes come with a later step.
- **The `notes` command** on the command line, with videoredactor's options (`--write`, `--kind`, `--update`,
  `--include-uncertain` and the rest). ABOUT.md documents it.
- **Films in any common container count**: `.avi`, `.mov`, `.wmv`, `.webm`, `.mpg`, `.ts` and others, not only the
  `.mp4`/`.m4v`/`.mkv` videoredactor can tag. This app only counts videos, it never opens one.
- **Notes written by videoredactor count as current**: same note format, so they are not offered for a refresh.
- **Tools > Clear Lookup Cache** works, and **Tools > Preferences** has the Create Notes switches (lookup cache,
  Wikipedia introduction).
- A refresh of an old note on a drive without a Recycle Bin (a network share) keeps the old note and reports the
  write as failed: this app has no backup-folder setting yet.
- **redactor_common 2026-11-06-01** (was 2026-11-05-01), the family's one pin: folder scans skip junctions, and
  menu items no longer pass `checked` into slots with an optional first parameter.

## 2026-11-05#01 -- redactor_common 2026-11-05-01

- **redactor_common 2026-11-05-01** (was 2026-11-04-02), the family's one pin. Undo keeps 50 steps (was 5), and
  the shared Redact engine has a dry run; neither changes anything here yet (no Redact, no undoable edits).

## 2026-11-04#02 -- redactor_common 2026-11-04-02, and tests in the repo's own venv

- **redactor_common 2026-11-04-02** (was 2026-11-04-01), the tag the other Redactors use. The family keeps one pin
  from now on.
- **The pre-push hook tests in this repo's own `.venv`**, made and kept at the pin by
  `redactor-build-tools/devenv/venv_sync.py`. With one shared install, one repo's pin broke the others' pushes.
  `tests/test_pre_push_hook.py` guards the hook; `.venv/` is ignored.

## 2026-11-04#01 -- First skeleton

The Ⅎolder Redactor starts as its own app (plan: Create Notes moves out of mp3redactor and videoredactor, and the
folder-tree clean-up joins it). Built from videoredactor's skeleton; nothing of the two jobs works yet.
- The window: File > Open Library Folder (Ctrl+Shift+O), File > Recent, a folder dropped on the window or given on
  the command line.
- The family's menu skeleton with every menu of the plan: File, Edit, View, Notes, Clean Up, Tools, Help, and the
  Ctrl+K command palette. Notes and Clean Up are shown greyed until their steps are built.
- Tools > API Keys (Discogs token, TMDB key, in the credential store), Tools > History (opt-in, off by default),
  Tools > Preferences (History on/off and Delete History, the daily update check), Help (Changelog, Credits, Check
  for Updates, About).
- The command line in the one exe, with no commands yet.
- Uses the shared lookup clients of redactor_common 2026-11-04#01 (`core/lookups/`).
