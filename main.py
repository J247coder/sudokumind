"""Command line for SudokuMind.

    python main.py solve  PUZZLE [--method agent] [--explain]
    python main.py hint   PUZZLE
    python main.py compare PUZZLE
    python main.py new    [--level hard]
    python main.py exams  [--close "Mon 9:00/Hall"]

PUZZLE is 81 characters (0 or . for empty) or the path of a text file.
"""

import argparse
import sys
from pathlib import Path

from sudokumind.agent import get_hint
from sudokumind.board import BoardError, find_conflicts, parse, pretty, to_line
from sudokumind.exams import find_clashes, load, make_timetable
from sudokumind.generate import LEVELS, generate, grade
from sudokumind.solvers import SOLVERS, count_solutions

EXAMS = Path(__file__).parent / "data" / "exams.json"


def read_puzzle(text):
    if len(text) < 81 and Path(text).is_file():
        text = Path(text).read_text(encoding="utf-8")
    return parse(text)


def describe(result):
    return f"{result.method:<26}{result.status:<12}{result.nodes:>9,} guesses{result.seconds * 1000:>11.2f} ms"


def cmd_solve(args):
    board = read_puzzle(args.puzzle)
    result = SOLVERS[args.method](board)
    print(pretty(board), "\n")
    for problem in find_conflicts(board):
        print("Problem:", problem)
    if args.explain:
        for number, step in enumerate(result.steps, 1):
            print(f"{number:>3}. [{step.rule}] {step.reason}")
        print()
    if result.status == "solved":
        print(pretty(result.board), "\n")
        if count_solutions(board) > 1:
            print("Note: this puzzle has more than one solution. This is one of them.")
    print(describe(result))
    return 0 if result.status == "solved" else 1


def cmd_hint(args):
    steps, message = get_hint(read_puzzle(args.puzzle))
    for step in steps:
        print(f"[{step.rule}] {step.reason}")
    print(message)
    return 0 if steps else 1


def cmd_compare(args):
    board = read_puzzle(args.puzzle)
    for solve in SOLVERS.values():
        print(describe(solve(board)))
    return 0


def cmd_new(args):
    board = generate(args.level)
    print(pretty(board), "\n")
    print(to_line(board))
    print("Level:", grade(board))
    return 0


def cmd_exams(args):
    data = load(EXAMS)
    timetable, guesses = make_timetable(data)
    old = timetable
    if args.close:
        slot, _, room = args.close.partition("/")
        if slot not in data["slots"] or room not in data["rooms"]:
            print("Unknown place. Slots:", ", ".join(data["slots"]), "| Rooms:", ", ".join(data["rooms"]))
            return 2
        timetable, guesses = make_timetable(data, {(slot, room)}, keep=old)
        if timetable is None:
            print("No valid timetable exists.")
            return 1
    for course, (slot, room) in sorted(timetable.items(), key=lambda x: (data["slots"].index(x[1][0]), x[1][1])):
        moved = "  <- moved" if timetable[course] != old[course] else ""
        print(f"{slot:<10}{room:<10}{course}{moved}")
    print(f"\nClashes: {len(find_clashes(data, timetable))}   Guesses: {guesses}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Explainable Sudoku solver and exam planner")
    commands = parser.add_subparsers(dest="command", required=True)
    solve = commands.add_parser("solve", help="solve a puzzle")
    solve.add_argument("puzzle")
    solve.add_argument("--method", choices=SOLVERS, default="agent")
    solve.add_argument("--explain", action="store_true", help="print the reason for every step")
    commands.add_parser("hint", help="explain the next number").add_argument("puzzle")
    commands.add_parser("compare", help="run all methods on a puzzle").add_argument("puzzle")
    commands.add_parser("new", help="make a new puzzle").add_argument(
        "--level", choices=LEVELS, default="medium")
    commands.add_parser("exams", help="make or repair the exam timetable").add_argument(
        "--close", metavar="SLOT/ROOM", help='for example "Mon 9:00/Hall"')
    args = parser.parse_args(argv)
    try:
        return globals()[f"cmd_{args.command}"](args)
    except BoardError as error:
        print("Error:", error)
        return 2


if __name__ == "__main__":
    sys.exit(main())
