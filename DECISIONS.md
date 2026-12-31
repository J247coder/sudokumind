# Decisions

| # | Decision | Why | Alternative | Trade-off |
|---|---|---|---|---|
| 1 | Sudoku (C02) | Exact rules, easy to check and explain | Timetable, traffic control | It is a game, so we added exam timetables with the same solver |
| 2 | Logic first, then search | Logic gives a reason for each number; search always finishes | CSP only | The agent is slower than CSP alone |
| 3 | General `CSP` class | One solver for two problems | Sudoku-only code | A little slower than special code |
| 4 | Our own CSP code, not OR-Tools | The project must show the algorithm | Use only OR-Tools | OR-Tools has far more features; we use it only to check answers |
| 5 | Naive backtracking as baseline | It is the simple method and the brief asks for it | Random filling | It is slow, so it stops at 1,000,000 guesses |
| 6 | Count guesses as well as time | Guesses do not depend on the computer | Time only | A guess costs more in CSP than in naive search, so we report both |
| 7 | Grade by the hardest rule needed | Number of clues does not show difficulty | Grade by clue count | Our levels depend on our four rules |
| 8 | Only four rules | Easy to explain | Add X-Wing and others | Some puzzles need search that a human expert would solve by logic |
| 9 | Propagate only single values | Simple, and equal to AC-3 for Sudoku | Full AC-3 | Weaker pruning for exams |
| 10 | Copy domains for each guess | Undo is simple: drop the copy | Undo list | Uses more memory |
| 11 | Streamlit | A web app in Python only | React, command line only | The page reruns on each click |
| 12 | Make our own puzzles, fixed seed | Anyone can repeat the test; no copyright problem | Download a set | They may differ from published puzzles |
