from pathlib import Path

import pytest

from sudokumind.exams import find_clashes, greedy_timetable, load, make_timetable, share_people

DATA = load(Path(__file__).parent.parent / "data" / "exams.json")


def test_timetable_is_complete_and_valid():
    timetable, _ = make_timetable(DATA)
    assert set(timetable) == set(DATA["courses"])
    assert find_clashes(DATA, timetable) == []


def test_greedy_leaves_an_exam_without_a_place():
    timetable = greedy_timetable(DATA)
    assert find_clashes(DATA, timetable) == []
    assert len(timetable) < len(DATA["courses"])


@pytest.mark.parametrize("slot", DATA["slots"])
@pytest.mark.parametrize("room", DATA["rooms"])
def test_repair_after_a_room_closes(slot, room):
    old, _ = make_timetable(DATA)
    new, _ = make_timetable(DATA, closed={(slot, room)}, keep=old)
    assert new and find_clashes(DATA, new) == []
    assert (slot, room) not in new.values()


def test_nothing_moves_when_nothing_closes():
    old, _ = make_timetable(DATA)
    assert make_timetable(DATA, keep=old)[0] == old


def test_impossible_timetable_is_reported():
    everything = {(slot, room) for slot in DATA["slots"] for room in DATA["rooms"]}
    assert make_timetable(DATA, closed=everything)[0] is None


def test_shared_teacher_counts_as_a_clash():
    assert share_people(DATA, "Statistics", "Linear Algebra")


def test_checker_finds_bad_timetables():
    timetable, _ = make_timetable(DATA)
    timetable["Statistics"] = timetable["Linear Algebra"]
    assert "Statistics and Linear Algebra" in find_clashes(DATA, timetable)
