import random

from sudokumind.board import is_solved, parse
from sudokumind.generate import generate
from sudokumind.logic import deduce, get_candidates, naked_pair, naked_single, pointing
from sudokumind.solvers import solve_csp


def test_naked_single():
    board = parse("12345678." + "." * 72)
    step = naked_single(get_candidates(board))
    assert (step.cell, step.value) == (8, 9)


def test_pointing_removes_from_the_rest_of_the_row():
    # 7 can only be in row 1 inside box 1
    cands = {0: {7, 1}, 1: {7, 2}, 5: {7, 3}, 40: {7, 8}}
    step = pointing(cands)
    assert step.removed == [(5, 7)]


def test_naked_pair_removes_from_the_rest_of_the_unit():
    cands = {0: {1, 2}, 4: {1, 2}, 8: {1, 2, 3}}
    assert naked_pair(cands).removed == [(8, 1), (8, 2)]


def test_rules_are_always_right():
    """Every conclusion of the rules must agree with the true solution."""
    rng = random.Random(1)
    for level in ("medium", "hard", "expert"):
        puzzle = generate(level, rng)
        truth = solve_csp(puzzle).board
        _, _, steps = deduce(puzzle)
        for step in steps:
            if step.cell is not None:
                assert truth[step.cell] == step.value
            assert all(truth[cell] != value for cell, value in step.removed)


def test_easy_puzzle_is_solved_by_rules():
    board, cands, _ = deduce(generate("easy", random.Random(2)))
    assert is_solved(board) and not cands
