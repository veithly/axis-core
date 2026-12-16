# Axis core

Find the largest supported pair of sparse two-dimensional datasets.
Each retained point must have a **different** point in the opposite dataset
on the same row, and a **different** point there on the same column.
Both sides obey the rule. Coordinates may be arbitrary hashable values.
A point appearing on both sides cannot support its own twin.

Python 3.10+, no dependencies. Copy `axis_core.py` into your project.

>>> from axis_core import solve, verify
>>> a = [(0, 0), (1, 1), (3, 0)]
>>> b = [(0, 1), (1, 0)]
>>> result = solve(a, b)
>>> sorted(result.left), sorted(result.right)
([(0, 0), (1, 1)], [(0, 1), (1, 0)])
>>> result.deletions
((0, (3, 0)),)
>>> verify(a, b, result)
True

## Why it works

Each row or column bucket with two donors supports every opposite point.
A singleton supports all but the identical point. When a bucket empties,
queue all remaining opposite points on that axis. A queued failure is
permanent because donors only disappear. Each removal is therefore forced
in any supported pair. At termination the survivors support one another,
so they form the unique largest solution.

Buckets cross each threshold at most once. Including initial construction,
all full-bucket scans sum to linear size. Under ordinary constant-average
hashing, both runtime and storage are O(number of input points). The
verifier uses a separate algorithm: check the survivors with counters,
then insert deleted points in reverse order, checking each had no support
on at least one axis at deletion. It does not rerun the solver.
Certificates use colour 0 for left and 1 for right; deletion order need
not be unique. The verifier expects well-formed pairs and certificate
fields, not arbitrary serialized input.

Run `python -m unittest -q` and `python -m doctest README.md`. Tests cover
all 4,096 two-by-three boards, duplicate cells, forged certificates and a
39,999-point cascade. MIT licensed.
