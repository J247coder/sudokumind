# Architecture

```mermaid
flowchart TD
    A[app.py - web app] --> G[agent.py]
    B[main.py - command line] --> G
    A --> E[exams.py]
    B --> E
    G -->|rules apply| L[logic.py]
    G -->|rules stuck| C[csp.py]
    S[solvers.py - five methods] --> G
    S --> L
    S --> C
    E --> C
    F[benchmark.py] --> S
    F --> E
    F --> O[OR-Tools check]
    L --> H[board.py]
    S --> H
```

## The agent (PEAS)

| Part | In this project |
|---|---|
| Performance | Correct answer, many cells explained, few guesses |
| Environment | A 9x9 board: fully observable, deterministic, static, discrete, single agent |
| Actuators | Place a number, cross out a candidate, start a search, stop |
| Sensors | Read the board and the candidates of each empty cell |

## The two CSPs

| | Sudoku | Exam timetable |
|---|---|---|
| Variables | 81 cells | 10 courses |
| Domain | 1 to 9 | (time slot, room) pairs with enough seats |
| Constraint | Same row, column or box: different numbers | Same slot: different room, students and teacher |

Both use the class `CSP` in `csp.py` with no change.

## CSP techniques

- **Propagation (AC-3 idea):** when a cell gets one value, remove that value from its neighbours, and repeat.
- **MRV:** choose the cell with the fewest values left. It is the most likely to fail, so mistakes show early.
- **LCV:** try first the value that removes the fewest options from neighbours.
- **Backtracking:** if a cell has no value left, undo the last guess.

For Sudoku's "must be different" rule, propagation gives the same result as full AC-3. For exams it is weaker than full AC-3, because it only acts on courses with one place left. The search still finds a correct answer.

## Best-first search

The frontier is a priority queue. The heuristic is `h = extra candidates left on the board`, so `h = 0` means solved. The state with the lowest `h` is opened first. It keeps many states in memory, while backtracking keeps only the current path.
