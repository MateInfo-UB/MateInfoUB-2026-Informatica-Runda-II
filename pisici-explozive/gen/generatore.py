#!/usr/bin/env python3
import sys
import random

seed = int(sys.argv[1])
max_n = int(sys.argv[2])
letters = list(sys.argv[3]) if len(sys.argv) > 3 else ["S", "E", "A"]

random.seed(seed)

T = 10
tests = []


def rand_deck(n, alphabet=None):
    if alphabet is None:
        alphabet = letters
    return [random.choice(alphabet) for _ in range(n)]


# Pure single-type tests (one per letter)
for card in letters:
    n = random.randint(1, max_n)
    tests.append([card] * n)

# Two-type mix tests (only if >= 2 distinct letters)
pairs = [
    (letters[i], letters[j])
    for i in range(len(letters))
    for j in range(i + 1, len(letters))
]
for k, (a, b) in enumerate(pairs):
    n = random.randint(1, max_n)
    deck = rand_deck(n, [a, b])
    tests.append(deck)

# A mix of E and A with some S towards the end.
if len(letters) == 3:
    deck = rand_deck(max_n - 3, "EA")
    deck = deck[:-10] + ["S"] + deck[-10:-5] + ["S"] + deck[-5:]
    tests.append(deck)
    tests.append(deck + ["S"])

# Fill remaining slots with large random tests (leaving room for stress)
while len(tests) < T - 1:
    n = random.randint(max(1, max_n * 3 // 4), max_n)
    tests.append(rand_deck(n))

# Always last: maximum-size stress test
tests.append(rand_deck(max_n))

assert len(tests) == T
print(T)
for deck in tests:
    print(len(deck))
    print(" ".join(deck))
