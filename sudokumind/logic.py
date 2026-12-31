"""Rule-based reasoning: solve like a careful human and explain every step.

Knowledge base:  candidates[cell] = the numbers still possible in that cell.
Rules (easiest first), each of the form IF ... THEN ...:
  1. naked single   IF a cell has one candidate        THEN place it
  2. hidden single  IF a number fits one cell of a unit THEN place it there
  3. pointing       IF a number in a box fits only one row/column
                    THEN remove it from the rest of that row/column
  4. naked pair     IF two cells of a unit share the same two candidates
                    THEN remove both numbers from the rest of the unit
Rules never guess, so whatever they conclude is certain.
"""

from dataclasses import dataclass, field

from .board import BOXES, COLUMNS, PEERS, ROWS, UNITS, name, unit_name


@dataclass
class Step:
    rule: str
    reason: str
    cell: int | None = None      # set when the rule places a number
    value: int | None = None
    removed: list = field(default_factory=list)  # (cell, value) pairs crossed out


def get_candidates(board):
    """The starting knowledge: what each empty cell can hold."""
    return {
        cell: set(range(1, 10)) - {board[peer] for peer in PEERS[cell]}
        for cell in range(81)
        if board[cell] == 0
    }


def naked_single(cands):
    for cell, values in cands.items():
        if len(values) == 1:
            value = next(iter(values))
            return Step("naked single", f"{name(cell)} must be {value}: every other number is "
                        "already ruled out for this cell.", cell, value)


def hidden_single(cands):
    for index, unit in enumerate(UNITS):
        for value in range(1, 10):
            places = [cell for cell in unit if value in cands.get(cell, ())]
            if len(places) == 1:
                cell = places[0]
                return Step("hidden single", f"{name(cell)} must be {value}: it is the only cell "
                            f"in {unit_name(index)} where {value} can go.", cell, value)


def pointing(cands):
    for b, box in enumerate(BOXES):
        for value in range(1, 10):
            places = [cell for cell in box if value in cands.get(cell, ())]
            if len(places) < 2:
                continue
            for lines, kind in ((ROWS, "row"), (COLUMNS, "column")):
                for n, line in enumerate(lines):
                    if not set(places) <= set(line):
                        continue
                    removed = [(cell, value) for cell in line
                               if cell not in box and value in cands.get(cell, ())]
                    if removed:
                        return Step("pointing", f"In box {b + 1}, {value} can only be in {kind} "
                                    f"{n + 1}. So {value} is removed from the rest of that {kind}.",
                                    removed=removed)


def naked_pair(cands):
    for index, unit in enumerate(UNITS):
        pairs = [cell for cell in unit if len(cands.get(cell, ())) == 2]
        for i, first in enumerate(pairs):
            for second in pairs[i + 1:]:
                if cands[first] != cands[second]:
                    continue
                removed = [(cell, value) for cell in unit if cell not in (first, second)
                           for value in sorted(cands.get(cell, set()) & cands[first])]
                if removed:
                    a, b = sorted(cands[first])
                    return Step("naked pair", f"{name(first)} and {name(second)} can only hold {a} "
                                f"and {b}. So both are removed from the rest of {unit_name(index)}.",
                                removed=removed)


RULES = [naked_single, hidden_single, pointing, naked_pair]


def next_step(cands):
    """Fire the easiest rule that applies. None means the rules are stuck."""
    for rule in RULES:
        step = rule(cands)
        if step:
            return step
    return None


def apply_step(board, cands, step):
    """Update the board and the knowledge with the result of a rule."""
    if step.cell is not None:
        board[step.cell] = step.value
        del cands[step.cell]
        for peer in PEERS[step.cell]:
            cands.get(peer, set()).discard(step.value)
    for cell, value in step.removed:
        cands[cell].discard(value)


def deduce(board):
    """Apply rules until solved or stuck. Return (board, candidates, steps).

    An empty candidate set in the result means the puzzle has a contradiction.
    """
    board = list(board)
    cands = get_candidates(board)
    steps = []
    while cands and all(cands.values()):
        step = next_step(cands)
        if step is None:
            break
        apply_step(board, cands, step)
        steps.append(step)
    return board, cands, steps
