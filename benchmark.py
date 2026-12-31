"""Run every solver on every puzzle, then write the tables and charts in results/.

    python benchmark.py            full run (a few minutes)
    python benchmark.py --quick    3 puzzles per level, only prints
"""

import argparse
from pathlib import Path

import pandas as pd

from sudokumind.board import parse
from sudokumind.exams import find_clashes, greedy_timetable, load, make_timetable
from sudokumind.generate import LEVELS
from sudokumind.solvers import SOLVERS, solve_ortools

HERE = Path(__file__).parent
RESULTS = HERE / "results"
REPEATS = 3  # fast solvers are run 3 times and the fastest time is kept


def run_sudoku(puzzles):
    rows = []
    methods = {**SOLVERS, "ortools": solve_ortools}
    for number, item in enumerate(puzzles.itertuples(), 1):
        board = parse(item.puzzle)
        answer = solve_ortools(board).board  # independent answer to check against
        for solve in methods.values():
            result = solve(board)
            if result.seconds < 0.2:
                result.seconds = min([result.seconds] + [solve(board).seconds
                                                         for _ in range(REPEATS - 1)])
            rows.append({
                "puzzle": number, "level": item.level, "method": result.method,
                "status": result.status, "correct": result.board == answer,
                "nodes": None if solve is solve_ortools else result.nodes,
                "ms": round(result.seconds * 1000, 3),
            })
        print(f"\r{number}/{len(puzzles)} puzzles", end="", flush=True)
    print()
    return pd.DataFrame(rows)


def summarise(raw):
    table = raw.groupby(["level", "method"], sort=False).agg(
        puzzles=("correct", "size"), solved=("correct", "sum"),
        median_nodes=("nodes", "median"), max_nodes=("nodes", "max"),
        median_ms=("ms", "median"), max_ms=("ms", "max"),
    )
    return table.round(2).reset_index()


def run_exams():
    """The normal timetable, then one test for every room and slot that may close."""
    data = load(HERE / "data" / "exams.json")
    old, _ = make_timetable(data)
    rows = []
    cases = [None] + [(slot, room) for slot in data["slots"] for room in data["rooms"]]
    for case in cases:
        closed = {case} if case else set()
        greedy = greedy_timetable(data, closed)
        smart, guesses = make_timetable(data, closed, keep=old)
        rows.append({
            "closed": " / ".join(case) if case else "nothing",
            "exams": len(data["courses"]), "greedy_placed": len(greedy),
            "csp_placed": len(smart or {}), "csp_clashes": len(find_clashes(data, smart or {})),
            "csp_guesses": guesses,
            "exams_moved": sum(smart[c] != old[c] for c in smart) if smart else None,
        })
    return pd.DataFrame(rows)


# One fixed colour per method, so the same method looks the same in every chart.
STYLE = {
    "Naive backtracking": "#2a78d6",
    "Best-first search": "#1baf7a",
    "CSP (MRV + propagation)": "#eda100",
    "Hybrid agent": "#4a3aa7",
}


def draw(summary, column, title, label, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
    for i, (method, colour) in enumerate(STYLE.items()):
        values = summary[summary.method == method].set_index("level")[column].reindex(LEVELS)
        # A log axis cannot show 0, so 0 guesses is drawn on a base line at 0.5.
        heights = values.clip(lower=0.5) if column == "median_nodes" else values
        places = [x + (i - 1.5) * 0.21 for x in range(len(LEVELS))]
        ax.bar(places, heights, width=0.19, color=colour, label=method)
        for x, height, value in zip(places, heights, values):
            text = f"{value:,.0f}" if value >= 10 or value == int(value) else f"{value:.1f}"
            ax.annotate(text, (x, height), xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=8, color="#333333")
    ax.set_yscale("log")
    if column == "median_nodes":
        ax.set_ylim(bottom=0.5)
    ax.set_xticks(range(len(LEVELS)), [level.capitalize() for level in LEVELS])
    ax.set_ylabel(label)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=34)
    ax.legend(ncol=4, frameon=False, fontsize=8.5, loc="lower left", bbox_to_anchor=(-0.01, 1.0))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true", help="3 puzzles per level, no files")
    quick = parser.parse_args().quick

    puzzles = pd.read_csv(HERE / "data" / "puzzles.csv", dtype={"puzzle": str})
    if quick:
        puzzles = puzzles.groupby("level", sort=False).head(3)
    raw = run_sudoku(puzzles)
    summary, exams = summarise(raw), run_exams()
    print(summary.to_string(index=False), "\n")
    print(exams.to_string(index=False))
    if not quick:
        RESULTS.mkdir(exist_ok=True)
        raw.to_csv(RESULTS / "raw_results.csv", index=False)
        summary.to_csv(RESULTS / "summary.csv", index=False)
        exams.to_csv(RESULTS / "exam_results.csv", index=False)
        draw(summary, "median_nodes", "Guesses needed per puzzle (median, lower is better)",
             "Guesses (log scale)", RESULTS / "guesses.png")
        draw(summary, "median_ms", "Time per puzzle (median, lower is better)",
             "Milliseconds (log scale)", RESULTS / "time.png")
        print("\nSaved in results/")
