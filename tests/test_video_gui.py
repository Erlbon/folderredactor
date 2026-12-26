"""The window on a VIDEO library (window review 2026-11-10): real folders of video files, the real engine and the real write
function, recorded-shape TMDB / Wikipedia replies as the network (nothing reaches the internet). Look Up on the selected
folder, the drafts in the tree, a pick in the Match strip, the one write button. (Moved from videoredactor with the notes,
plan step 5; the `window` fixture is conftest's.)"""

import threading
import time

import pytest
from PyQt6.QtCore import Qt

from core import notes_settings
from gui.lights import LIGHT_NOTE, LIGHT_WAITING
from redactor_common.core.notes_model import Confidence
from tests.notes_gui_helpers import (  # noqa: F401 -- boxes: a fixture
    boxes, click, item, light, look_up, open_library, pump, select, tick_box, wait_rebuilt,
)
from tests.video_helpers import BREAKING_BAD, MATRIX, fake_fetchers, hit, make_movie, make_series, touch


def test_a_series_is_looked_up_shown_in_the_pane_and_written(window, tmp_path, boxes):
    library = tmp_path / "Library"
    show = make_series(library)
    look_up(window, library, fake_fetchers())
    proposal = item(window, show).proposal
    assert proposal.writable and light(window, show) == LIGHT_WAITING and tick_box(window, show) is True
    select(window, show)
    pane = window.pane
    assert pane.path_label.text() == str(show) and pane.badge.text() == "Confident"
    assert pane.state_label.text().startswith("series.md: draft")
    assert "It ran for five seasons." in pane.preview.toPlainText()
    assert pane.raw.toPlainText().startswith("---\ntitle: Breaking Bad")
    click(window.write_button)
    pump(lambda: window.tree.note_state(str(show))[1] != "", "the written note's state")
    assert (show / "series.md").read_text(encoding="utf-8") == proposal.note_text.replace("\r\n", "\n").rstrip("\n") + "\n"
    assert "status: draft" in proposal.note_text.split("---")[1] and light(window, show) == LIGHT_NOTE
    assert notes_settings.last_folder() == str(library) and notes_settings.last_media() == "video"


def multi_fetchers():
    other = hit("tv", 99, "Dark", "2017-12-01", "A German series")
    dark_two = hit("tv", 100, "Dark", "2019-01-01", "Another Dark")
    details = lambda ident, year: dict(BREAKING_BAD, id=ident, name="Dark", original_name="Dark", first_air_date=f"{year}-01-01",
                                       external_ids={"imdb_id": ""})
    return fake_fetchers(tmdb_extra=[(r"/search/tv\?.*query=Dark", {"results": [other, dark_two]}),
                                     (r"/tv/99\?", details(99, 2017)), (r"/tv/100\?", details(100, 2019))])


def test_several_folders_the_tick_rules_a_pick_in_the_strip_and_a_blocked_write(window, tmp_path, boxes):
    library = tmp_path / "Library"
    show = make_series(library)
    movie = make_movie(library)
    for episode in (1, 2):
        touch(library / "Dark" / f"Dark.S01E0{episode}.mkv")  # two TMDB titles are called Dark
    dark = library / "Dark"
    look_up(window, library, multi_fetchers())
    assert tick_box(window, show) is True and tick_box(window, movie) is True
    assert tick_box(window, dark) is None and not item(window, dark).ticked  # uncertain: no tick box at all
    select(window, dark)
    strip = window.pane.strip
    assert window.pane.strip_holder.isVisibleTo(window.pane) and strip.candidate_table.rowCount() == 2
    strip.candidate_table.selectRow(0)
    strip.candidate_table.activated.emit(strip.candidate_table.currentIndex())  # double-click / Enter builds it
    wait_rebuilt(window)
    assert item(window, dark).proposal.confidence.value == "confident" and tick_box(window, dark) is True
    blocker = show / "Series.MD"  # an existing note that appears after the lookup blocks its write, never touched
    blocker.write_text("mine\n", encoding="utf-8")
    window.actions_by_key["write_ticked"].trigger()
    assert blocker.read_text(encoding="utf-8") == "mine\n" and (movie / "about.md").is_file()
    assert boxes.said("Not written:") and "Wrote 2 notes." in window.status_bar.currentMessage()


def test_without_a_tmdb_key_it_says_so_and_looks_nothing_up(window, monkeypatch, tmp_path, boxes):
    library = tmp_path / "Library"
    make_series(library)
    from core.video.flow import Fetchers

    fetchers = Fetchers(tmdb=lambda r: pytest.fail("no request without a key"), key=None)
    monkeypatch.setattr("gui.video_notes.get_api_key", lambda: None)
    monkeypatch.setattr("core.video.tmdb.get_api_key", lambda: None)
    look_up(window, library, fetchers)
    assert boxes.said("API key") and not window.session.items


def test_nothing_to_look_up_says_why_in_the_window(window, tmp_path, boxes):
    library = tmp_path / "Library"
    show = make_series(library)
    (show / "series.md").write_text("mine\n", encoding="utf-8")
    look_up(window, library, fake_fetchers())
    assert "Nothing to look up in this folder or below: 1 folder(s) already have a note." in window.progress_label.text()
    assert not boxes


def test_the_drafts_of_a_library_are_dropped_when_another_opens_asked_first_when_ticked(window, tmp_path, boxes):
    library, other = tmp_path / "Library", tmp_path / "Other"
    make_series(library)
    other.mkdir()
    look_up(window, library, fake_fetchers())
    assert not window.open_library_folder(str(other))  # 1 ticked, answered No
    assert boxes.said("1 ticked note has not been written") and window.session.items
    boxes.yes.append("ticked note")
    assert window.open_library_folder(str(other)) and not window.session.items


def test_the_tree_offers_check_boxes_only_where_a_draft_can_be_written(window, tmp_path, boxes):
    library = tmp_path / "Library"
    make_series(library)
    open_library(window, library)
    row = window.tree.item_for(library / "Breaking Bad (2008)")
    assert not (row.flags() & Qt.ItemFlag.ItemIsUserCheckable)


class Gate:
    """A TMDB answer that waits until the test opens it."""

    def __init__(self, reply):
        self.reply, self.asked, self.open = reply, threading.Event(), threading.Event()

    def __call__(self, _url):
        self.asked.set()
        assert self.open.wait(30)
        return self.reply


def look_up_until_the_matrix(window, lib, extra=()):
    gate = Gate(MATRIX)
    open_library(window, lib)
    fetchers = fake_fetchers(tmdb_extra=[*extra, (r"/movie/603\?", gate)])
    window.notes_fetchers = lambda: fetchers
    select(window, lib)
    window.actions_by_key["look_up"].trigger()
    pump(gate.asked.is_set, "the lookup of The Matrix")
    return gate


def test_a_draft_of_the_library_open_before_is_dropped(window, tmp_path, boxes):
    """Review 2026-12-26 (3): it arrived ticked in the new library, and Write put the note in the old one."""
    make_movie(tmp_path / "Old")
    make_series(tmp_path / "New")
    gate = look_up_until_the_matrix(window, tmp_path / "Old")
    arrived = []
    window.worker.finished_job.connect(lambda *a: arrived.append(a))
    assert window.open_library_folder(str(tmp_path / "New"))
    gate.open.set()
    pump(lambda: arrived, "the end of the old lookup")
    assert not window.session.items and not window.write_button.isEnabled()


def test_a_pick_is_built_before_the_folders_still_waiting(window, tmp_path, boxes):
    """Review 2026-12-26 (8): it waited until the whole Look Up was done. A film without a year is for a person (4)."""
    film = make_movie(tmp_path / "Lib", "Aaa", "Aaa.mkv")
    make_movie(tmp_path / "Lib")
    make_movie(tmp_path / "Lib", "Zzz (2001)", "Zzz.2001.mkv")
    last = Gate({"results": []})
    gate = look_up_until_the_matrix(window, tmp_path / "Lib", [
        (r"query=Aaa", {"results": [hit("movie", 2, "Aaa", "1990-01-01")]}), (r"query=Zzz", last),
        (r"/movie/2\?", {**MATRIX, "id": 2, "title": "Aaa", "release_date": "1990-01-01"})])
    pump(lambda: item(window, film) is not None, "the first draft")
    draft = item(window, film)
    assert draft.proposal.confidence == Confidence.UNCERTAIN and "no year" in draft.proposal.reasons[-1] and not draft.ticked
    select(window, film)
    window._rebuild_current(candidate=draft.proposal.candidates[0])
    gate.open.set()
    pump(last.asked.is_set, "the last folder")
    pump(lambda: not window._rebuilding, "the picked draft", 5)
    assert item(window, film).proposal.writable and window._lookup_running
    last.open.set()
    wait_rebuilt(window)


def test_a_best_guess_is_shown_as_one(window, tmp_path, boxes):
    """Review 2026-12-26 (12): it was shown as 'Confident' and 'chosen by you'."""
    show = make_series(tmp_path / "Lib")
    two = {"results": [hit("tv", 1396, "Breaking Bad", "2008-01-20"), hit("tv", 98, "Breaking Bad", "2008-06-01")]}
    look_up(window, tmp_path / "Lib", fake_fetchers(tmdb_extra=[(r"/search/tv\?", two)]))
    window._on_tick_guesses()
    wait_rebuilt(window)
    select(window, show)
    assert item(window, show).ticked and window.pane.badge.text() == "Best guess"
    assert "best guess" in window.pane.match_summary.text()
    assert "chosen by you" not in " ".join(item(window, show).proposal.reasons)


def test_closing_does_not_wait_for_a_slow_answer(window, tmp_path, boxes):
    """Review 2026-12-26 (9): the window froze for 15 s and the program then crashed. main.py ends the process instead."""
    from gui import main_window

    make_movie(tmp_path / "Lib")
    gate = look_up_until_the_matrix(window, tmp_path / "Lib")
    started = time.perf_counter()
    assert window.close()
    assert time.perf_counter() - started < 5 and window.worker in main_window.STILL_RUNNING
    gate.open.set()
    assert window.worker.wait(10_000)
    main_window.STILL_RUNNING.clear()


def test_many_notes_are_written_with_a_progress_window_and_cancel(window, tmp_path, boxes, monkeypatch):
    """Review 2026-12-26 (10)."""
    from gui import main_window

    seen = []

    def first_only(_parent, items, step, _label, **_options):
        seen.extend(items)
        step(items[0], 0)
        return False  # Cancel after the first

    monkeypatch.setattr(main_window, "run_with_progress", first_only)
    make_series(tmp_path / "Lib")
    make_movie(tmp_path / "Lib")
    look_up(window, tmp_path / "Lib", fake_fetchers())
    window._on_write_ticked()
    assert len(seen) == 2 and len(list((tmp_path / "Lib").rglob("*.md"))) == 1
    assert len(window.session.ticked_pending()) == 1  # the other one still waits, ticked
