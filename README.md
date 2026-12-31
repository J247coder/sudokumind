# SudokuMind

An AI agent that solves Sudoku with logic first, searches only when it must, and explains every step. The same solver also builds a clash-free exam timetable.

Complex Computing Problem, Introduction to Artificial Intelligence, UMT. Based on catalogue option **C02: Intelligent puzzle solver suite**.

**Team:** Javeria and Rimsha Sana

**Live app:** https://sudokumind-bwkl5dfkwpervkmzjghlwn.streamlit.app/

![The solve screen](docs/screenshots/1_solve.png)

## Problem

Many real tasks are the same kind of problem: give each item a value without breaking any rule. Exam timetables, room booking and staff rosters all work this way. They are called **constraint satisfaction problems (CSPs)**. Trying every combination is too slow, and most solvers give an answer with no reason.

Sudoku is a clear test for this, because the rules are exact and every answer can be checked. The exam timetable tab shows the same solver code on a real-world problem.

## Features

- Solves any 9x9 Sudoku and gives a reason for each number
- Gives one hint at a time, with the logic behind it
- Compares five solving methods on the same puzzle
- Detects repeated numbers, impossible puzzles and puzzles with more than one solution
- Makes new puzzles in four levels, each with exactly one solution
- Builds an exam timetable and repairs it when a room closes

## Install and run

Needs Python 3.10 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac or Linux
pip install -r requirements.txt

streamlit run app.py            # web app
python -m pytest                # tests
python benchmark.py --quick     # short comparison
python benchmark.py             # full comparison, rewrites results/
```

No API key or internet connection is needed to run it.

### Command line

```bash
python main.py solve data/sample_input.txt --explain
python main.py hint data/sample_input.txt
python main.py compare data/sample_input.txt
python main.py new --level hard
python main.py exams --close "Mon 9:00/Hall"
```

Example output is in [docs/sample_output.txt](docs/sample_output.txt).

## Course concepts

| Course topic | What it does here | Code | Evidence |
|---|---|---|---|
| Constraint satisfaction | Backtracking with propagation, MRV and LCV | `sudokumind/csp.py` | `tests/test_csp.py`, `tests/test_exams.py` |
| Uninformed and informed search | Depth-first baseline and best-first search with a heuristic | `sudokumind/solvers.py` | `tests/test_solvers.py` |
| Logic and knowledge representation | Four IF-THEN rules that prove and explain numbers | `sudokumind/logic.py` | `tests/test_logic.py` |
| Agents and PEAS | Perceives the board, then picks a rule or search | `sudokumind/agent.py` | `tests/test_agent.py` |

More detail: [docs/architecture.md](docs/architecture.md) and [FLOW.md](FLOW.md).

## Results

100 puzzles, 25 per level. "Guesses" counts how often a search had to try a number. Values are medians.

| Level | Naive baseline | Best-first | CSP | Hybrid agent |
|---|---:|---:|---:|---:|
| Easy | 116 | 0 | 0 | 0 |
| Medium | 962 | 6 | 4 | 0 |
| Hard | 42,857 | 20 | 25 | 0 |
| Expert | 26,145 | 64 | 49 | 8 |

- The agent solved all 100. The naive baseline solved 99 and hit its limit of 1,000,000 guesses on one.
- The agent is **not** the fastest. CSP alone takes 1.8 ms on expert puzzles and the agent takes 3.4 ms, because it checks rules one at a time to explain them.
- Logic rules alone solve every easy, medium and hard puzzle and no expert puzzle. This follows from how the levels are defined.
- Exam timetable: the CSP placed all 10 exams with no clashes, in the normal case and in all 12 room closures. The greedy baseline placed 9 each time.

![Guesses per puzzle](results/guesses.png)

Full tables are in [results/](results/). Times depend on the computer.

## Technology

Python, Streamlit (web app), Google OR-Tools (independent check of answers), pytest (tests), pandas and matplotlib (results).

## Project files

```
app.py              web app
main.py             command line
benchmark.py        comparison with the baselines
make_puzzles.py     makes data/puzzles.csv
sudokumind/         the AI code
tests/              automatic tests
data/               puzzles, exam data, sample input
results/            measured results and charts
docs/               architecture, screenshots, sample output
```

Other documents: [DECISIONS](DECISIONS.md), [FLOW](FLOW.md), [AI_USAGE](AI_USAGE.md), [CONTRIBUTING](CONTRIBUTING.md), [REFLECTION](REFLECTION.md), [AGENTS](AGENTS.md).

## Google Colab

Open `SudokuMind_Colab.ipynb` in Google Colab and run the cells in order.
