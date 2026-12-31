# Flow

## Solving a Sudoku

![Flow of the system](docs/flow.png)

The same flow in detail:

```mermaid
flowchart TD
    A[User types or loads a puzzle] --> B[parse: text to 81 numbers]
    B -->|wrong size or letters| X[Show a clear error]
    B --> C[find_conflicts: repeated numbers?]
    C -->|yes| X
    C -->|no| D[Agent perceives: list candidates of each empty cell]
    D --> E{Does a rule apply?}
    E -->|yes| F[Place a number or cross out candidates, save the reason]
    F --> D
    E -->|no, cells left| G[CSP search on what is left]
    E -->|a cell has no candidate| Y[Unsolvable]
    G -->|no solution| Y
    G --> H[Solved board]
    E -->|no empty cells| H
    H --> I[Check the answer: 27 groups and all clues]
    I --> J[Show board, reasons and number of guesses]
```

1. **Input.** `board.parse` turns the text into a list of 81 numbers. 0 means empty.
2. **Check.** `board.find_conflicts` looks for repeated numbers.
3. **Perceive.** `logic.get_candidates` lists the possible numbers for each empty cell.
4. **Decide.** The agent tries four rules, easiest first: naked single, hidden single, pointing, naked pair.
5. **Act.** The rule changes the board or the candidates. The reason is saved. Then step 4 repeats.
6. **Search.** If no rule applies, `csp.CSP` solves the rest. It starts from the candidates that logic already reduced, so it needs few guesses.
7. **Verify.** `solvers.timed` checks the answer again before returning it.
8. **Output.** The web app or command line shows the result.

## Hints

`agent.get_hint` first checks that the board has exactly one solution. Then it runs the rules until one places a number, and returns the full chain of reasons. If the rules are stuck, it gives a number found by search and says so.

## Exam timetable

`data/exams.json` → `exams.options` lists the open rooms with enough seats → `CSP` finds a timetable → `find_clashes` checks it from scratch → table on screen. When a room closes, the old timetable is passed as `keep`, and each exam tries its old place first.

## Evaluation

`make_puzzles.py` → `data/puzzles.csv` → `benchmark.py` runs all methods and compares each answer with OR-Tools → `results/`.
