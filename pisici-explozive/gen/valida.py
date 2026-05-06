#!/usr/bin/env python3
import sys

# task-maker passes 1-indexed subtask IDs
# 1=only-s, 2=small-n (N<=30), 3=no-s, 4=full (N<=1000000)
st = int(sys.argv[2]) if len(sys.argv) >= 3 else 4

lines = open(sys.argv[1]).readlines()
T = int(lines[0])
assert 1 <= T <= 10, f"T={T} out of range"
assert len(lines) == 1 + 2 * T, f"expected {1 + 2*T} lines, got {len(lines)}"

max_n = 20 if st == 2 else 1_000_000

for i in range(T):
    n = int(lines[1 + 2 * i])
    assert 1 <= n <= max_n, f"test {i+1}: n={n} exceeds max {max_n} for subtask {st}"

    if st == 1 or st == 3:
        cards_line = lines[2 + 2 * i]
        cards = set(cards_line.split())
        if st == 1:
            assert cards <= {'S'}, f"test {i+1}: subtask 1 allows only S, found {cards}"
        else:  # st == 3
            assert 'S' not in cards, f"test {i+1}: subtask 3 forbids S, found S"
