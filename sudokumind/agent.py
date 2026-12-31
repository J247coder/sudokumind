"""The Sudoku agent: it perceives, decides and acts in a loop.

PEAS
  Performance: solve correctly, explain as many cells as possible, guess rarely
  Environment: a 9x9 board (fully observable, deterministic, static, discrete)
  Actuators:   place a number, cross out candidates, start a search, stop
  Sensors:     read the board and the candidates of each empty cell
"""

from . import logic
from .board import find_conflicts, name
from .logic import Step
from .solvers import count_solutions, solve_csp, sudoku_csp


class SudokuAgent:
    def __init__(self, board):
        self.board = list(board)
        self.cands = logic.get_candidates(self.board)
        self.nodes = 0
        self.log = []  # every Step taken, in order

    def perceive(self):
        """Look at the board and name the situation."""
        if find_conflicts(self.board) or not all(self.cands.values()):
            return "contradiction", None
        if not self.cands:
            return "finished", None
        step = logic.next_step(self.cands)
        return ("rule applies", step) if step else ("rules stuck", None)

    def run(self):
        """Repeat perceive -> decide -> act until there is a final status."""
        while True:
            situation, step = self.perceive()
            if situation == "finished":
                return "solved"
            if situation == "contradiction":
                return "unsolvable"
            if situation == "rule applies":
                logic.apply_step(self.board, self.cands, step)
                self.log.append(step)
            else:
                return self.search()

    def search(self):
        """Last resort: give the smaller remaining problem to the CSP solver."""
        csp = sudoku_csp(self.board, self.cands)
        answer = csp.solve()
        self.nodes = csp.nodes
        if answer is None:
            return "unsolvable"
        for cell in sorted(self.cands):
            self.board[cell] = answer[cell]
            self.log.append(Step("search", f"{name(cell)} = {answer[cell]} was found by search: "
                                 "the simple rules were stuck.", cell, answer[cell]))
        self.cands = {}
        return "solved"


def get_hint(board):
    """Return (steps, message): the reasoning that leads to the next number.

    The last step places a number. Earlier ones are eliminations it depends on.
    """
    problems = find_conflicts(board)
    if problems:
        return [], "The board breaks a rule: " + "; ".join(problems) + "."
    if 0 not in board:
        return [], "The board is already complete."
    solutions = count_solutions(board)
    if solutions == 0:
        return [], "This board cannot be solved. At least one number on it is wrong."
    if solutions > 1:
        return [], "This board has more than one solution, so no single next number is certain."

    work, cands, chain = list(board), logic.get_candidates(board), []
    while True:
        step = logic.next_step(cands)
        if step is None:
            # Stuck: reveal the cell with the fewest candidates.
            cell = min(cands, key=lambda c: len(cands[c]))
            value = solve_csp(board).board[cell]
            return [Step("search", f"{name(cell)} is {value}. The simple rules cannot prove this, "
                         "so it was found by search.", cell, value)], "Hint found by search."
        chain.append(step)
        if step.cell is not None:
            return chain, "Hint found by logic."
        logic.apply_step(work, cands, step)
