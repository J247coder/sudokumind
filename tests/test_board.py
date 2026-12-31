import pytest

from sudokumind.board import PEERS, BoardError, find_conflicts, is_solved, parse, pretty

SOLVED = "123456789456789123789123456214365897365897214897214365531642978642978531978531642"


def test_parse_accepts_dots_zeros_and_drawn_grids():
    assert parse("." * 81) == parse("0" * 81) == [0] * 81
    assert parse(pretty(parse(SOLVED))) == parse(SOLVED)


@pytest.mark.parametrize("text", ["", "123", "1" * 82, "x" + "0" * 80])
def test_parse_rejects_bad_text(text):
    with pytest.raises(BoardError):
        parse(text)


def test_every_cell_has_20_peers():
    assert all(len(peers) == 20 for peers in PEERS)


def test_conflicts_are_named():
    board = [0] * 81
    board[0] = board[8] = 5
    assert find_conflicts(board) == ["5 is repeated in row 1 (R1C1 and R1C9)"]


def test_is_solved():
    board = parse(SOLVED)
    assert is_solved(board)
    board[0] = 2
    assert not is_solved(board)
