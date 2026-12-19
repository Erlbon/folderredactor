"""Classical composer folders ('[1685 - 1750] - Johann Sebastian Bach') and the PCDM period folders ('3.094 - Baroque
(1600-1750)'): the name with its life span, the composer level (albums by performers), the Wikipedia check by life span, and
the period articles named by their PCDM code. Network is faked; an unexpected URL fails the test."""

import pytest

from core.music.flow import Confidence, Fetchers, PCDM_PERIOD_ARTICLES, build_proposals, pcdm_period_code, scan
from core.music.level import LEVEL_ARTIST, artist_level, is_composer_name
from core.music.local import ALL_KINDS, KIND_ARTIST, KIND_GENRE, life_span, lookup_name
from tests.music_helpers import FakeFetch, make_mp3

BACH_PAGE = {
    "type": "standard", "title": "Johann Sebastian Bach", "description": "German composer (1685-1750)",
    "extract": "Johann Sebastian Bach (31 March 1685 - 28 July 1750) was a German composer and musician of the late Baroque period.",
    "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Johann_Sebastian_Bach"}},
}
BACH_NAMESAKE = {  # a namesake: same name, wrong years
    "type": "standard", "title": "Johann Bach", "description": "German composer (1604-1673)",
    "extract": "Johann Bach (1604 - 1673) was a German composer.",
    "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Johann_Bach"}},
}
BAROQUE_PAGE = {
    "type": "standard", "title": "Baroque music", "description": "Style of Western art music",
    "extract": "Baroque music is the period or dominant style of Western classical music composed from about 1600 to 1750.",
    "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Baroque_music"}},
}


def bach_library(tmp_path, folder="[1685 - 1750] - Johann Sebastian Bach"):
    base = tmp_path / folder
    make_mp3(base / "Brandenburg Concertos" / "01 Concerto 1.mp3", "Concerto 1", "Academy of St Martin", "Brandenburg Concertos", 1, "1980")
    make_mp3(base / "Cello Suites" / "01 Prelude.mp3", "Prelude", "Pablo Casals", "Cello Suites", 1, "1936")
    return base


def wiki_fetchers(*routes):
    return Fetchers(mb=FakeFetch([(r"ws/2/", {"artists": [], "release-groups": []})]), wiki=FakeFetch([*routes, (r"search/title", {"pages": []}), (r"page/summary/", None)]), discogs=None)


def one_proposal(root, fetchers, kind=KIND_ARTIST):
    [target] = [t for t in scan([root], kinds=ALL_KINDS).targets if t.kind == kind]
    [proposal] = build_proposals([target], fetchers)
    return proposal


# -- the pure parts ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("folder, name, born, died", [
    ("[1685 - 1750] - Johann Sebastian Bach", "Johann Sebastian Bach", "1685", "1750"),
    ("Joseph Haydn [1732 - 1809]", "Joseph Haydn", "1732", "1809"),
    ("[1937 - dd] - Philip Glass", "Philip Glass", "1937", ""),
    ("[1940 - 1990] - Julius Eastman", "Julius Eastman", "1940", "1990"),
])
def test_a_composer_folder_name_is_the_name_and_its_life_span(folder, name, born, died):
    assert lookup_name(folder) == name
    assert life_span(folder) == (born, died)
    assert is_composer_name(folder)


@pytest.mark.parametrize("folder", [
    "Pearl Jam (1990 - dd)",                   # a band's years are later than 1950
    "[1968 - 1972] - Some Album",              # an album with a year range
    "3.096 - Romantic (1820-1920)",            # a PCDM class with its era is no person
    "Ultravox", "[1724] - BWV 245",
])
def test_other_names_with_years_are_no_composers(folder):
    assert not is_composer_name(folder)


def test_a_year_range_with_a_short_end_year_is_an_album_title():
    assert lookup_name("[1796 - 98] - Die Schöpfung") == "Die Schöpfung"
    assert life_span("[1796 - 98] - Die Schöpfung") == ("", "")


def test_pcdm_period_codes():
    assert pcdm_period_code("3.094 - Baroque (1600-1750)") == "3.094"
    assert pcdm_period_code("3.098. Contemporary") == "3.098"
    assert pcdm_period_code("3.0941 - something") == "" and pcdm_period_code("3.099 - x") == "" and pcdm_period_code("Baroque") == ""
    assert set(PCDM_PERIOD_ARTICLES) == {f"3.09{i}" for i in range(1, 9)}


def test_albums_by_performers_do_not_make_a_composer_folder_unclear(tmp_path):
    base = bach_library(tmp_path)
    [target] = [t for t in scan([tmp_path], kinds=ALL_KINDS).targets if t.kind == KIND_ARTIST]
    from core.music.local import read_artist

    local = read_artist(target.folder)
    plain = artist_level(local.name, local.albums)  # without the raw name there is no life span: still the old answer
    assert plain.level != LEVEL_ARTIST and not plain.composer
    decision = artist_level(local.name, local.albums, raw_name=base.name)
    assert decision.level == LEVEL_ARTIST and decision.composer


# -- the composer note -------------------------------------------------------------------------------------------

def test_composer_is_confident_when_the_article_carries_the_life_span(tmp_path):
    bach_library(tmp_path)
    fetchers = wiki_fetchers(
        (r"search/title\?q=Johann\+Sebastian\+Bach", {"pages": [{"title": "Johann Sebastian Bach", "description": "German composer"}]}),
        (r"page/summary/Johann_Sebastian_Bach", BACH_PAGE))
    p = one_proposal(tmp_path, fetchers)
    assert p.confidence == Confidence.CONFIDENT and p.level == LEVEL_ARTIST and p.sources == ["wikipedia"]
    assert fetchers.mb.urls == []  # identified by Wikipedia: MusicBrainz is never asked
    assert "title: Johann Sebastian Bach" in p.note_text and "years: 1685-1750" in p.note_text and "late Baroque" in p.note_text


def test_composer_note_keeps_the_folder_spelling_as_title(tmp_path):
    bach_library(tmp_path, folder="[1685 - 1750] - Johan Sebastian Bach")  # the library spells it differently
    fetchers = wiki_fetchers(
        (r"search/title\?q=Johan\+Sebastian\+Bach", {"pages": [{"title": "Johann Sebastian Bach", "description": "German composer"}]}),
        (r"page/summary/Johann_Sebastian_Bach", BACH_PAGE))
    p = one_proposal(tmp_path, fetchers)
    assert p.confidence == Confidence.CONFIDENT
    assert "title: Johan Sebastian Bach" in p.note_text and "title: Johann Sebastian Bach" not in p.note_text
    assert "wikipedia.org/wiki/Johann_Sebastian_Bach" in p.note_text  # the source still names Wikipedia's page
    assert any("keeps the folder's spelling" in r for r in p.reasons)


def test_composer_with_the_wrong_years_is_not_written(tmp_path):
    bach_library(tmp_path)
    fetchers = wiki_fetchers(
        (r"search/title\?q=Johann\+Sebastian\+Bach", {"pages": [{"title": "Johann Bach", "description": "German composer"}]}),
        (r"page/summary/Johann_Bach", BACH_NAMESAKE))
    p = one_proposal(tmp_path, fetchers)
    assert p.confidence != Confidence.CONFIDENT and not p.note_text  # the namesake is never written
    assert any("life span" in r for r in p.reasons)


def test_work_folders_below_a_composer_are_not_artists(tmp_path):
    base = bach_library(tmp_path)
    kinds = {(t.kind, t.folder.name) for t in scan([tmp_path], kinds=ALL_KINDS).targets}
    assert ("artist", base.name) in kinds and ("artist", "Cello Suites") not in kinds


# -- the period folders ------------------------------------------------------------------------------------------

def test_a_period_folder_uses_the_article_its_pcdm_code_names(tmp_path):
    period = tmp_path / "3.094 - Baroque (1600-1750)"
    make_mp3(period / "Albinoni" / "Adagio (1990)" / "01 Adagio.mp3", "Adagio", "Albinoni", "Adagio", 1, "1990")
    fetchers = wiki_fetchers((r"page/summary/Baroque_music", BAROQUE_PAGE))
    [target] = [t for t in scan([period], kinds=(KIND_GENRE,)).targets if t.folder == period]
    [p] = build_proposals([target], fetchers)
    assert p.confidence == Confidence.CONFIDENT and "Baroque_music" in p.note_text
    assert not any("search/title" in u for u in fetchers.wiki.urls)  # named by the code, never searched for
