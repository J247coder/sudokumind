"""Create data/puzzles.csv: 25 puzzles of each level. Same seed, same puzzles."""

import csv
import random
from pathlib import Path

from sudokumind.board import to_line
from sudokumind.generate import LEVELS, generate

SEED = 2026
PER_LEVEL = 25

if __name__ == "__main__":
    rng = random.Random(SEED)
    path = Path(__file__).parent / "data" / "puzzles.csv"
    with open(path, "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["level", "clues", "puzzle"])
        for level in LEVELS:
            for _ in range(PER_LEVEL):
                puzzle = generate(level, rng)
                writer.writerow([level, 81 - puzzle.count(0), to_line(puzzle)])
            print(level, "done")
