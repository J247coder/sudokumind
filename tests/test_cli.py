from pathlib import Path

import pandas as pd

from main import main
from sudokumind.board import parse, pretty

ROOT = Path(__file__).parent.parent
PUZZLES = pd.read_csv(ROOT / "data" / "puzzles.csv", dtype={"puzzle": str})
EXPERT = PUZZLES[PUZZLES.level == "expert"].puzzle.iloc[0]


def test_solve_with_explanation(capsys):
    assert main(["solve", EXPERT, "--explain"]) == 0
    text = capsys.readouterr().out
    assert "Hybrid agent" in text and "solved" in text and "[search]" in text


def test_puzzle_can_come_from_a_file(tmp_path, capsys):
    file = tmp_path / "puzzle.txt"
    file.write_text(pretty(parse(EXPERT)))
    assert main(["compare", str(file)]) == 0
    assert "Naive backtracking" in capsys.readouterr().out


def test_bad_input_gives_a_clear_message(capsys):
    assert main(["solve", "123"]) == 2
    assert "81 cells" in capsys.readouterr().out
    assert main(["solve", "55" + "." * 79]) == 1
    assert "5 is repeated in row 1" in capsys.readouterr().out


def test_exam_repair(capsys):
    assert main(["exams", "--close", "Mon 9:00/Hall"]) == 0
    text = capsys.readouterr().out
    assert "Clashes: 0" in text and "moved" in text
    assert main(["exams", "--close", "Sunday/Hall"]) == 2
