"""Make new puzzles with exactly one solution, and grade how hard they are."""

import random

from .logic import deduce
from .solvers import count_solutions, sudoku_csp

LEVELS = ("easy", "medium", "hard", "expert")


def full_grid(rng):
    """A random finished Sudoku: solve an empty board with shuffled values."""
    def order(cell, domains):
        values = sorted(domains[cell])
        rng.shuffle(values)
        return values

    answer = sudoku_csp([0] * 81).solve(order)
    return [answer[cell] for cell in range(81)]


def dig(board, clues, rng):
    """Empty random cells while the solution stays unique, down to `clues` clues."""
    board = list(board)
    left = 81
    for cell in rng.sample(range(81), 81):
        if left <= clues:
            break
        kept, board[cell] = board[cell], 0
        if count_solutions(board) == 1:
            left -= 1
        else:
            board[cell] = kept
    return board


def grade(board):
    """Grade a puzzle by the hardest rule needed, not by its number of clues."""
    _, cands, steps = deduce(board)
    if cands:
        return "expert"  # the rules get stuck: search is required
    used = {step.rule for step in steps}
    if used & {"pointing", "naked pair"}:
        return "hard"
    return "medium" if "hidden single" in used else "easy"


def generate(level, rng=None):
    """Make one puzzle of the wanted level."""
    rng = rng or random.Random()
    clues = {"easy": 40, "medium": 32}.get(level, 0)
    while True:
        board = dig(full_grid(rng), clues, rng)
        if grade(board) == level:
            return board
