"""
core/music/local.py

The LOCAL side of the music folder notes: which folders of a library are at the artist level and which at the album
level (docs/library-layout.md of Pluteus: Music/Artist/Album (Year)/01 Song.mp3), which of them still lack a note of our
own, and what the folder actually holds (the albums, the files, their tags). Moved from mp3redactor (plan step 7): a
music file is now any of core/music/tags.py's AUDIO_EXTENSIONS (MP3, FLAC, M4A, Ogg, Opus), read through mutagen.

Qt-free. Finding the targets only lists directories (cheap, no tags are read); `read_artist` / `read_album` read
the tags of one target's files when its proposal is built.

The layout rule, in short:
  - album folder  = has music files directly in it (or in CD1/Disc 2 sub-folders) and no album folders below it; a BOX SET
                    (Box/Disc 1 - .../[1953] - Album/songs: disc folders that hold album folders) is one album too;
  - artist folder = has at least one album folder directly below it (loose music files beside them are ignored);
  - genre folder  = has at least one ARTIST folder directly below it and is not itself an artist or album folder,
                    and is not the library root (the folder the scan started from, when it recurses), or is an
                    underscore grouping folder (_Name: a grouping, not a series/artist, like in the comics layout).
                    The levels are decided by depth from the audio files, never by a folder's name: Artist/Album has no
                    genre level, Genre/Artist/Album has one. A folder ABOVE letter, country or sub-genre folders
                    ('0 - Bands/H/<Band>', '1.5 - Hip-hop/Norway/<Artist>') is a genre folder too (2026-11-08: its about.md
                    carries the `layout:` line Pluteus reads), except the folder the scan started from when that is a
                    library root (a generic name, or a folder of genres);
  - every about.md says the levels below it (folder_layout: 'letter/artist/album', 'artist/album', 'album'...);
  - anything else (a folder of scans) is neither: it gets no note.
"""

from __future__ import annotations

import glob
import os
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Optional

from redactor_common.core.long_paths import literal, needs_literal
from core.music.tags import AudioTags, is_audio_name
from redactor_common.core.notes import NoteState, existing_note, existing_sidecar, note_status, parse_front_matter
from redactor_common.core.temp_names import is_app_temp_name

KIND_ARTIST = "artist"
KIND_ALBUM = "album"
KIND_GENRE = "genre"  # a folder above the artists (Music/Genre/Artist/Album): its note is about.md
KINDS = (KIND_ARTIST, KIND_ALBUM)  # what "both" means
ALL_KINDS = (KIND_ARTIST, KIND_ALBUM, KIND_GENRE)
NOTE_KIND_OF = {KIND_ARTIST: "artist", KIND_ALBUM: "album", KIND_GENRE: "about"}  # the note file's kind

_DISC_FOLDER = re.compile(r"^(cd|disc|disk|dvd)\s*[-_. ]?\s*\d+\b", re.IGNORECASE)
_YEAR_SUFFIX = re.compile(r"\s*[\(\[]\s*((?:1[89]|20)\d{2})\s*[\)\]]\s*$")
# Folder names that are a place to keep music in, not an artist.
GENERIC_FOLDER_NAMES = frozenset({
    "music", "musik", "musikk", "mp3", "mp3s", "audio", "songs", "library", "various artists", "various", "va",
    "compilations", "compilation", "soundtracks", "soundtrack", "unknown artist", "unknown", "incoming",
    "downloads", "new", "misc", "singles",
    # a place that holds the artists, not a genre or an artist: a folder you choose by this name is a library root
    "bands", "band", "artists", "media", "albums", "archive", "collection",
})
# Of those, the names of a folder that sorts the artists or albums below the library root ('780 - Music/0 - Bands/H/<Band>'):
# no genre to look up, but its about.md is where Pluteus reads how the folders below are arranged (a layout-only note).
LAYOUT_ONLY_NAMES = frozenset({"bands", "band", "artists", "albums"})
LIBRARY_ROOT_MESSAGE = (
    "This folder looks like a library root, not a genre: nothing to write here. "
    "Choose the genre folder itself or one level lower.")


# ---------------------------------------------------------------------------
# Names
# ---------------------------------------------------------------------------

_YEAR_PREFIX = re.compile(r"^\s*\[?\s*((?:1[89]|20)\d{2})\s*\]?\s*[-\u2013\u2014.]\s+(?=.*[^\W\d_])")  # no ':' ('1984: For the Love of Big Brother' is a title)


def split_year(folder_name: str) -> tuple[str, str]:
    """('Vienna', '1980') from 'Vienna (1980)' (also [1980]) or '1980 - Vienna'; the name as lookup_name() cleans it
    (numbering prefixes gone) and '' without a year."""
    match = _YEAR_SUFFIX.search(folder_name)
    if match:
        return lookup_name(folder_name[: match.start()].strip()), match.group(1)
    lead = _YEAR_PREFIX.match(folder_name)
    if lead:
        return lookup_name(folder_name[lead.end():].strip()), lead.group(1)
    return lookup_name(folder_name.strip()), ""


# A numbering prefix in front of a real name: '1.61 - Ska', '780 - Music', '0 - Bands', '02. Name', '[1981] - Name',
# '[1981] Name', '#12 - Name', '1.61. Ska' (NOT '1984: Title' and NOT a bare '#1 Record': those numbers are part of the title). Digits and dots (in brackets, or after '#') FOLLOWED BY A SEPARATOR and then a name
# with a letter in it. '1975', '10cc', '311', '2 Unlimited', '3 Doors Down' and '5 Seconds of Summer' have no separator after
# their number, so they stay as they are.
_LETTER_AHEAD = r"(?=.*[^\W\d_])"
_NUMBERING = (
    # '[1685 - 1750] - Johann Sebastian Bach': a life span in brackets in front of a composer's name (also '[1937 - dd]')
    re.compile(r"^\s*\[\s*\d{4}\s*[-–—]\s*(?:\d{2,4}|dd|now|present)?\s*\]\s*(?:[-–—]\s+)?" + _LETTER_AHEAD, re.IGNORECASE),
    re.compile(r"^\s*(?:\[\s*\d[\d.]*\s*\]|\d+(?:\.\d+)*\.?)\s*[-\u2013\u2014]\s+" + _LETTER_AHEAD),
    re.compile(r"^\s*\d+(?:\.\d+)*\.\s+" + _LETTER_AHEAD),
    re.compile(r"^\s*\[\s*\d[\d.]*\s*\]\s+" + _LETTER_AHEAD),
    re.compile(r"^\s*#\s*\d+\s*[-–—.]\s+" + _LETTER_AHEAD),  # '#12 - Name'; a bare '#1 Record' is a title
)
_YEAR_RANGE = re.compile(r"\s*[(\[]\s*\d{4}\s*[-\u2013\u2014]\s*(?:\d{4}|dd|now|present)?\s*[)\]]\s*$", re.IGNORECASE)  # 'dd' = the library's open end: 'Pearl Jam (1990 - dd)'


_LIFE_SPAN = re.compile(r"[\[(]\s*((?:1[0-9]|20)\d{2})\s*[-–—]\s*((?:1[0-9]|20)\d{2}|dd|now|present)?\s*[\])]", re.IGNORECASE)


def life_span(folder_name: str) -> tuple[str, str]:
    """('1685', '1750') from '[1685 - 1750] - Johann Sebastian Bach' or 'Joseph Haydn [1732 - 1809]'; the death year is ''
    for the library's open end ('[1937 - dd]': a living composer). ('', '') when the name carries no life span."""
    match = _LIFE_SPAN.search(folder_name or "")
    if not match:
        return "", ""
    end = match.group(2) or ""
    return match.group(1), end if end.isdigit() else ""


def is_composer_name(folder_name: str) -> bool:
    """A folder named with a life span of a person born before 1950 ('[1685 - 1750] - Johann Sebastian Bach', 'Joseph Haydn
    [1732 - 1809]', '[1937 - dd]'): the library's way of naming a classical composer. A band's years ('Pearl Jam (1990 - dd)')
    are later and never count."""
    if re.match(r"\s*\d+\.\d+", folder_name or ""):  # '3.096 - Romantic (1820-1920)': a Dewey / PCDM class with its era, no person
        return False
    born, died = life_span(folder_name)
    if not born or int(born) > 1950:
        return False
    return not died or int(died) - int(born) >= 15


def lookup_name(folder_name: str) -> str:
    """The name a folder stands for, for every lookup and for the note's title: numbering / Dewey prefixes ('1.61 - Ska',
    '780 - Music', '02. Name', '[1981] - Name', '#12 - Name') and a trailing year range ('Marvel (1961-2012)') taken off. Only
    when a real name is left (a letter in it): a name that is only a number, or that would become empty, is returned as it
    is. The folder keeps its own name for paths and display; this is only what is searched for and written as the title."""
    text = (folder_name or "").strip()
    cleaned = text
    for pattern in _NUMBERING:
        match = pattern.match(cleaned)
        if match:
            rest = cleaned[match.end():]
            if rest[:1].islower():  # '1984 - of Big Brother': what is left is a continuation, not a name: the number is the title's
                break
            cleaned = rest
            break
    cleaned = _YEAR_RANGE.sub("", cleaned).strip()
    return cleaned if re.search(r"[^\W\d_]", cleaned) else text


def fold_name(text: str) -> str:
    """A name for comparing: accents and case gone, '&' as 'and', punctuation and spacing collapsed. Letters of every script
    stay ('Дачники' is 'дачники', not nothing: the albums of a Russian band are matched by their Cyrillic titles)."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold().replace("&", " and ")
    return re.sub(r"[\W_]+", " ", text).strip()  # letters and digits of ANY script stay (Cyrillic, Greek, CJK ...)


# Folders that hold many artists' work: a COLLECTION (about.md level), never an artist (artist.md).
COLLECTION_NAMES = frozenset({
    "various artists", "various", "va", "compilations", "compilation", "samplers", "sampler", "soundtracks",
    "soundtrack", "ost", "osts", "games", "game music", "film music", "movie soundtracks", "diverse",
    "verschiedene interpreten",
})
VARIOUS_ARTIST_NAMES = frozenset({"various artists", "various", "va", "v a", "diverse", "verschiedene interpreten"})


def is_collection_name(name: str) -> bool:
    """A collection folder name, raw or cleaned of its numbering ('2 - Various Artists')."""
    return any(fold_name(n.lstrip("_")) in COLLECTION_NAMES for n in {name, lookup_name(name)})


def is_generic_name(name: str) -> bool:
    """A place-to-keep-music name, raw or cleaned of its numbering ('780 - Music', '0 - Bands'). A drive root or a
    network share root (D: or //server/Music) has no folder name at all: it is a place too, never an artist or genre
    to write a note for."""
    if not (name or "").strip():
        return True
    return any(fold_name(n) in GENERIC_FOLDER_NAMES for n in {name, lookup_name(name)})


# An ALPHABETICAL GROUPING folder (Bands/D/<Band>/<Album>): a single letter or digit, '#', a range such as 'A-C',
# 'A - F', '0-9', 'Aa-Az', or a bucket name. It only organises artist folders: it gets no note and no proposal and is
# listed in the scan summary ('skipped: alphabetical grouping'). Only a folder that sits ABOVE artist folders counts
# (a band really called 'D' or 'X' that holds albums is an artist folder).
GROUPING_BUCKET_NAMES = frozenset({"misc", "other", "others", "various"})
_GROUPING_RANGE = re.compile(r"^([0-9A-Za-zÀ-ɏ]{1,3})\s*[-‐-―]\s*([0-9A-Za-zÀ-ɏ]{1,3})$")
GROUPING_REASON = "alphabetical grouping"


def _is_grouping_range(text: str) -> bool:
    """'A-C', 'a - c', '0-9', '0-F', '10-19' and the two-letter 'Aa-Az' / 'Ba-Bf' (same first letter, the second one rising,
    same case form). NOT 'Lo-Fi', 'Go-Go', 'Hi-Fi', 'A-ha', 'AC-DC', 'Bo-Ba' (genres and bands: review 2026-10-16): both ends
    must be a single character (a letter or a digit, the letters in one case), digits only, or that two-letter form."""
    match = _GROUPING_RANGE.match(text)
    if not match:
        return False
    a, b = match.group(1), match.group(2)
    if a.isdigit() and b.isdigit():
        return len(a) == len(b) and int(a) < int(b)
    if len(a) == 1 and len(b) == 1:
        letters = [c for c in (a, b) if c.isalpha()]
        if len(letters) == 2 and (a.isupper() != b.isupper()):
            return False  # 'A-c'
        return a.casefold() < b.casefold() if letters or a.isdigit() == b.isdigit() else a.isdigit() and b.isalpha()
    if len(a) == 2 and len(b) == 2 and a.isalpha() and b.isalpha():
        same_form = (a[0].isupper(), a[1].isupper()) == (b[0].isupper(), b[1].isupper())
        return same_form and a[0].casefold() == b[0].casefold() and a[1].casefold() < b[1].casefold()
    return False


def is_alphabetical_grouping(name: str) -> bool:
    """Case-insensitive, trailing punctuation ignored ('D', 'd.', '#', 'A-C', 'A - C', '0-9', 'Aa-Az', 'Misc')."""
    for text in dict.fromkeys([(name or "").strip(), lookup_name(name or "")]):  # raw, then without its numbering
        stripped = text.rstrip(" .,:;!") or text
        if len(stripped) == 1 and (stripped.isalnum() or stripped == "#"):
            return True
        if _is_grouping_range(stripped) or fold_name(stripped) in GROUPING_BUCKET_NAMES:
            return True
    return False


# ---------------------------------------------------------------------------
# Folders
# ---------------------------------------------------------------------------

def is_own_folder(entry: os.DirEntry) -> bool:
    """A real sub-folder: not a symbolic link and not a Windows junction, which may lead out of the library or round in it."""
    return entry.is_dir(follow_symlinks=False) and not entry.is_junction()


def _entries(folder: Path) -> tuple[list[Path], list[Path]]:
    """(music files, sub-folders) directly in `folder`, natural name order. Linked folders are not followed,
    the app's own leftovers and hidden names are skipped."""
    files: list[Path] = []
    dirs: list[Path] = []
    try:
        with os.scandir(literal(folder)) as entries:  # also 'R.E.M.' (a name ending in a dot: core/long_paths.py)
            for entry in entries:
                if entry.name.startswith("."):
                    continue
                try:
                    if is_own_folder(entry):
                        dirs.append(Path(folder) / entry.name)
                    elif is_audio_name(entry.name) and not is_app_temp_name(entry.name):
                        files.append(Path(folder) / entry.name)
                except OSError:
                    continue
    except OSError:
        return [], []
    key = lambda p: [int(t) if t.isdigit() else t.casefold() for t in re.split(r"(\d+)", p.name)]  # noqa: E731
    return sorted(files, key=key), sorted(dirs, key=key)


# A YEAR ALBUM: a folder whose name starts with a year in brackets ('[2006] - Name', '[2004.04.20] - Name', '[2018-03-02] - Name')
# is always an album, and every sub-folder of it is one of its discs whatever it is called ('Bonus Disc', '1979-1983 Volume One',
# 'Live at the Fillmore March 16 2004', a lone 'Remixes' that holds the songs). Erlend's decision 2C, 2026-11-21.
_YEAR_ALBUM_NAME = re.compile(r"^\s*\[\s*(?:1[89]|20)\d{2}(?:[.\-]\d{1,2}){0,2}(?:\s*[-–—]\s*(?:(?:1[89]|20)\d{2}|dd))?\s*\]")  # also a year range: '[1968 - 1972] - Title'
# Disc names besides CD1 / Disc 2, for a folder without a year: they count only when every music sub-folder is disc-like.
_WIDE_DISC = re.compile(
    r"^(?:bonus\s+(?:disc|disk|cd|dvd)\b|part\s*\d+\b)"
    r"|\b(?:volume|vol\.?)\s*(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|i{1,3}|iv|vi{0,3}|ix|x)\s*$",
    re.IGNORECASE)


def is_year_album_name(name: str) -> bool:
    # '[1685 - 1750] - Johann Sebastian Bach' is a composer's life span, not the year range of a record
    return bool(_YEAR_ALBUM_NAME.match(name or "")) and not is_composer_name(name or "")


def _is_year_album(folder: Path) -> bool:
    return is_year_album_name(folder.name) and _has_audio_below(folder, 3)


def _wide_disc_name(child: str, parent: str) -> bool:
    """'Bonus Disc', 'Part 2', '... Volume One', or the album's own name with or without a number after it
    ('Way Hap Ultimate Rarities 1' in 'Way Hap Ultimate Rarities')."""
    if _WIDE_DISC.search(child):
        return True
    title = fold_name(split_year(parent)[0])
    name = fold_name(child)
    return bool(title) and (name == title or re.fullmatch(re.escape(title) + r" \d{1,2}", name) is not None)


def _disc_children(folder: Path) -> list[Path]:
    """The sub-folders of `folder` that are its discs (music in them or not): every sub-folder of a year album; else the
    CD1 / Disc 2 ones, plus the wider disc names when no other sub-folder holds music."""
    dirs = _entries(folder)[1]
    if is_year_album_name(folder.name):
        return dirs
    strict = [d for d in dirs if _DISC_FOLDER.match(d.name)]
    rest = [d for d in dirs if d not in strict]
    wide = [d for d in rest if not is_year_album_name(d.name) and _wide_disc_name(d.name, folder.name)]
    if wide and not any(_is_album_like(d) for d in rest if d not in wide):
        return strict + wide
    return strict


def disc_folders(folder: Path) -> list[Path]:
    """The disc sub-folders of `folder` (CD1 / Disc 2, and see _disc_children) that hold music files."""
    return [d for d in _disc_children(folder) if _entries(d)[0]]


def box_discs(folder: Path) -> list[Path]:
    """The disc folders of a BOX SET (Box/Disc 1 - .../[1953] - Album/songs): disc-named sub-folders with no music files of
    their own but folders of music files inside. The box is one album (its note is album.md, which is what makes Pluteus show
    it as one album with the songs two folders down); the disc folders and the albums inside them are not albums of their own."""
    out = []
    for disc in _entries(folder)[1]:
        if _DISC_FOLDER.match(disc.name):
            files, inner = _entries(disc)
            if not files and any(_entries(d)[0] for d in inner):
                out.append(disc)
    return out


def album_files(folder: Path) -> list[Path]:
    """Every music file of an album folder: the ones directly in it, then those of its disc folders, then (a box set) those
    of the albums inside its disc folders."""
    files, _ = _entries(folder)
    for disc in disc_folders(folder):
        files += _entries(disc)[0]
    for disc in box_discs(folder):
        for inner in _entries(disc)[1]:
            files += _entries(inner)[0]
    return files


def _is_album_like(folder: Path) -> bool:
    files, _dirs = _entries(folder)
    return bool(files) or _is_year_album(folder) or bool(disc_folders(folder)) or bool(box_discs(folder))


def album_children(folder: Path) -> list[Path]:
    """The sub-folders of `folder` that are album folders (disc folders are not albums of their own)."""
    discs = _disc_children(folder)
    # a folder with loose songs that also holds albums is an artist (singles next to the albums), not an album of this folder
    return [d for d in _entries(folder)[1] if d not in discs and _is_album_like(d) and (_is_year_album(d) or not album_children(d))]


def album_folder_of(file: str | os.PathLike) -> Path:
    """The album folder a music file belongs to: its folder, or the folder above when that is a disc sub-folder ('Disc 2',
    'Bonus Disc', anything inside a year album)."""
    parent = Path(file).parent
    if _DISC_FOLDER.match(parent.name) or is_year_album_name(parent.parent.name) or parent in _disc_children(parent.parent):
        return parent.parent
    if _DISC_FOLDER.match(parent.parent.name) and parent.parent in box_discs(parent.parent.parent):
        return parent.parent.parent  # Box/Disc 1/Album/song: the box is the album
    return parent


def _is_letter_grouping(folder: Path) -> bool:
    """A letter / range / bucket folder ('R', 'A-C', '#') with more artist folders in it than anything else: a grouping, even
    when a few of the bands in it keep their songs loose (Erlend's decision 1A, 2026-11-21). A band really called 'X' that
    holds its albums is not one."""
    if not is_alphabetical_grouping(folder.name):
        return False
    children = _entries(folder)[1]
    return bool(children) and sum(classify(c) == KIND_ARTIST for c in children) * 2 > len(children)


def classify(folder: Path) -> str:
    """'artist', 'album' or '' (see the module text). A year album is an album whatever is inside it; a letter grouping is
    neither."""
    if _is_year_album(folder):
        return KIND_ALBUM
    if _is_letter_grouping(folder):
        return ""
    albums = album_children(folder)
    if albums:
        # more artist folders than albums in it: a folder of bands, a few of them with their songs loose ('Rock/Rammsund'),
        # not an artist whose sorting folders ('Bootlegs') hold more albums
        discs = _disc_children(folder)
        others = [d for d in _entries(folder)[1] if d not in albums and d not in discs]
        if others and sum(classify(d) == KIND_ARTIST for d in others) > len(albums):
            return ""
        return KIND_ARTIST
    return KIND_ALBUM if _is_album_like(folder) else ""


# ---------------------------------------------------------------------------
# Finding the targets
# ---------------------------------------------------------------------------

@dataclass
class Target:
    """One folder that should get a note."""

    folder: Path
    kind: str  # KIND_ARTIST / KIND_ALBUM
    parent_name: str = ""  # the folder above (the artist, in the library layout), a hint for an album
    update: Optional["NoteState"] = None  # set when the folder has an older note of ours to refresh (scan include_outdated)
    # A genre-level folder with a generic name ('0 - Bands' above its letter folders): no genre to look up, its about.md only
    # says how the folders below are arranged (the layout line Pluteus reads) under a heading.
    layout_only: bool = False
    # An about.md that is there but has no `layout:` line: the line to add to its front matter, nothing else changes (with
    # `update`, the note as it was looked at; written only on a yes, like a refresh).
    amend_layout: str = ""

    @property
    def note_kind(self) -> str:
        """The kind of note file this level gets (a genre folder gets about.md)."""
        return NOTE_KIND_OF[self.kind]

    @property
    def note_file_name(self) -> str:
        return f"{self.note_kind}.md"

    @property
    def label(self) -> str:
        return self.folder.name


@dataclass
class Skipped:
    folder: Path
    kind: str
    reason: str
    state: str = ""  # with scan(include_outdated=True): the existing note's state (core: redactor_common STATE_*)


@dataclass
class ScanResult:
    targets: list[Target] = field(default_factory=list)
    skipped: list[Skipped] = field(default_factory=list)
    groupings: list[Skipped] = field(default_factory=list)  # alphabetical grouping folders: no note, no proposal
    library_root: bool = False  # a folder the scan started from was left out as a generic place name / a grouping
    missing: list[str] = field(default_factory=list)  # arguments that named nothing
    other_level: list[tuple[Path, str]] = field(default_factory=list)  # a folder the scan started from that is a level (album, artist, genre) that was not asked for

    def wrong_level_message(self, option_hint: str = "") -> str:
        """'' normally. When nothing was found and the folder the scan started from is an album / artist / genre folder of a kind
        that was not asked for: says so (an album folder given to the default --kind artist is not 'a library root')."""
        if self.targets or self.skipped or self.groupings or self.missing or not self.other_level:
            return ""
        folder, kind = self.other_level[0]
        word = {"album": "an album", "artist": "an artist", "genre": "a genre"}.get(kind, f"a {kind}")
        return f"This is {word} folder ('{folder.name}'), and {kind} notes were not asked for" + (f": {option_hint}" if option_hint else ".")

    @property
    def only_a_library_root(self) -> bool:
        """Nothing to write, and the reason is the folder itself: it is empty, or a generic place / grouping (a library
        root), not that its folders already have notes. The message is LIBRARY_ROOT_MESSAGE."""
        if self.targets or self.missing:
            return False
        has_notes = any(s.reason.startswith("already has") for s in self.skipped)
        return not has_notes and (self.library_root or not (self.skipped or self.groupings))


def _resolve_roots(paths: Iterable[str | os.PathLike]) -> tuple[list[Path], list[str]]:
    roots: list[Path] = []
    missing: list[str] = []
    seen: set[str] = set()

    def add(path: Path) -> None:
        key = os.path.normcase(str(path) if needs_literal(path) else str(path.resolve()))  # resolve() cuts a trailing dot
        if key not in seen:
            seen.add(key)
            roots.append(path)

    for argument in paths:
        text = os.fspath(argument)
        if os.path.lexists(text) or os.path.lexists(literal(text)):
            matches = [text]
        elif any(c in text for c in "*?["):
            matches = sorted(glob.glob(text))
        else:
            matches = []
        if not matches:
            missing.append(text)
            continue
        for match in matches:
            path = Path(match if os.path.isabs(match) else os.path.abspath(match))  # abspath would cut 'R.E.M.' to 'R.E.M'
            if os.path.isdir(literal(path)):
                add(path)
            elif is_audio_name(path.name):
                add(path.parent)  # a file stands for the folder it lives in
            else:
                missing.append(match)
    return roots, missing


def _has_audio_below(folder: Path, depth: int = 4) -> bool:
    files, dirs = _entries(folder)
    return bool(files) or (depth > 1 and any(_has_audio_below(d, depth - 1) for d in dirs))


def classify_level(folder: Path, is_root: bool = False, include_subfolders: bool = True) -> str:
    """classify() plus the genre level: 'genre', 'artist', 'album' or ''. An underscore folder with audio
    anywhere below it is a grouping (genre/about level) whatever else it looks like. Otherwise a folder with
    artist folders directly below it is a genre folder. The folder a scan STARTS from is judged like any other: it gets
    its own note when it is eligible (a generic place name such as Music or Bands, and an alphabetical grouping, never
    get one: scan() leaves them out and says it looked like a library root)."""
    if folder.name.startswith("_") and _has_audio_below(folder):
        return KIND_GENRE
    kind = classify(folder)
    if kind:
        return kind
    if any(classify(child) == KIND_ARTIST for child in _entries(folder)[1]):
        return KIND_GENRE
    if _above_artists(folder, 2):
        # above letter / country / sub-genre folders: its about.md carries the layout Pluteus reads. Not the folder a scan
        # started from when that is a library root: a generic name, or a folder that holds genres ('Music/Rock, Pop, ...')
        if not is_root:
            return KIND_GENRE
        layout = folder_layout(folder)
        if layout and not layout.startswith("genre/") and not is_generic_name(folder.name.lstrip("_")):
            return KIND_GENRE
    return ""


def _above_artists(folder: Path, depth: int) -> bool:
    """Some folder below `folder` that is no level itself has artist folders directly inside it (0 - Bands/H/<Band>,
    1.5 - Hip-hop/Norway/<Artist>), at most `depth` such levels down. Stops at the first one found."""
    for child in _entries(folder)[1]:
        if classify(child):
            continue
        if any(classify(g) == KIND_ARTIST for g in _entries(child)[1]):
            return True
        if depth > 1 and _above_artists(child, depth - 1):
            return True
    return False


def folder_layout(folder: Path, depth: int = 3) -> str:
    """The `layout:` line of the about.md of a genre or collection folder (Pluteus: docs/library-layout.md): the levels below
    it down to the album, 'artist/album' for artist folders inside it, 'album' for album folders inside it (a collection),
    'letter/artist/album' above alphabetical groupings, 'country/artist/album' above country folders, 'genre/...' above
    sub-genres. '' when it cannot be said: nothing below, or the folders below are arranged differently from each other
    (a nearer about.md says it for each of them then). Folder structure only, no tags."""
    from core.music.level import level_word  # noqa: PLC0415 -- level imports this module

    if classify(folder) == KIND_ALBUM:
        return ""  # an album (a box set's disc folders are not artists)
    children = _entries(folder)[1]
    kinds = [classify(c) for c in children]
    if KIND_ARTIST in kinds:
        return "artist/album"
    if KIND_ALBUM in kinds:
        return "album"
    if depth <= 1:
        return ""
    below = [(c, folder_layout(c, depth - 1)) for c in children]
    below = [(c, layout) for c, layout in below if layout]
    if not below or len({layout for _c, layout in below}) != 1:
        return ""
    names = [c.name for c, _layout in below]
    word = level_word(names, all(is_alphabetical_grouping(n) for n in names))
    return f"{word}/{below[0][1]}"


SORTING_REASON = "a sorting folder inside an artist folder"
_IN_ARTIST = "artist"  # walk(): the folder above is an artist folder
_IN_LETTER = "letter"  # walk(): the folder above is a letter grouping


def scan(
    paths: Iterable[str | os.PathLike], include_subfolders: bool = True, kinds: Iterable[str] = KINDS,
    include_outdated: bool = False, on_folder: Optional[Callable[[Path], None]] = None,
) -> ScanResult:
    """The folders under `paths` (folders, music files, wildcards) that are at the artist or album level and
    have no note of our own yet. `on_folder(folder)` is called for every folder walked into (progress; it may raise to
    stop the scan, which then raises that exception).

    A folder with an artist.md / author.md / series.md / album.md / about.md of ANY letter case is skipped
    (`skipped`, with the file's name): Pluteus shows the first of those, so a new one would hide the person's
    own. .nfo / .opf sidecars do not count. With `include_subfolders` False only the named folders themselves
    are looked at (their children are still examined to tell an artist folder from an album folder).

    `include_outdated` (default OFF): a folder whose existing note is OUR note of the right kind in the state
    'outdated-untouched' (stamped, an older format, nobody edited it) or 'legacy' (written by the first releases, no
    stamp) becomes a target with `update` set, to be refreshed on request. 'edited', 'foreign' and 'current' notes are
    never targets: they are in `skipped` with their state, so the summary can say they were left alone."""
    from core.music.render import CURRENT_NOTE_FORMAT  # noqa: PLC0415 -- render imports this module

    wanted = set(kinds)
    result = ScanResult()
    roots, result.missing = _resolve_roots(paths)
    root_keys = {os.path.normcase(str(r)) for r in roots}
    seen: set[str] = set()

    def consider(folder: Path, kind: str) -> None:
        key = os.path.normcase(str(folder))
        if key in seen:
            return
        if kind not in wanted and not (kind == KIND_ARTIST and is_collection_name(folder.name)):
            if key in root_keys:
                result.other_level.append((folder, kind))
            return
        seen.add(key)
        if kind == KIND_GENRE and is_alphabetical_grouping(folder.name):
            result.groupings.append(Skipped(folder, kind, GROUPING_REASON))
            result.library_root = result.library_root or key in root_keys
            return
        if kind == KIND_ARTIST and is_collection_name(folder.name):
            kind = KIND_GENRE  # 'Various Artists', 'Soundtracks'...: a collection, its note is about.md
            if kind not in wanted:
                return
        layout_only = False
        if kind in (KIND_ARTIST, KIND_GENRE) and is_generic_name(folder.name.lstrip("_")) and not is_collection_name(folder.name):
            # a generic name below the library root ('0 - Bands' above H/, A-C/...) still gets the about.md Pluteus reads the
            # layout from; the folder the scan started from is the library root and gets nothing
            layout_only = (kind == KIND_GENRE and key not in root_keys and fold_name(lookup_name(folder.name)) in LAYOUT_ONLY_NAMES
                           and bool(folder_layout(folder)))
            if not layout_only:
                result.skipped.append(Skipped(folder, kind, f"'{folder.name or folder}' is not a {kind} folder name"))
                result.library_root = result.library_root or key in root_keys
                return
        found = existing_note(literal(folder))
        if found and include_outdated and KIND_GENRE in wanted and Path(found).name.lower() == "about.md":
            state = note_status(found, CURRENT_NOTE_FORMAT)
            if not (kind == KIND_GENRE and state.replaceable):  # a refresh of an older note of ours writes the line anyway
                amend = missing_layout(folder, state)
                if amend:
                    result.targets.append(Target(folder, KIND_GENRE, parent_name=lookup_name(folder.parent.name), update=state,
                                                 layout_only=layout_only, amend_layout=amend))
                    return
        if found:
            if include_outdated and Path(found).name.lower() == f"{NOTE_KIND_OF[kind]}.md":
                state = note_status(found, CURRENT_NOTE_FORMAT)
                if state.replaceable:
                    result.targets.append(Target(folder, kind, parent_name=lookup_name(folder.parent.name), update=state))
                    return
                result.skipped.append(Skipped(folder, kind, f"already has {Path(found).name} ({state.kind})", state.kind))
                return
            result.skipped.append(Skipped(folder, kind, f"already has {Path(found).name}"))
            return
        result.targets.append(Target(folder, kind, parent_name=lookup_name(folder.parent.name), layout_only=layout_only))

    def walk(folder: Path, is_root: bool = False, above: str = "") -> None:
        if on_folder is not None:
            on_folder(folder)
        kind = classify_level(folder, is_root, True)
        if kind == KIND_GENRE and is_composer_name(folder.name):
            kind = KIND_ARTIST  # 'Vivaldi/RV 012 .../<album by a performer>': the composer's work folders sort below the composer
        if above == _IN_ARTIST and kind in (KIND_ARTIST, KIND_GENRE):
            # 'Big Black/Bootlegs', 'Beautiful South/Singles': a sorting folder of the artist above, no note; what is in it
            # is still the artist's (Erlend's decision 3B, 2026-11-21)
            result.skipped.append(Skipped(folder, kind, SORTING_REASON))
            for child in _entries(folder)[1]:
                walk(child, above=_IN_ARTIST)
            return
        if above == _IN_LETTER and kind == KIND_ALBUM and not _is_year_album(folder):
            kind = KIND_ARTIST  # 'R/Rammsund' with its songs loose: the band, not a record (decision 4B, 2026-11-21)
        if kind:
            consider(folder, kind)
        if kind == KIND_ALBUM:
            return  # nothing below an album folder is a note level
        if kind == KIND_ARTIST:
            below = _IN_ARTIST
        elif kind == KIND_GENRE and is_alphabetical_grouping(folder.name):
            below = _IN_LETTER
        else:
            below = ""
        for child in _entries(folder)[1]:
            walk(child, above=below)

    for root in roots:
        if include_subfolders:
            walk(root, True)
        else:
            kind = classify_level(root, True, False)
            if kind:
                consider(root, kind)
    return result


def missing_layout(folder: Path, state: NoteState) -> str:
    """The layout line an existing about.md lacks: folder_layout(folder) when its front matter has no `layout:` key (or there
    is no front matter at all), '' when it has one (the person's word stands), when the layout cannot be said, or when the
    front matter is not clean enough to add a line to safely (it starts with '---' but does not parse)."""
    text = state.text
    if not text and state.path:
        try:
            text = Path(state.path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ""
    from core.note_amend import with_front_matter_line  # noqa: PLC0415

    if "layout" in parse_front_matter(text)[0] or with_front_matter_line(text, "layout", "x") is None:
        return ""
    return folder_layout(folder)


# ---------------------------------------------------------------------------
# What the folders hold
# ---------------------------------------------------------------------------

@dataclass
class LocalTrack:
    path: Path
    title: str = ""
    track: Optional[int] = None
    disc: Optional[int] = None
    seconds: Optional[float] = None
    artist: str = ""
    albumartist: str = ""
    album: str = ""
    year: str = ""
    composer: str = ""
    genre: str = ""
    load_error: str = ""

    @property
    def name(self) -> str:
        return self.path.name


@dataclass
class LocalAlbum:
    folder: Path
    title: str = ""  # from the folder name, without ' (Year)'
    year: str = ""  # folder name first, else the tags
    tag_titles: list[str] = field(default_factory=list)  # the album tag(s), most common first
    artist: str = ""  # album-artist / artist tag, most common
    tracks: list[LocalTrack] = field(default_factory=list)
    album_artist: str = ""  # the album-artist tag alone, most common
    track_artists: list[str] = field(default_factory=list)  # the artist tags, most common first
    composers: list[str] = field(default_factory=list)
    genres: list[str] = field(default_factory=list)
    box: bool = False  # a box set: its albums sit in disc folders (box_discs), the box is the one album

    @property
    def folder_name(self) -> str:
        return self.folder.name

    @property
    def track_count(self) -> int:
        return len(self.tracks)

    @property
    def titles(self) -> list[str]:
        """Every name this album goes by locally (folder title, then the tags'), de-duplicated by folded form."""
        out: list[str] = []
        for title in [self.title, *self.tag_titles]:
            if title and fold_name(title) not in [fold_name(t) for t in out]:
                out.append(title)
        return out


@dataclass
class LocalArtist:
    folder: Path
    name: str = ""  # the folder name
    tag_names: list[str] = field(default_factory=list)  # artist / album-artist tags, most common first
    albums: list[LocalAlbum] = field(default_factory=list)
    loose_tracks: int = 0  # music files directly in the artist folder (singles, no album folder)
    sampled: bool = False  # True: only some of the tags were read (read_artist with max_albums / files_per_album)

    @property
    def names(self) -> list[str]:
        out: list[str] = []
        for name in [self.name, *self.tag_names]:
            if name and fold_name(name) not in [fold_name(n) for n in out]:
                out.append(name)
        return out


@dataclass
class LocalGenre:
    folder: Path
    name: str = ""
    artists: list[tuple[Path, int]] = field(default_factory=list)  # (artist folder, number of album folders)
    albums: list[tuple[Path, int]] = field(default_factory=list)  # (album folder, number of files): a collection


def read_genre(folder: Path) -> LocalGenre:
    """The artist folders directly under a genre folder and how many albums each holds (folder structure only:
    no tags are read for a genre note)."""
    artists = []
    for child in _entries(folder)[1]:
        albums = album_children(child)
        if albums:
            artists.append((child, len(albums)))
    albums = [(child, len(album_files(child))) for child in album_children(folder)]
    return LocalGenre(folder=folder, name=lookup_name(folder.name.lstrip("_").strip()), artists=artists, albums=albums)


def _leading_int(text: str) -> Optional[int]:
    match = re.match(r"\s*(\d+)", text or "")
    return int(match.group(1)) if match else None


def _common(values: Iterable[str]) -> list[str]:
    """The distinct non-empty values, most frequent first (compared by folded form, first spelling kept)."""
    counts: Counter = Counter()
    spelling: dict[str, str] = {}
    for value in values:
        value = (value or "").strip()
        key = fold_name(value)
        if key:
            counts[key] += 1
            spelling.setdefault(key, value)
    return [spelling[k] for k, _n in counts.most_common()]


Loader = Callable[[list[Path]], list[AudioTags]]
TAG_WORKERS = 4  # tags are read by this many threads: on a network share the time is waiting, not work


def default_loader(paths: list[Path]) -> list[AudioTags]:
    """The tags of `paths`, in order. Four files at a time from a handful of files on (waiting for a share overlaps)."""
    from core.music.tags import load_files

    paths = list(paths)
    if len(paths) < TAG_WORKERS:
        return load_files(paths)
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=TAG_WORKERS, thread_name_prefix="notes-tags") as pool:
        return list(pool.map(lambda path: load_files([path])[0], paths))


def album_from_tags(folder: Path, files: list[AudioTags]) -> LocalAlbum:
    """The LocalAlbum of a folder from the tags already read of (some of) its files."""
    tracks = []
    for tags in files:
        tracks.append(LocalTrack(
            path=Path(tags.path), title=tags.title, track=_leading_int(tags.track), disc=_leading_int(tags.discnumber),
            seconds=tags.duration_seconds, artist=tags.artist, albumartist=tags.albumartist, album=tags.album,
            year=tags.year, composer=getattr(tags, "composer", "") or "", genre=getattr(tags, "genre", "") or "",
            load_error=tags.load_error or "",
        ))
    title, year = split_year(folder.name)
    tag_titles = _common(t.album for t in tracks)
    tag_years = [y for y in (str(_leading_int(t.year) or "") for t in tracks) if len(y) == 4]
    artist = (_common(t.albumartist for t in tracks) or _common(t.artist for t in tracks) or [""])[0]
    return LocalAlbum(
        folder=folder, title=title, year=year or (Counter(tag_years).most_common(1)[0][0] if tag_years else ""),
        tag_titles=tag_titles, artist=artist, tracks=tracks,
        album_artist=(_common(t.albumartist for t in tracks) or [""])[0],
        track_artists=_common(t.artist for t in tracks), composers=_common(t.composer for t in tracks),
        genres=_common(t.genre for t in tracks),
    )


def read_album(folder: Path, loader: Optional[Loader] = None) -> LocalAlbum:
    """The album folder's files and tags."""
    loader = loader or default_loader
    album = album_from_tags(folder, loader(album_files(folder)))
    if box_discs(folder):
        # A box set: its title is the box's (the folder name, 'Artist - ' in front of it dropped when that is the artist folder
        # above), not the album tags of the albums inside it, which would match one of those albums instead of the box.
        album.box = True
        artist, sep, rest = album.title.partition(" - ")
        if sep and rest.strip() and fold_name(artist) == fold_name(lookup_name(folder.parent.name)):
            album.title = rest.strip()
        if len(album.tag_titles) > 1:
            album.tag_titles = []
            album.year = split_year(folder.name)[1]  # the years of the albums inside are not the box's
    return album


def read_artist(
    folder: Path, loader: Optional[Loader] = None, max_albums: Optional[int] = None,
    files_per_album: Optional[int] = None,
) -> LocalArtist:
    """The artist folder, its album folders and their tags. With `max_albums` / `files_per_album` only a SAMPLE of the tags
    is read: the first files of the first albums (all of them in ONE call of the loader, so a pooled reader works on all
    at once); the other albums are listed by their folder names alone (title and year from the name, no tags, no tracks),
    and `sampled` says so."""
    loader = loader or default_loader
    children = album_children(folder)
    read_these = children if max_albums is None else children[:max_albums]
    sampled = max_albums is not None and len(children) > max_albums
    file_lists = []
    for child in read_these:
        files = album_files(child)
        if files_per_album is not None and len(files) > files_per_album:
            files, sampled = files[:files_per_album], True
        file_lists.append(files)
    everything = [f for files in file_lists for f in files]
    loaded = loader(everything) if everything else []
    albums = []
    if len(loaded) == len(everything):
        position = 0
        for child, files in zip(read_these, file_lists):
            albums.append(album_from_tags(child, loaded[position:position + len(files)]))
            position += len(files)
    else:  # a loader that drops files: one call per album, as before
        albums = [album_from_tags(child, loader(files)) for child, files in zip(read_these, file_lists)]
    for child in children[len(read_these):]:  # the rest: names only
        title, year = split_year(child.name)
        albums.append(LocalAlbum(folder=child, title=title, year=year))
    names = _common(a.artist for a in albums) if albums else []
    return LocalArtist(folder=folder, name=lookup_name(folder.name), tag_names=names, albums=albums,
                       loose_tracks=len(_entries(folder)[0]), sampled=sampled)


def sidecar_for(folder: Path) -> Optional[str]:
    """An artist.nfo / album.nfo / metadata.opf in the folder (any case): a source of text, never a note."""
    return existing_sidecar(folder)
