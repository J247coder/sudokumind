import random

import pytest

from sudokumind.board import is_solved, parse
from sudokumind.generate import LEVELS, generate, grade
from sudokumind.solvers import SOLVERS, count_solutions, solve_naive, solve_ortools

EMPTY = [0] * 81
REPEATED = parse("55" + "." * 79)
# No repeated number, yet R1C9 has no legal value (1-8 in its row, 9 in its column).
IMPOSSIBLE = parse("12345678." + "." * 8 + "9" + "." * 63)


@pytest.mark.parametrize("level", LEVELS)
def test_all_methods_agree_with_ortools(level):
    puzzle = generate(level, random.Random(level))
    assert grade(puzzle) == level
    expected = solve_ortools(puzzle).board
    for key, solve in SOLVERS.items():
        result = solve(puzzle)
        if key == "logic" and level == "expert":
            assert result.status == "stuck"
        elif result.status != "limit":
            assert result.board == expected, key


@pytest.mark.parametrize("key", SOLVERS)
@pytest.mark.parametrize("board", [REPEATED, IMPOSSIBLE])
def test_unsolvable_boards_are_rejected(key, board):
    options = {"limit": 1000} if key in ("naive", "best-first") else {}
    assert SOLVERS[key](board, **options).status in ("unsolvable", "limit")


@pytest.mark.parametrize("key", ["best-first", "csp", "agent"])
def test_unsolvable_is_proved_not_timed_out(key):
    assert SOLVERS[key](IMPOSSIBLE).status == "unsolvable"


def test_naive_stops_at_its_limit():
    result = solve_naive(EMPTY, limit=50)
    assert (result.status, result.nodes) == ("limit", 50)


def test_solvers_do_not_change_the_input():
    puzzle = generate("medium", random.Random(3))
    copy = list(puzzle)
    for solve in SOLVERS.values():
        solve(puzzle)
    assert puzzle == copy


def test_count_solutions():
    assert count_solutions(EMPTY) == 2  # stops counting at 2
    assert count_solutions(REPEATED) == 0
    assert count_solutions(generate("easy", random.Random(4))) == 1


def test_empty_board_can_be_filled():
    assert is_solved(SOLVERS["csp"](EMPTY).board)
