import random

from sudokumind.agent import SudokuAgent, get_hint
from sudokumind.board import parse
from sudokumind.generate import generate
from sudokumind.solvers import solve_csp


def test_agent_does_not_search_when_rules_are_enough():
    agent = SudokuAgent(generate("hard", random.Random(5)))
    assert agent.run() == "solved"
    assert agent.nodes == 0
    assert all(step.rule != "search" for step in agent.log)


def test_agent_switches_to_search_when_stuck():
    agent = SudokuAgent(generate("expert", random.Random(6)))
    assert agent.run() == "solved"
    assert agent.nodes > 0
    assert agent.log[-1].rule == "search"


def test_following_hints_solves_the_puzzle():
    for level in ("hard", "expert"):
        board = generate(level, random.Random(7))
        answer = solve_csp(board).board
        while 0 in board:
            steps, _ = get_hint(board)
            board[steps[-1].cell] = steps[-1].value
        assert board == answer


def test_hint_reports_problems_instead_of_guessing():
    assert "breaks a rule" in get_hint(parse("55" + "." * 79))[1]
    assert "more than one solution" in get_hint([0] * 81)[1]
    wrong = generate("easy", random.Random(8))
    answer = solve_csp(wrong).board
    cell = wrong.index(0)
    for value in range(1, 10):  # a wrong number that breaks no visible rule
        trial = wrong[:cell] + [value] + wrong[cell + 1:]
        if value != answer[cell]:
            message = get_hint(trial)[1]
            assert "wrong" in message or "breaks a rule" in message
