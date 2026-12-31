# Reflection

## What the results taught

- **Better thinking beats more tries.** On hard puzzles the naive method needed a median of 42,857 guesses and the CSP needed 25.
- **Fewer guesses does not always mean less time.** The agent makes the fewest guesses, but CSP alone is faster. The extra time pays for the explanations.
- **Hard for people is not the same as hard for a computer.** Naive search needed more guesses on "hard" puzzles than on "expert" ones. Our levels measure logic, not search effort.
- **One idea solves many problems.** The exam timetable needed no change in the CSP code.

## Limitations

- Only 9x9 Sudoku.
- Only four logic rules. On expert puzzles, cells found by search have no human-style reason.
- Levels are defined with our own rules, so "logic solves every hard puzzle" is true by design.
- Exam data is small and made up: 10 exams, 4 slots, 3 rooms. The greedy result depends on the order of the courses.
- Repair tries the old places first but does not guarantee the fewest moves. In one closure all 10 exams moved.
- There are no preferences, such as "no two exams on one day".
- Times were measured on one computer.

## Future work

- More rules (naked triple, X-Wing)
- A repair that moves the fewest exams
- Exam preferences with a score
- Read a puzzle from a photo

## Challenges

- Counting work fairly: a guess in naive search is cheap, and a guess in the CSP does more work. We report both guesses and time.
- Explaining search: a number found by search has no simple reason, so the app says this openly.
- Showing 0 on a log chart: a log axis has no zero, so bars with 0 guesses are drawn flat and labelled.
