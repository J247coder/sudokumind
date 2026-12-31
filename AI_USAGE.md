# AI usage

## Tool

Claude (Anthropic), used as an AI coding agent with a terminal, a browser and Git.

## What the AI did

Claude wrote the first version of the code, tests, benchmark, web app and documents in this repository, and made the first commits. Those commits show "Claude" as the author. The team chose the project and gave the requirements. Later work by the members is in the commit history under their own accounts.

## Representative prompts

The first prompts were in English and Roman Urdu. The second is translated.

1. "Read the project requirements, explain them simply, and suggest one option from A, B or C that is easy to make and understand."
2. "Start working on this one. Improve it further and make it good quality. Complete each and every requirement."

_Add the prompts you use later (for example, asking the AI to explain a file)._

## Strategy

1. Plan: read the brief, choose C02, list the required topics, files and tests.
2. Build in small parts: board, CSP, logic, solvers, agent, generator, exams, benchmark, command line, web app.
3. Test each part before going on.
4. Measure, then write the documents from the measured numbers.

## How the AI code was checked

- Automatic tests (`python -m pytest`)
- All methods are compared with Google OR-Tools, which does not use our code
- Every solver checks its own answer before returning it
- Each logic conclusion is compared with the true solution
- The web app was opened in a browser and every tab was checked with screenshots

## Corrections made on the way

| Problem | Fix |
|---|---|
| The results table showed 0 guesses for OR-Tools, but we never measured them | Left blank |
| The rule names were cut off in the web app table | Set the column widths |
| Sudoku alone is weak as a real-world problem | Added the exam timetable on the same solver |

## Tools explored outside class

| Tool | Used for | Limitation found |
|---|---|---|
| Google OR-Tools (CP-SAT) | Independent check of all answers | Gives an answer but no human-style reason; its median time was higher than our CSP on all four levels, because setup takes time on small problems |
| Streamlit | Web app and its automatic tests | Runs the whole page again on each click, so data must be kept in `session_state` |
| pytest | Automatic tests | Shows that the tested cases work, not that every case works |
