from itertools import product
from dataclasses import replace
from unittest import TestCase
from axis_core import solve, verify


def naive(a,b):
    def prune(first,other):
        return {p for p in first
                if all(any(q!=p and p[d]==q[d] for q in other) for d in (0,1))}
    while True:
        x,y=prune(a,b),prune(b,a)
        if (a,b)==(x,y):
            return x,y
        a,b=x,y


class Core(TestCase):
    def test_exhaustive_two_by_three(self):
        cells=list(product(range(2),range(3)))
        for states in product(range(4), repeat=len(cells)):
            a={p for p,t in zip(cells,states) if t&1}
            b={p for p,t in zip(cells,states) if t&2}
            sol=solve(a,b)
            self.assertEqual((sol.left,sol.right),naive(a,b))
            self.assertTrue(verify(a,b,sol))

    def test_identical_positions_are_not_neighbours(self):
        p=('blue',None)
        sol=solve([p,p],[p])
        self.assertFalse(sol.left or sol.right)
        self.assertTrue(verify([p],[p],sol))

    def test_long_cascade(self):
        n=20000
        a=[(k,k) for k in range(n)]
        b=[(k,k+1) for k in range(n-1)]
        sol=solve(a,b)
        self.assertFalse(sol.left or sol.right)
        self.assertEqual(len(sol.deletions),2*n-1)
        self.assertTrue(verify(a,b,sol))

    def test_malformed(self):
        with self.assertRaises(ValueError):
            solve([(1,2,3)],[])

    def test_false_certificates(self):
        a={(0,0),(1,1),(3,3)}
        b={(1,0),(0,1)}
        sol=solve(a,b)
        self.assertTrue(verify(a,b,sol))
        self.assertFalse(verify(a,b,replace(sol,deletions=())))
        self.assertFalse(verify(a,b,replace(sol,left=frozenset(a))))
        self.assertFalse(verify(a,b,replace(sol,deletions=sol.deletions*2)))
        fake=replace(sol,left=frozenset(),right=frozenset(),
                     deletions=tuple((s,p) for s,x in enumerate([a,b]) for p in x))
        self.assertFalse(verify(a,b,fake))
