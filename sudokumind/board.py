"""The Sudoku board: reading, checking and printing.

A board is a list of 81 numbers. 0 means "empty".
Cell number = row * 9 + column, so cell 0 is top-left and cell 80 is bottom-right.
"""

ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLUMNS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [
    [(br + r) * 9 + (bc + c) for r in range(3) for c in range(3)]
    for br in (0, 3, 6)
    for bc in (0, 3, 6)
]
UNITS = ROWS + COLUMNS + BOXES  # the 27 groups that must hold 1-9 once each

# PEERS[cell] = the 20 other cells that share a row, column or box with it.
PEERS = [
    {other for unit in UNITS if cell in unit for other in unit} - {cell}
    for cell in range(81)
]


class BoardError(ValueError):
    """The input text is not a valid Sudoku board."""


def parse(text):
    """Turn text into a board. Digits are clues; 0, '.', '_' and '*' are empty.

    Spaces, new lines and the drawing characters | - + are ignored.
    """
    board = []
    for char in text:
        if char in "123456789":
            board.append(int(char))
        elif char in "0._*":
            board.append(0)
        elif not (char.isspace() or char in "|-+"):
            raise BoardError(f"'{char}' is not allowed. Use 1-9, and 0 or . for empty.")
    if len(board) != 81:
        raise BoardError(f"A Sudoku has 81 cells, but {len(board)} were given.")
    return board


def to_line(board):
    """Turn a board into one line of 81 characters."""
    return "".join(str(value) for value in board)


def name(cell):
    """Human name of a cell, e.g. 'R1C5' for row 1, column 5."""
    return f"R{cell // 9 + 1}C{cell % 9 + 1}"


def unit_name(index):
    """Human name of UNITS[index], e.g. 'row 3'."""
    return f"{('row', 'column', 'box')[index // 9]} {index % 9 + 1}"


def find_conflicts(board):
    """List every rule that the filled cells already break."""
    problems = []
    for index, unit in enumerate(UNITS):
        for value in range(1, 10):
            cells = [cell for cell in unit if board[cell] == value]
            if len(cells) > 1:
                where = " and ".join(name(cell) for cell in cells)
                problems.append(f"{value} is repeated in {unit_name(index)} ({where})")
    return problems


def is_solved(board):
    """True when every row, column and box holds 1-9 exactly once."""
    return all(sorted(board[cell] for cell in unit) == list(range(1, 10)) for unit in UNITS)


def pretty(board):
    """Draw the board with lines between the boxes, for the terminal."""
    lines = []
    for r in range(9):
        if r in (3, 6):
            lines.append("------+-------+------")
        cells = [str(board[r * 9 + c] or ".") for c in range(9)]
        lines.append(" | ".join(" ".join(cells[i:i + 3]) for i in (0, 3, 6)))
    return "\n".join(lines)
