"""Find and certify the greatest cross-colour row-and-column support.

A cell is a pair of hashable coordinates. The same cell in the two colours
does not count as a supporting neighbour. No third-party dependencies.
"""

from collections import defaultdict, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Certificate:
    left: frozenset
    right: frozenset
    deletions: tuple  # (0 or 1, (row, column)) in legal deletion order


def _inputs(left, right):
    def clean(items):
        out = set()
        for item in items:
            if not isinstance(item, tuple) or len(item) != 2:
                raise ValueError("each cell must be a coordinate pair")
            out.add(item)
        return out
    return clean(left), clean(right)


def solve(left, right):
    """Expected O(m) time and space for m total input cells."""
    live = _inputs(left, right)
    active = {}
    # Store coordinates by insertion-ordered dictionary, and only take
    # their first element when a bucket becomes a singleton (once).
    for s, cells in enumerate(live):
        for p in cells:
            for i in (0, 1):
                active.setdefault((s, i, p[i]), {})[p] = None
    queue = deque()
    order = []

    def update(s, i, value):
        # A cell on the opposite side needs a *different* neighbour here.
        donors = active.get((s, i, value), {})
        needed = active.get((1-s, i, value), {})
        if len(donors) == 1:
            p = next(iter(donors))
            if p in needed:
                queue.append((1-s, p))
        elif not donors:
            queue.extend((1-s, p) for p in needed)

    for s, i, value in active:
        update(1-s, i, value)
    while queue:
        s, p = queue.popleft()
        if p not in live[s]:
            continue
        live[s].remove(p)
        order.append((s, p))
        for i in (0, 1):
            del active[s, i, p[i]][p]
            update(s, i, p[i])
    return Certificate(frozenset(live[0]), frozenset(live[1]), tuple(order))


def verify(left, right, cert):
    """Check a deletion certificate independently, by reverse insertion."""
    available = _inputs(left, right)
    if not isinstance(cert, Certificate):
        return False
    live = set(cert.left), set(cert.right)
    if any(not live[s] <= available[s] for s in (0, 1)):
        return False
    counts = defaultdict(int)
    for s, cells in enumerate(live):
        for p in cells:
            for i in (0, 1):
                counts[s, i, p[i]] += 1

    def supported(s, p):
        self_count = int(p in live[1-s])
        return all(counts[1-s, i, p[i]] > self_count for i in (0, 1))

    if not all(supported(s, p) for s in (0, 1) for p in live[s]):
        return False
    for s, p in reversed(cert.deletions):
        if type(s) is not int or s not in (0, 1) or p not in available[s]:
            return False
        if p in live[s] or supported(s, p):
            return False
        live[s].add(p)
        for i in (0, 1):
            counts[s, i, p[i]] += 1
    return live == available
