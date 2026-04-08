#!/usr/bin/env python3
"""
Test generator for Mica Alchimie.

Features:
  - String element names (syllable-based) instead of bare numbers.
  - Dead-end elements: reachable from base but not needed for piatra-filozofala.
  - Multiple alternative transitions that produce piatra-filozofala.
  - Optional chain structure: forces elem[i] to depend on elem[i-1],
    stress-testing solutions that must respect strict ordering.
  - Extra alternative transitions per intermediate element (n_extra > 0).
  - Duplicate-transition guard (checker rejects duplicate (from_set, to) pairs).

Usage: python3 generatore.py <test_id> [seed]
"""

import sys
import random

TEST_NR = int(sys.argv[1])
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42 + TEST_NR * 137
rng = random.Random(SEED)

BASE = ["apa", "aer", "pamant", "foc"]
TARGET = "piatra-filozofala"

# 105 two-character syllables -> 11025 unique 2-syllable names,
# 1157625 unique 3-syllable names. More than enough for N <= 10000.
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
    """Return a unique element name not already in `used`."""
    while True:
        length = rng.choices([2, 3], weights=[3, 1])[0]
        name = "".join(rng.choice(SYLLABLES) for _ in range(length))
        if name not in used:
            used.add(name)
            return name


def make_prereqs(available: list, max_pre: int, must_include=None) -> list:
    """
    Sample 1..max_pre elements from `available`.
    If `must_include` is given and present, it is always included.
    """
    n = rng.randint(1, min(max_pre, len(available)))
    if must_include is not None and must_include in available:
        others = [e for e in available if e != must_include]
        n_other = min(n - 1, len(others))
        chosen = [must_include] + rng.sample(others, n_other)
    else:
        chosen = rng.sample(available, n)
    return chosen


# ---------------------------------------------------------------------------
# Test configurations
# (n_main, max_prereqs, n_dead, n_alt_target, n_extra_per_elem, structure)
#
#   n_main          : intermediate elements on the main path to piatra-filozofala
#   max_prereqs     : max prerequisites per individual transition
#   n_dead          : dead-end elements added after main path
#   n_alt_target    : extra alternative transitions for piatra-filozofala
#   n_extra_per_elem: extra alternative transitions per intermediate element
#   structure       : "random" | "chain"
#       "chain"  -> elem[i] must depend on elem[i-1] (forces strict ordering)
#       "random" -> elem[i] depends on an arbitrary subset of earlier elements
# ---------------------------------------------------------------------------
CONFIGS = {
    #        n_main  max_p  n_dead  n_alt  n_extra  structure
    0:  (      6,      2,      0,      0,      0,   "random"),
    1:  (      8,      3,      3,      1,      0,   "random"),
    2:  (     60,      5,     10,      2,      0,   "chain"),
    3:  (     70,      8,     15,      3,      1,   "random"),
    4:  (    500,     15,     50,      3,      0,   "random"),
    5:  (    700,      5,    100,      3,      1,   "chain"),
    6:  (   2000,     50,    200,      5,      0,   "random"),
    7:  (   3000,     20,    500,      5,      1,   "chain"),
    8:  (   7000,      3,    500,      5,      0,   "random"),
    9:  (   7000,     20,   1000,     10,      1,   "random"),
}

n_main, max_pre, n_dead, n_alt, n_extra, structure = CONFIGS[TEST_NR]

used_names = set(BASE + [TARGET])
main_elements = [fresh_name(used_names) for _ in range(n_main)]

transitions: list[tuple[list[str], str]] = []
seen: set[tuple[frozenset, str]] = set()


def add_transition(prereqs: list, result: str) -> bool:
    """Add a transition if it is not a duplicate. Returns True if added."""
    key = (frozenset(prereqs), result)
    if key in seen:
        return False
    seen.add(key)
    transitions.append((list(prereqs), result))
    return True


# ---------------------------------------------------------------------------
# Main path: produce each intermediate element in topological order.
# ---------------------------------------------------------------------------
available = list(BASE)

for i, elem in enumerate(main_elements):
    must = main_elements[i - 1] if (structure == "chain" and i > 0) else None
    prereqs = make_prereqs(available, max_pre, must_include=must)
    add_transition(prereqs, elem)

    for _ in range(n_extra):
        prereqs2 = make_prereqs(available, max_pre, must_include=must)
        add_transition(prereqs2, elem)

    available.append(elem)

# ---------------------------------------------------------------------------
# Transition(s) to piatra-filozofala.
# ---------------------------------------------------------------------------
prereqs = make_prereqs(available, max_pre)
add_transition(prereqs, TARGET)

attempts = 0
while sum(1 for _, r in transitions if r == TARGET) <= n_alt and attempts < n_alt * 10:
    prereqs = make_prereqs(available, max_pre)
    add_transition(prereqs, TARGET)
    attempts += 1

# ---------------------------------------------------------------------------
# Dead-end elements: reachable from base but not on any path to the target.
# ---------------------------------------------------------------------------
dead_pool = list(available)
for _ in range(n_dead):
    dead_name = fresh_name(used_names)
    prereqs = make_prereqs(dead_pool, max_pre)
    add_transition(prereqs, dead_name)
    dead_pool.append(dead_name)

# ---------------------------------------------------------------------------
# Output (shuffled so the solver cannot rely on input order).
# ---------------------------------------------------------------------------
rng.shuffle(transitions)

print(len(transitions))
for pre, post in transitions:
    print(" + ".join(pre) + " => " + post)
