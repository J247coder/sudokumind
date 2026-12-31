"""A small general CSP (Constraint Satisfaction Problem) solver.

A CSP has three parts:
  variables  - the things we must decide      (Sudoku: the 81 cells)
  domains    - the values each may take       (Sudoku: 1 to 9)
  conflicts  - which pairs may not go together (Sudoku: same number in one row)

Nothing here knows about Sudoku. exams.py uses the same code for exam timetables.
"""


class CSP:
    def __init__(self, domains, neighbours, conflict=None):
        """
        domains:    {variable: values it may take}
        neighbours: {variable: other variables it can clash with}
        conflict:   conflict(a, value_a, b, value_b) -> True if they clash.
                    None means "neighbours must have different values".
        """
        self.domains = {var: set(values) for var, values in domains.items()}
        self.neighbours = neighbours
        self.conflict = conflict
        self.nodes = 0  # how many guesses the search made

    def propagate(self, domains, changed):
        """Remove values that can no longer work. Return False on a dead end.

        `changed` holds variables that just became fixed (one value left). Each
        fixed value is removed from its neighbours. If that fixes a neighbour, the
        neighbour joins the queue. This is the AC-3 idea: for "must be different"
        rules, only a variable with one value left can remove anything.
        """
        queue = list(changed)
        while queue:
            var = queue.pop()
            (value,) = domains[var]
            for other in self.neighbours[var]:
                if self.conflict is None:
                    bad = {value} & domains[other]
                else:
                    bad = {v for v in domains[other] if self.conflict(var, value, other, v)}
                if not bad:
                    continue
                domains[other] -= bad
                if not domains[other]:
                    return False  # a variable has no value left
                if len(domains[other]) == 1:
                    queue.append(other)
        return True

    def start(self):
        """Copy the domains and propagate the given facts. None if impossible."""
        domains = {var: set(values) for var, values in self.domains.items()}
        if not all(domains.values()):
            return None
        fixed = [var for var, values in domains.items() if len(values) == 1]
        return domains if self.propagate(domains, fixed) else None

    @staticmethod
    def pick_variable(domains):
        """MRV heuristic: the undecided variable with the fewest values left."""
        undecided = [var for var, values in domains.items() if len(values) > 1]
        return min(undecided, key=lambda var: len(domains[var])) if undecided else None

    def order_values(self, var, domains):
        """LCV heuristic: first try the value that removes least from neighbours."""
        def removed(value):
            if self.conflict is None:
                return sum(value in domains[n] for n in self.neighbours[var])
            return sum(
                self.conflict(var, value, n, v)
                for n in self.neighbours[var]
                for v in domains[n]
            )
        return sorted(sorted(domains[var]), key=removed)

    def assign(self, domains, var, value):
        """Return new domains with var fixed to value, or None on a dead end."""
        self.nodes += 1
        child = {v: set(values) for v, values in domains.items()}
        child[var] = {value}
        return child if self.propagate(child, [var]) else None

    def solutions(self, order=None):
        """Yield every solution, one at a time, using backtracking search."""
        order = order or self.order_values

        def search(domains):
            var = self.pick_variable(domains)
            if var is None:
                yield {v: next(iter(values)) for v, values in domains.items()}
                return
            for value in order(var, domains):
                child = self.assign(domains, var, value)
                if child is not None:
                    yield from search(child)
                # otherwise: backtrack and try the next value

        domains = self.start()
        if domains is not None:
            yield from search(domains)

    def solve(self, order=None):
        """Return the first solution as {variable: value}, or None."""
        return next(self.solutions(order), None)
