"""Five ways to solve the same Sudoku, so they can be compared fairly.

Every solver takes a board and returns a Result.
`nodes` counts guesses: each time a search puts a chosen number in a cell.
Numbers that are forced by rules or propagation are not guesses.
"""

import heapq
import time
from dataclasses import dataclass, field

from . import logic
from .board import PEERS, find_conflicts, is_solved
from .csp import CSP

NODE_LIMIT = 1_000_000


@dataclass
class Result:
    method: str
    status: str            # "solved", "unsolvable", "stuck" or "limit"
    board: list
    nodes: int = 0
    seconds: float = 0.0
    steps: list = field(default_factory=list)


def timed(method):
    """Wrap a solver: reject broken boards, time it, and double-check the answer."""
    def wrap(solver):
        def run(board, **options):
            if find_conflicts(board):
                return Result(method, "unsolvable", list(board))
            begin = time.perf_counter()
            status, answer, nodes, steps = solver(list(board), **options)
            seconds = time.perf_counter() - begin
            if status == "solved":
                keeps_clues = all(a == b for a, b in zip(answer, board) if b)
                assert is_solved(answer) and keeps_clues, f"{method} returned a wrong answer"
            return Result(method, status, answer or list(board), nodes, seconds, steps)
        return run
    return wrap


def sudoku_csp(board, cands=None):
    """Describe a Sudoku as a CSP. `cands` can pass on what logic already ruled out."""
    cands = cands or {}
    domains = {
        cell: {board[cell]} if board[cell] else cands.get(cell, range(1, 10))
        for cell in range(81)
    }
    return CSP(domains, PEERS)


@timed("Naive backtracking")
def solve_naive(board, limit=NODE_LIMIT):
    """BASELINE. Uninformed depth-first search: next empty cell, try 1 to 9."""
    empty = [cell for cell in range(81) if board[cell] == 0]
    nodes = 0

    def search(position):
        nonlocal nodes
        if position == len(empty):
            return True
        cell = empty[position]
        for value in range(1, 10):
            if any(board[peer] == value for peer in PEERS[cell]):
                continue
            if nodes >= limit:
                raise TimeoutError
            nodes += 1
            board[cell] = value
            if search(position + 1):
                return True
            board[cell] = 0
        return False

    try:
        found = search(0)
    except TimeoutError:
        return "limit", None, nodes, []
    return ("solved" if found else "unsolvable"), board, nodes, []


@timed("Best-first search")
def solve_best_first(board, limit=NODE_LIMIT):
    """Informed search: always open the state that looks closest to the goal.

    Heuristic h = extra candidates left on the whole board. h = 0 is a solution.
    """
    csp = sudoku_csp(board)

    def h(domains):
        return sum(len(values) - 1 for values in domains.values())

    start = csp.start()
    frontier = [(h(start), 0, start)] if start else []
    ticket = 0  # breaks ties, so Python never has to compare two states
    while frontier:
        score, _, domains = heapq.heappop(frontier)
        if score == 0:
            return "solved", [min(domains[c]) for c in range(81)], csp.nodes, []
        if csp.nodes >= limit:
            return "limit", None, csp.nodes, []
        cell = csp.pick_variable(domains)
        for value in sorted(domains[cell]):
            child = csp.assign(domains, cell, value)
            if child:
                ticket += 1
                heapq.heappush(frontier, (h(child), ticket, child))
    return "unsolvable", None, csp.nodes, []


@timed("CSP (MRV + propagation)")
def solve_csp(board):
    """Backtracking that picks the hardest cell first and prunes dead ends early."""
    csp = sudoku_csp(board)
    answer = csp.solve()
    if answer is None:
        return "unsolvable", None, csp.nodes, []
    return "solved", [answer[c] for c in range(81)], csp.nodes, []


@timed("Logic rules only")
def solve_logic(board):
    """Rules only, never guesses. May stop as "stuck" on very hard puzzles."""
    board, cands, steps = logic.deduce(board)
    if not cands:
        return "solved", board, 0, steps
    return ("stuck" if all(cands.values()) else "unsolvable"), board, 0, steps


@timed("Hybrid agent")
def solve_agent(board):
    """The final system: explain with logic first, search only if logic is stuck."""
    from .agent import SudokuAgent
    agent = SudokuAgent(board)
    status = agent.run()
    return status, agent.board, agent.nodes, agent.log


def solve_ortools(board):
    """Independent check with Google OR-Tools CP-SAT (an industrial solver)."""
    from ortools.sat.python import cp_model
    from .board import UNITS

    begin = time.perf_counter()
    model = cp_model.CpModel()
    cells = [
        model.new_int_var(value or 1, value or 9, f"c{i}") for i, value in enumerate(board)
    ]
    for unit in UNITS:
        model.add_all_different([cells[c] for c in unit])
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    code = solver.solve(model)
    seconds = time.perf_counter() - begin
    if code in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return Result("OR-Tools CP-SAT", "solved", [solver.value(c) for c in cells], seconds=seconds)
    return Result("OR-Tools CP-SAT", "unsolvable", list(board), seconds=seconds)


SOLVERS = {
    "naive": solve_naive,
    "best-first": solve_best_first,
    "csp": solve_csp,
    "logic": solve_logic,
    "agent": solve_agent,
}


def count_solutions(board, stop_at=2):
    """How many solutions exist, counting no further than `stop_at`."""
    if find_conflicts(board):
        return 0
    count = 0
    for _ in sudoku_csp(board).solutions():
        count += 1
        if count == stop_at:
            break
    return count
