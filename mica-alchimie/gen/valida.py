#!/usr/bin/env python3
# Validator for Mica Alchimie.
# task-maker passes 1-indexed subtask IDs: 1=small, 2=single-source, 3=full

import sys

st = int(sys.argv[2]) if len(sys.argv) >= 3 else 3
lines = open(sys.argv[1]).readlines()

T = int(lines[0].strip())
assert 1 <= T <= 20000, f"T={T} out of global range [1, 20000]"
assert len(lines) >= T + 1, f"Expected at least {T+1} lines, got {len(lines)}"

BASE = {"apa", "aer", "pamant", "foc"}
elements = set(BASE)
seen_reactions = set()

for i in range(1, T + 1):
    line = lines[i].strip()
    assert "=>" in line, f"Line {i}: missing '=>' in '{line}'"
    lhs, rhs = line.split("=>", 1)
    result = rhs.strip()
    assert result, f"Line {i}: empty result"
    elements.add(result)

    prereqs = [p.strip() for p in lhs.split("+")]
    assert all(prereqs), f"Line {i}: empty prerequisite in '{line}'"
    for p in prereqs:
        elements.add(p)

    key = (frozenset(prereqs), result)
    assert key not in seen_reactions, f"Line {i}: duplicate reaction '{line}'"
    seen_reactions.add(key)

    if st == 2:
        assert len(prereqs) == 1, (
            f"Subtask 2 violation on line {i}: "
            f"transition has {len(prereqs)} prerequisites (expected exactly 1): '{line}'"
        )

if st == 1:
    N = len(elements)
    assert T <= 50, f"Subtask 1: T={T} > 50"
    assert N <= 50, f"Subtask 1: N={N} > 50 (got {sorted(elements)})"
