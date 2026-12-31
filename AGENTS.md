# Instructions for AI coding agents

## Project

SudokuMind solves Sudoku with logic rules and CSP search, and explains each step. It is a university project, so **simple code matters more than clever code**. Every student must be able to explain every line.

## Structure

- `sudokumind/board.py`: read, check and print boards. No solving.
- `sudokumind/csp.py`: general CSP solver. Must not mention Sudoku in its logic.
- `sudokumind/logic.py`: rules. Each rule returns a `Step` or `None`.
- `sudokumind/solvers.py`: all methods, each returning a `Result`.
- `sudokumind/agent.py`: the agent and hints.
- `sudokumind/exams.py`: exam timetable on top of `csp.py`.
- `app.py`, `main.py`: screens only. No solving code here.

## Commands

```bash
python -m pytest
python benchmark.py --quick
streamlit run app.py
```

## Rules

- Short functions, clear names, a docstring on each non-trivial function.
- Solvers must not change the input board.
- A logic rule must never guess. Add a test that compares it with the true solution.
- If a solver changes, run the full `python benchmark.py` and update the numbers in README.md.
- Never write a result that was not measured.
- Do not add a dependency without a line in DECISIONS.md.
- Never commit keys, virtual environments or ZIP files.
