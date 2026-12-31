"""Real-world use of the same CSP engine: a university exam timetable.

  variables - the courses
  domains   - every (slot, room) pair that is open and big enough
  conflicts - two courses clash if they use the same room at the same time, or
              if they share students (or a teacher) and have the same slot
"""

import json

from .csp import CSP


def load(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def share_people(data, a, b):
    """True if one student or one teacher is in both courses."""
    first, second = data["courses"][a], data["courses"][b]
    same_group = set(first["groups"]) & set(second["groups"])
    return bool(same_group) or first["teacher"] == second["teacher"]


def clash(data, a, place_a, b, place_b):
    """The one rule of the timetable. A place is a (slot, room) pair."""
    if place_a[0] != place_b[0]:
        return False  # different times never clash
    return place_a[1] == place_b[1] or share_people(data, a, b)


def seats_needed(data, course):
    return sum(data["groups"][group] for group in data["courses"][course]["groups"])


def options(data, course, closed=()):
    """All open (slot, room) pairs with enough seats. `closed` pairs are skipped."""
    need = seats_needed(data, course)
    return [
        (slot, room)
        for slot in data["slots"]
        for room, seats in data["rooms"].items()
        if seats >= need and (slot, room) not in closed
    ]


def make_timetable(data, closed=(), keep=None):
    """Return ({course: (slot, room)} or None, number of guesses).

    `keep` is an older timetable. Its places are tried first, so that a repair
    changes few exams.
    """
    courses = list(data["courses"])
    csp = CSP(
        {course: options(data, course, closed) for course in courses},
        {course: [other for other in courses if other != course] for course in courses},
        lambda a, x, b, y: clash(data, a, x, b, y),
    )
    order = None
    if keep:
        def order(course, domains):
            values = csp.order_values(course, domains)
            return sorted(values, key=lambda place: place != keep[course])
    return csp.solve(order), csp.nodes


def greedy_timetable(data, closed=()):
    """BASELINE: give each course the first free place and never go back."""
    done = {}
    for course in data["courses"]:
        for place in options(data, course, closed):
            if not any(clash(data, course, place, other, done[other]) for other in done):
                done[course] = place
                break
    return done


def find_clashes(data, timetable):
    """Check a timetable from scratch. An empty list means it is valid."""
    names = list(timetable)
    problems = [
        f"{a} and {b}" for i, a in enumerate(names) for b in names[i + 1:]
        if clash(data, a, timetable[a], b, timetable[b])
    ]
    problems += [
        f"{course} does not fit in its room" for course, (_, room) in timetable.items()
        if data["rooms"][room] < seats_needed(data, course)
    ]
    return problems
