#!/usr/bin/env python3
"""
Test generator for Mica Alchimie.
Usage: python3 generatore.py <seed> <n_main> <max_pre> <n_dead> <n_alt> <n_extra> <structure>
  seed      : random seed
  n_main    : intermediate elements on the main path to piatra-filozofala
  max_pre   : max prerequisites per transition (1 = single-source)
  n_dead    : dead-end elements (reachable but not needed for piatra-filozofala)
  n_alt     : extra alternative transitions for piatra-filozofala
  n_extra   : extra alternative transitions per intermediate element
  structure : "chain" | "random"
    "chain"  -> elem[i] must depend on elem[i-1] (forces strict ordering)
    "random" -> elem[i] depends on an arbitrary subset of earlier elements
"""

import sys
import random

SEED      = int(sys.argv[1])
N_MAIN    = int(sys.argv[2])
MAX_PRE   = int(sys.argv[3])
N_DEAD    = int(sys.argv[4])
N_ALT     = int(sys.argv[5])
N_EXTRA   = int(sys.argv[6])
STRUCTURE = sys.argv[7]  # "chain" or "random"

rng = random.Random(SEED)

BASE = ["apa", "aer", "pamant", "foc"]
TARGET = "piatra-filozofala"

# 105 two-character syllables -> enough unique names for N <= 10000.
SYLLABLES = [
    "ab", "ac", "ad", "ag", "al", "am", "an", "ar", "at", "av",
    "ba", "be", "bi", "bo", "bu", "ca", "ce", "ci", "co", "cu",
    "da", "de", "di", "do", "du", "el", "em", "en", "er", "es",
    "fa", "fe", "fi", "fo", "fu", "ga", "ge", "gi", "go", "gu",
    "ha", "he", "hi", "ho", "ia", "ie", "il", "im", "in", "ir",
    "la", "le", "li", "lo", "lu", "ma", "me", "mi", "mo", "mu",
    "na", "ne", "ni", "no", "nu", "ob", "oc", "ol", "om", "on",
    "pa", "pe", "pi", "po", "pu", "ra", "re", "ri", "ro", "ru",
    "sa", "se", "si", "so", "su", "ta", "te", "ti", "to", "tu",
    "ul", "um", "un", "ur", "us", "va", "ve", "vi", "vo", "vu",
    "za", "ze", "zi", "zo", "zu",
]


def fresh_name(used: set) -> str:
    while True:
        length = rng.choices([2, 3], weights=[3, 1])[0]
        name = "".join(rng.choice(SYLLABLES) for _ in range(length))
        if name not in used:
            used.add(name)
            return name


def make_prereqs(available: list, max_pre: int, must_include=None) -> list:
    n = rng.randint(1, min(max_pre, len(available)))
    if must_include is not None and must_include in available:
        others = [e for e in available if e != must_include]
        n_other = min(n - 1, len(others))
        chosen = [must_include] + rng.sample(others, n_other)
    else:
        chosen = rng.sample(available, n)
    return chosen


used_names = set(BASE + [TARGET])
main_elements = [fresh_name(used_names) for _ in range(N_MAIN)]

transitions: list[tuple[list[str], str]] = []
seen: set[tuple[frozenset, str]] = set()


def add_transition(prereqs: list, result: str) -> bool:
    key = (frozenset(prereqs), result)
    if key in seen:
        return False
    seen.add(key)
    transitions.append((list(prereqs), result))
    return True


# Main path: produce each intermediate element in topological order.
available = list(BASE)

for i, elem in enumerate(main_elements):
    must = main_elements[i - 1] if (STRUCTURE == "chain" and i > 0) else None
    prereqs = make_prereqs(available, MAX_PRE, must_include=must)
    add_transition(prereqs, elem)

    for _ in range(N_EXTRA):
        prereqs2 = make_prereqs(available, MAX_PRE, must_include=must)
        add_transition(prereqs2, elem)

    available.append(elem)

# Transition(s) to piatra-filozofala.
prereqs = make_prereqs(available, MAX_PRE)
add_transition(prereqs, TARGET)

attempts = 0
while sum(1 for _, r in transitions if r == TARGET) <= N_ALT and attempts < N_ALT * 10:
    prereqs = make_prereqs(available, MAX_PRE)
    add_transition(prereqs, TARGET)
    attempts += 1

# Dead-end elements.
dead_pool = list(available)
for _ in range(N_DEAD):
    dead_name = fresh_name(used_names)
    prereqs = make_prereqs(dead_pool, MAX_PRE)
    add_transition(prereqs, dead_name)
    dead_pool.append(dead_name)

# Output (shuffled so the solver cannot rely on input order).
rng.shuffle(transitions)

print(len(transitions))
for pre, post in transitions:
    print(" + ".join(pre) + " => " + post)
