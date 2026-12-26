# -*- coding: utf-8 -*-
"""Batch WI helper (read-only): which technologies a team is GUARANTEED to know when it knows a given one.

From the live tree (content/r8/tech_tree_r8.tsv: and_prereqs = all required, or_prereqs = one of them required):
G(t) = {t} + union of G(a) over the AND prerequisites + intersection of G(o) over the OR prerequisites.
Used by ai_wi.py's rule check: a WI improvement must be worth less to the worker AI than the best live improvement
of its plot in every state of knowledge that is possible, i.e. counting only live rungs the team is sure to have.
Run: python techclosure.py TECH_A [TECH_B ...]   prints which of the named technologies are guaranteed by the first.
"""
import sys
import live_index

D = live_index.load()
_G = {}


def guaranteed(t, _stack=()):
    if t in _G:
        return _G[t]
    v = D["tech"].get(t)
    if v is None or t in _stack:
        return frozenset([t])
    s = set([t])
    st = _stack + (t,)
    for a in (v["andp"] or "").split():
        s |= guaranteed(a, st)
    ors = (v["orp"] or "").split()
    if ors:
        inter = None
        for o in ors:
            g = guaranteed(o, st)
            inter = set(g) if inter is None else inter & g
        s |= inter
    _G[t] = frozenset(s)
    return _G[t]


def closure(techs):
    s = set()
    for t in techs:
        s |= guaranteed(t)
    return s


if __name__ == "__main__":
    g = guaranteed(sys.argv[1])
    print(sys.argv[1], "guarantees %d technologies" % len(g))
    for t in sys.argv[2:]:
        print("  %-40s %s" % (t, "yes" if t in g else "no"))
