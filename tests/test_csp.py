from sudokumind.csp import CSP

# Map colouring: the classic textbook CSP (Australia).
MAP = {
    "WA": {"NT", "SA"}, "NT": {"WA", "SA", "Q"}, "SA": {"WA", "NT", "Q", "NSW", "V"},
    "Q": {"NT", "SA", "NSW"}, "NSW": {"Q", "SA", "V"}, "V": {"SA", "NSW"}, "T": set(),
}


def colour(colours):
    return CSP({region: colours for region in MAP}, MAP)


def test_map_colouring_with_three_colours():
    answer = colour("RGB").solve()
    assert all(answer[a] != answer[b] for a in MAP for b in MAP[a])


def test_two_colours_are_not_enough():
    assert colour("RG").solve() is None


def test_all_solutions_are_found():
    # 6 colourings of the mainland x 3 choices for Tasmania
    assert len(list(colour("RGB").solutions())) == 18


def test_propagation_fixes_a_chain_without_guessing():
    csp = CSP({"a": {1}, "b": {1, 2}, "c": {2, 3}}, {"a": {"b"}, "b": {"a", "c"}, "c": {"b"}})
    assert csp.solve() == {"a": 1, "b": 2, "c": 3}
    assert csp.nodes == 0


def test_mrv_picks_the_smallest_domain():
    assert CSP.pick_variable({"a": {1, 2, 3}, "b": {1, 2}, "c": {1}}) == "b"


def test_custom_conflict_rule():
    # neighbours must differ by at least 2
    csp = CSP({"a": {1, 2, 3}, "b": {1, 2, 3}}, {"a": {"b"}, "b": {"a"}},
              conflict=lambda a, x, b, y: abs(x - y) < 2)
    answer = csp.solve()
    assert abs(answer["a"] - answer["b"]) == 2


def test_empty_domain_has_no_solution():
    assert CSP({"a": set()}, {"a": set()}).solve() is None
