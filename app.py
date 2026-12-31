"""Web screen for SudokuMind. Run with:  streamlit run app.py"""

import random
from pathlib import Path

import pandas as pd
import streamlit as st

from sudokumind.agent import get_hint
from sudokumind.board import BoardError, find_conflicts, is_solved, parse, pretty
from sudokumind.exams import find_clashes, greedy_timetable, load, make_timetable
from sudokumind.generate import LEVELS, generate, grade
from sudokumind.solvers import SOLVERS, count_solutions

HERE = Path(__file__).parent

st.set_page_config(page_title="SudokuMind", page_icon="🧩", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 2.5rem;}
.banner {background: linear-gradient(100deg, #134e4a, #0f766e 60%, #0891b2); color: #fff;
         border-radius: 14px; padding: 1.3rem 1.7rem; margin-bottom: 1rem;}
.banner b {font-size: 1.9rem; line-height: 1.3; display: block;}
.banner span {font-size: 1rem; opacity: .92;}
[data-testid="stMetric"] {background: #f0fdfa; border: 1px solid #ccfbf1; border-radius: 12px;
                          padding: .7rem 1rem;}
[data-testid="stSidebar"] {background: #f1f5f9;}
textarea {font-family: monospace !important;}
.sudoku {border-collapse: collapse; margin: .25rem 0 1rem;}
.sudoku td {width: 2.6rem; height: 2.6rem; text-align: center; font-size: 1.2rem;
            border: 1px solid #cbd5e1; padding: 0; color: #0f766e; background: #fff;}
.sudoku tr:nth-child(3n) td {border-bottom: 2px solid #1e293b;}
.sudoku td:nth-child(3n) {border-right: 2px solid #1e293b;}
.sudoku tr:first-child td {border-top: 2px solid #1e293b;}
.sudoku td:first-child {border-left: 2px solid #1e293b;}
.sudoku td.clue {color: #0f172a; font-weight: 700; background: #f1f5f9;}
.sudoku td.mark {background: #fde68a; color: #0f172a; font-weight: 700;}
</style>
""", unsafe_allow_html=True)


def draw(board, clues, mark=None):
    """Show a board. Given clues are bold; `mark` is one highlighted cell."""
    rows = ""
    for r in range(9):
        rows += "<tr>"
        for cell in range(r * 9, r * 9 + 9):
            style = "mark" if cell == mark else "clue" if clues[cell] else ""
            rows += f"<td class='{style}'>{board[cell] or ''}</td>"
        rows += "</tr>"
    st.markdown(f"<table class='sudoku'>{rows}</table>", unsafe_allow_html=True)


@st.cache_data
def sample_puzzles():
    return pd.read_csv(HERE / "data" / "puzzles.csv", dtype={"puzzle": str})


def set_puzzle(board):
    st.session_state.text = pretty(board)


def load_sample():
    puzzles = sample_puzzles()
    level = st.session_state.level
    set_puzzle(parse(random.choice(list(puzzles[puzzles.level == level].puzzle))))


def make_new():
    set_puzzle(generate(st.session_state.level))


if "text" not in st.session_state:
    set_puzzle(parse(sample_puzzles().query("level == 'expert'").puzzle.iloc[0]))

# ---------- side bar: choose the puzzle ----------
with st.sidebar:
    st.header("Puzzle")
    st.selectbox("Level", LEVELS, index=3, key="level", format_func=str.capitalize)
    left, right = st.columns(2)
    left.button("Load sample", on_click=load_sample, width="stretch")
    right.button("Make new", on_click=make_new, width="stretch")
    st.text_area("Or type your own (0 or . means empty)", key="text", height=290)

st.markdown("<div class='banner'><b>SudokuMind</b><span>An AI agent that solves with logic first, "
            "searches only when it must, and explains why.</span></div>", unsafe_allow_html=True)

try:
    puzzle = parse(st.session_state.text)
    problem = "; ".join(find_conflicts(puzzle))
except BoardError as error:
    puzzle, problem = None, str(error)

solve_tab, hint_tab, compare_tab, exam_tab, result_tab = st.tabs(
    ["Solve", "Hints", "Compare methods", "Exam timetable", "Results"])

# ---------- solve ----------
with solve_tab:
    if problem:
        st.error(f"This puzzle is not valid: {problem}")
    else:
        result = SOLVERS["agent"](puzzle)
        if result.status != "solved":
            st.error("This puzzle has no solution. The agent checked every possibility.")
            draw(puzzle, puzzle)
        else:
            if count_solutions(puzzle) > 1:
                st.warning("This puzzle has more than one solution. This is one of them.")
            by_search = sum(step.rule == "search" for step in result.steps)
            by_logic = sum(step.cell is not None for step in result.steps) - by_search
            a, b, c, d = st.columns(4)
            a.metric("Level", grade(puzzle).capitalize())
            b.metric("Cells solved by logic", by_logic)
            c.metric("Cells solved by search", by_search)
            d.metric("Guesses", result.nodes)
            board_side, reason_side = st.columns([2, 3])
            with board_side:
                st.subheader("Solution")
                draw(result.board, puzzle)
            with reason_side:
                st.subheader("Reason for every step")
                st.dataframe(
                    pd.DataFrame([{"Step": n, "Rule": s.rule, "Reason": s.reason}
                                  for n, s in enumerate(result.steps, 1)]),
                    height=400, width="stretch", hide_index=True,
                    column_config={"Step": st.column_config.NumberColumn(width=45),
                                   "Rule": st.column_config.TextColumn(width=100),
                                   "Reason": st.column_config.TextColumn(width=520)})

# ---------- hints ----------
with hint_tab:
    if problem:
        st.error(f"This puzzle is not valid: {problem}")
    else:
        if st.session_state.get("hint_for") != puzzle:  # a new puzzle: start again
            st.session_state.hint_for = puzzle
            st.session_state.play = list(puzzle)
            st.session_state.hint = None

        def ask():
            st.session_state.hint = get_hint(st.session_state.play)

        def place():
            last = st.session_state.hint[0][-1]
            st.session_state.play[last.cell] = last.value
            ask()

        steps, message = st.session_state.hint or ([], "")
        board_side, reason_side = st.columns([2, 3])
        with board_side:
            shown = list(st.session_state.play)
            if steps:
                shown[steps[-1].cell] = steps[-1].value
            draw(shown, puzzle, steps[-1].cell if steps else None)
        with reason_side:
            st.subheader("What is the next number, and why?")
            one, two = st.columns(2)
            one.button("Give me a hint", on_click=ask, type="primary", width="stretch")
            two.button("Place it, then next hint", on_click=place, disabled=not steps, width="stretch")
            for step in steps:
                st.info(f"**{step.rule.capitalize()}:** {step.reason}")
            if is_solved(st.session_state.play):
                st.success("Puzzle complete.")
            elif message and not steps:
                st.warning(message)

# ---------- compare ----------
with compare_tab:
    if problem:
        st.error(f"This puzzle is not valid: {problem}")
    else:
        st.write("Every method gets the same puzzle. Naive backtracking is the baseline.")
        if st.button("Run all methods", type="primary"):
            with st.spinner("Solving..."):
                st.session_state.compared = puzzle, [solve(puzzle) for solve in SOLVERS.values()]
        compared = st.session_state.get("compared")
        if compared and compared[0] == puzzle:
            st.dataframe(
                pd.DataFrame([{
                    "Method": r.method, "Status": r.status, "Guesses": r.nodes,
                    "Time (ms)": round(r.seconds * 1000, 2)} for r in compared[1]]),
                hide_index=True, width="stretch")
            st.caption('"stuck" means the rules alone could not finish. '
                       '"limit" means the method stopped after 1,000,000 guesses.')

# ---------- exams ----------
with exam_tab:
    data = load(HERE / "data" / "exams.json")
    st.write("The same constraint solver, used for a real problem: exams with no clash of "
             "students, teachers or rooms. The data is made up.")
    first, second = st.columns(2)
    slot = first.selectbox("A room becomes unavailable at", ["(nothing closed)"] + data["slots"])
    room = second.selectbox("Room", list(data["rooms"]))
    closed = {(slot, room)} if slot in data["slots"] else set()
    old, _ = make_timetable(data)
    timetable, _ = make_timetable(data, closed, keep=old)
    greedy = greedy_timetable(data, closed)
    if timetable is None:
        st.error("No valid timetable exists.")
    else:
        moved = [course for course in timetable if timetable[course] != old[course]]
        a, b, c, d = st.columns(4)
        a.metric("Exams placed", f"{len(timetable)} of {len(data['courses'])}")
        b.metric("Placed by greedy baseline", f"{len(greedy)} of {len(data['courses'])}")
        c.metric("Clashes", len(find_clashes(data, timetable)))
        d.metric("Exams moved", len(moved))
        table = pd.DataFrame("", index=data["slots"], columns=list(data["rooms"]))
        for course, (s, r) in timetable.items():
            table.loc[s, r] = course + (" (moved)" if course in moved else "")
        for s, r in closed:
            table.loc[s, r] = "CLOSED"
        st.table(table)

# ---------- results ----------
with result_tab:
    if not (HERE / "results" / "summary.csv").exists():
        st.info("Run  python benchmark.py  first.")
    else:
        st.write("Measured on 100 puzzles, 25 of each level.")
        for picture in ("guesses.png", "time.png"):
            st.image(str(HERE / "results" / picture), width=850)
        st.dataframe(pd.read_csv(HERE / "results" / "summary.csv"), hide_index=True, width="stretch")
