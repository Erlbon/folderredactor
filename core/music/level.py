"""
core/music/level.py

Is a folder that has album folders below it really an ARTIST folder? Depth alone is not enough: a "Soundtracks"
or "Games" folder holds Blade Runner (1982)/, Pulp Fiction/ ... under it and has no artist at all, a classical
library is Composer/Work (Performer)/ or Performer/Composer - Work/. The decision is made from the albums'
tags and the folder's name, never from the name alone. Pure functions (no network, no files): the engine
(core/notes_flow.py) reads the tags and asks here.

THE ARTIST TEST (what `artist_level` computes), over the folder's album folders:

  1. A folder with a collection name (Various Artists, VA, Compilations, Samplers, Soundtracks, OST, Games...)
     is a COLLECTION: about.md, never artist.md.
  2. Albums tagged album-artist "Various Artists" are set aside; if nothing is left the folder is a COLLECTION.
  3. Each remaining album has one artist KEY: its album-artist tag (else its most common artist tag), folded
     (case, accents, punctuation, '&' = 'and'), a leading 'The ' dropped, a 'feat. ...' part dropped.
  4. The folder name gets the same key. An album AGREES when its key equals the folder's key, or the first-named
     artist of one equals the other's ('A & B' / 'A feat. B': the collaboration folder keeps its full name).
  5. All albums agree  -> ARTIST. At least 70% agree -> ARTIST (the odd one is named in the reasons).
     Albums with no artist tag at all -> ARTIST (nothing contradicts it; the discography match decides later).
  6. Some agree, fewer than 70%  -> UNCLEAR.
  7. None agrees:
       - the albums share ONE artist that is not the folder name -> UNCLEAR (the folder is named after something
         else: a series, a label, a composer);
       - the albums' composer tags all equal the folder name while the artists differ -> UNCLEAR (classical:
         composer or performer?);
       - the albums' artists differ from each other (the Soundtracks case) -> COLLECTION.

UNCLEAR and COLLECTION both come with `suggested` levels for the review page: artist / genre-collection / skip.
"""

from __future__ import annotations

import difflib
import re
import unicodedata
from dataclasses import dataclass, field

from core.music.local import LocalAlbum, VARIOUS_ARTIST_NAMES, fold_name, is_collection_name, is_composer_name, is_generic_name, lookup_name
from core.music.numbers import compare_key

LEVEL_ARTIST = "artist"
LEVEL_COLLECTION = "collection"
LEVEL_UNCLEAR = "unclear"
LEVEL_ALBUM = "album"
LEVEL_GENRE = "genre"

SUGGEST_ARTIST = "artist"
SUGGEST_ALBUM = "album"
SUGGEST_COLLECTION = "genre-collection"
SUGGEST_SKIP = "skip"

_FEAT = re.compile(r"\s+(?:feat\.?|ft\.?|featuring|with)\s+.*$", re.IGNORECASE)
_SPLIT = re.compile(r"\s+(?:&|and|feat\.?|ft\.?|featuring|with|x|vs\.?|/|\+)\s+|\s*,\s*", re.IGNORECASE)
_THE = re.compile(r"^(the)\s+")


@dataclass
class LevelDecision:
    level: str
    reasons: list[str] = field(default_factory=list)
    suggested: list[str] = field(default_factory=list)  # levels the review page may offer, best first
    composer: bool = False  # an ARTIST level that is a classical composer: the albums are by performers, Wikipedia identifies him/her

    @property
    def clear(self) -> bool:
        return self.level != LEVEL_UNCLEAR


def split_collab(name: str) -> list[str]:
    """['A', 'B'] from 'A & B' / 'A feat. B' / 'A, B' (the first-named artist first)."""
    return [p.strip() for p in _SPLIT.split(name or "") if p.strip()]


def artist_key(name: str) -> str:
    """The comparable form of an artist name (see the module text, step 3)."""
    return _THE.sub("", compare_key(_FEAT.sub("", name or "")))


def _first_key(name: str) -> str:
    parts = split_collab(name)
    return artist_key(parts[0]) if parts else ""


def names_agree(a: str, b: str) -> bool:
    ka, kb = artist_key(a), artist_key(b)
    if not ka or not kb:
        return False
    if ka.replace(" ", "") == kb.replace(" ", ""):  # 't.A.T.u.' = 'Tatu', 'P!nk' = 'Pnk' spacing and punctuation only
        return True
    return ka == kb or _first_key(a) == kb or ka == _first_key(b) or (_first_key(a) == _first_key(b) and bool(_first_key(a)))


def related_names(a: str, b: str) -> bool:
    """One artist under two names, probably: one name's words are all in the other ('Postmodern Jukebox' / 'Scott Bradlee's
    Postmodern Jukebox'), they share a word of five letters or more ('Polly Jean Harvey' / 'PJ Harvey'), or their letters are
    close ('Pink' / 'P!nk'). Only a hint that the folder is that artist's: the discography match still has to verify it."""
    ka, kb = artist_key(a), artist_key(b)
    if not ka or not kb:
        return False
    ta, tb = set(ka.split()), set(kb.split())
    if ta <= tb or tb <= ta or any(len(t) >= 5 and t in tb for t in ta):
        return True
    return difflib.SequenceMatcher(None, ka.replace(" ", ""), kb.replace(" ", "")).ratio() >= 0.6


def is_various(album: LocalAlbum) -> bool:
    return fold_name(album.album_artist) in VARIOUS_ARTIST_NAMES


def album_artist_name(album: LocalAlbum) -> str:
    return album.album_artist or (album.track_artists[0] if album.track_artists else "")


def _other_script(a: str, b: str) -> bool:
    """One name is Latin letters only, the other has none ('Leningrad' / 'Ленинград'): a spelling, not a different artist."""
    def latin(text: str) -> bool:
        return bool(re.search(r"[A-Za-z]", text or ""))

    def other(text: str) -> bool:
        return any(c.isalpha() and not c.isascii() and not "LATIN" in unicodedata.name(c, "") for c in text or "")

    return (latin(a) and not other(a) and other(b) and not latin(b)) or (latin(b) and not other(b) and other(a) and not latin(a))


def artist_level(folder_name: str, albums: list[LocalAlbum], raw_name: str = "") -> LevelDecision:
    """ARTIST, COLLECTION or UNCLEAR for a folder with these album folders (the module text lists the steps). `raw_name` is
    the folder's own name (with its life span, which `folder_name` has lost): a composer folder is an ARTIST level whatever
    the tags say, flagged `composer` so that Wikipedia, not a discography of performers' albums, identifies it."""
    decision = _artist_level(folder_name, albums, raw_name)
    if decision.level == LEVEL_ARTIST and not decision.composer and is_composer_name(raw_name or folder_name):
        decision.composer = True
        decision.reasons.append(f"'{raw_name or folder_name}' carries a life span: a classical composer")
    return decision


def _artist_level(folder_name: str, albums: list[LocalAlbum], raw_name: str = "") -> LevelDecision:
    """ARTIST, COLLECTION or UNCLEAR for a folder with these album folders (the module text lists the steps)."""
    if is_collection_name(folder_name):
        return LevelDecision(LEVEL_COLLECTION, [f"'{folder_name}' is a collection name, not an artist"],
                             [SUGGEST_COLLECTION, SUGGEST_SKIP])
    considered = [a for a in albums if not is_various(a)]
    various = len(albums) - len(considered)
    if albums and not considered:
        return LevelDecision(LEVEL_COLLECTION, ["every album is by 'Various Artists'"], [SUGGEST_COLLECTION, SUGGEST_SKIP])
    tagged = [(a, album_artist_name(a)) for a in considered if album_artist_name(a)]
    if not tagged:
        return LevelDecision(LEVEL_ARTIST, ["the albums have no artist tags: the discography match decides"],
                             [SUGGEST_ARTIST, SUGGEST_COLLECTION, SUGGEST_SKIP])
    agreeing = [(a, n) for a, n in tagged if names_agree(folder_name, n)]
    share = len(agreeing) / len(tagged)
    keys = {artist_key(n) for _a, n in tagged}
    note = f" ({various} 'Various Artists' album(s) set aside)" if various else ""
    if share >= 0.7:
        odd = [f"{a.folder_name}: {n}" for a, n in tagged if (a, n) not in agreeing]
        reasons = [f"{len(agreeing)} of {len(tagged)} albums are tagged '{folder_name}'{note}"]
        if odd:
            reasons.append("tagged otherwise: " + "; ".join(odd))
        return LevelDecision(LEVEL_ARTIST, reasons, [SUGGEST_ARTIST, SUGGEST_COLLECTION, SUGGEST_SKIP])
    if is_composer_name(raw_name or folder_name):
        names = sorted({n for _a, n in tagged})
        return LevelDecision(
            LEVEL_ARTIST, [f"'{folder_name}' carries a life span: a composer folder, the albums are by performers "
                           f"({', '.join(names[:4])}{', ...' if len(names) > 4 else ''}); Wikipedia identifies the composer"],
            [SUGGEST_ARTIST, SUGGEST_COLLECTION, SUGGEST_SKIP], composer=True)
    if agreeing:
        return LevelDecision(
            LEVEL_UNCLEAR, [f"level unclear: only {len(agreeing)} of {len(tagged)} albums are tagged '{folder_name}'"],
            [SUGGEST_ARTIST, SUGGEST_COLLECTION, SUGGEST_SKIP])
    composers = {artist_key(c) for a in considered for c in a.composers[:1] if c}
    if composers == {artist_key(folder_name)} and len(keys) > 1:
        return LevelDecision(
            LEVEL_UNCLEAR, [f"level unclear: the folder is named like the composer, the albums are by different "
                            f"performers ({', '.join(sorted({n for _a, n in tagged})[:4])})"],
            [SUGGEST_ARTIST, SUGGEST_COLLECTION, SUGGEST_SKIP])
    if len(keys) == 1:
        only = tagged[0][1]
        if _other_script(folder_name, only):
            return LevelDecision(
                LEVEL_ARTIST, [f"every album is tagged '{only}', the folder is named '{folder_name}': the same name in another "
                               f"script is possible, the discography match decides"],
                [SUGGEST_ARTIST, SUGGEST_COLLECTION, SUGGEST_SKIP])
        if not is_generic_name(folder_name) and related_names(folder_name, only):
            # 'Pink' holding P!nk's albums, 'Polly Jean Harvey' holding PJ Harvey's: the folder is that artist under another
            # name (a nickname, a longer or shorter form). The discography match decides, searching for both names.
            return LevelDecision(
                LEVEL_ARTIST, [f"every album is tagged '{only}', the folder is named '{folder_name}': the same artist under "
                               f"another name is likely, the discography match decides"],
                [SUGGEST_ARTIST, SUGGEST_COLLECTION, SUGGEST_SKIP])
        return LevelDecision(
            LEVEL_UNCLEAR, [f"level unclear: the albums are all by '{only}', not '{folder_name}'"],
            [SUGGEST_COLLECTION, SUGGEST_ARTIST, SUGGEST_SKIP])
    names = sorted({n for _a, n in tagged})
    return LevelDecision(
        LEVEL_COLLECTION, [f"the albums are by different artists ({', '.join(names[:4])}"
                           + (", ..." if len(names) > 4 else "") + f"), none named '{folder_name}'"],
        [SUGGEST_COLLECTION, SUGGEST_ARTIST, SUGGEST_SKIP])


_OST_TITLE = re.compile(
    r"\b(soundtrack|ost|original (?:motion picture|film|game|tv|television|series|cast|score|video game)\b.*|"
    r"(?:film|movie|game|tv) score|music from)\b",
    re.IGNORECASE,
)
_OST_STRIP = re.compile(
    r"\s*[-:(\[]?\s*\b(?:original\s+(?:motion\s+picture|film|game|tv|television|series|video\s+game)?\s*"
    r"(?:soundtrack|score|recording)|soundtrack|ost|music\s+from\s+the\s+(?:motion\s+picture|film|series))\b[\])]?\s*$",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# The layout line (about.md's `layout:`, read by Pluteus: docs/library-layout.md)
# ---------------------------------------------------------------------------

# Names of a level between a genre and its artists that sorts the artists by country or region ('1.5 - Hip-hop/Norway/
# Artist/Album'): English and Norwegian names and the usual short forms, folded. Only the WORD of the layout line depends
# on it ('country/artist/album' or 'genre/artist/album'): Pluteus counts the levels, the word is for people.
COUNTRY_NAMES = frozenset(fold_name(n) for n in (
    "Afghanistan", "Albania", "Algeria", "Angola", "Argentina", "Armenia", "Australia", "Austria", "Azerbaijan", "Bangladesh",
    "Belarus", "Belgium", "Benin", "Bolivia", "Bosnia", "Brazil", "Bulgaria", "Burkina Faso", "Cameroon", "Canada", "Cape Verde",
    "Chile", "China", "Colombia", "Congo", "Costa Rica", "Croatia", "Cuba", "Cyprus", "Czech Republic", "Czechia", "Denmark",
    "Dominican Republic", "Ecuador", "Egypt", "England", "Estonia", "Ethiopia", "Faroe Islands", "Finland", "France", "Gambia",
    "Georgia", "Germany", "Ghana", "Greece", "Greenland", "Guinea", "Haiti", "Hungary", "Iceland", "India", "Indonesia", "Iran",
    "Iraq", "Ireland", "Israel", "Italy", "Ivory Coast", "Jamaica", "Japan", "Kazakhstan", "Kenya", "Korea", "South Korea",
    "Latvia", "Lebanon", "Lithuania", "Luxembourg", "Madagascar", "Mali", "Malaysia", "Mexico", "Moldova", "Mongolia",
    "Morocco", "Mozambique", "Netherlands", "Holland", "New Zealand", "Nigeria", "Northern Ireland", "Norway", "Pakistan",
    "Palestine", "Peru", "Philippines", "Poland", "Portugal", "Puerto Rico", "Romania", "Russia", "Scotland", "Senegal",
    "Serbia", "Sierra Leone", "Slovakia", "Slovenia", "Somalia", "South Africa", "Spain", "Sweden", "Switzerland", "Syria",
    "Taiwan", "Tanzania", "Thailand", "Trinidad", "Tunisia", "Turkey", "Uganda", "Ukraine", "United Kingdom", "United States",
    "Uruguay", "Venezuela", "Vietnam", "Wales", "Zambia", "Zimbabwe",
    "UK", "GB", "Great Britain", "Britain", "US", "USA", "America", "U.S.A.", "U.K.",
    "Norge", "Sverige", "Danmark", "Finland", "Island", "Tyskland", "Frankrike", "Spania", "Italia", "Nederland", "Storbritannia",
    "Russland", "Polen", "Hellas", "Japan", "Kina", "Sør-Afrika", "Østerrike", "Sveits", "Belgia", "Irland", "Skottland",
    "Africa", "Asia", "Europe", "Latin America", "South America", "North America", "Oceania", "Middle East", "Caribbean",
    "Scandinavia", "Nordic", "Norden", "Afrika", "Europa", "Latin-Amerika", "Sør-Amerika", "Nord-Amerika", "Skandinavia",
    "Other", "Others", "International", "World", "Misc",
))
_REGION_ONLY = frozenset(fold_name(n) for n in ("Other", "Others", "International", "World", "Misc"))


def level_word(names: list[str], groupings: bool) -> str:
    """The word for a level between a folder and its artists: 'letter' when every folder of it is an alphabetical grouping
    (`groupings`, decided by the caller), 'country' when the folders are named after countries or regions, else 'genre'
    (sub-genres: 'Rock/Punk/Artist/Album')."""
    if groupings:
        return "letter"
    folded = [fold_name(lookup_name(n)) for n in names]
    if folded and all(f in COUNTRY_NAMES for f in folded) and not all(f in _REGION_ONLY for f in folded):
        return "country"
    return "genre"


def layout_sentence(layout: str) -> str:
    """One plain line about a layout, for a note that has nothing else to say: 'Sorted by first letter, one folder per artist.'"""
    words = [w for w in (layout or "").split("/") if w]
    if not words:
        return ""
    parts = {"letter": "sorted by first letter", "country": "sorted by country", "genre": "sorted by genre"}
    said = [parts[w] for w in words[:-2] if w in parts]
    said.append("one folder per artist" if "artist" in words else "one folder per album")
    text = ", ".join(said)
    return text[0].upper() + text[1:] + "."


def is_soundtrack_like(title: str, genres: list[str], parent_name: str = "") -> bool:
    """A folder that looks like a film / game / series soundtrack: a title that says so, a Genre tag of
    'Soundtrack', or a parent folder named like a soundtrack collection."""
    if _OST_TITLE.search(title or ""):
        return True
    if any("soundtrack" in fold_name(g) or fold_name(g) in ("ost", "score") for g in genres):
        return True
    return "soundtrack" in fold_name(parent_name) or fold_name(parent_name) in ("ost", "osts", "film music", "game music")


def work_title(title: str) -> str:
    """The film / game / series an album title names: 'Blade Runner (Original Motion Picture Soundtrack)' ->
    'Blade Runner'."""
    stripped = _OST_STRIP.sub("", title or "").strip(" -:([")
    return stripped or (title or "").strip()
