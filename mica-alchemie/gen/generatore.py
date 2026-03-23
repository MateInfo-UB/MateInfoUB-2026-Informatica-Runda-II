#!/usr/bin/env python3

import sys
import random

from typing import Tuple

random.seed(42)

TEST_NR = int(sys.argv[1])

N_PER_TEST = {
    0: 10,
    1: 10,
    2: 100,
    3: 100,
    4: 1_000,
    5: 1_000,
    6: 10_000,
    7: 10_000,
    8: 10_000,
    9: 10_000,
}

BRANCHOUT_FACTOR_PER_TEST = {
    0: 2,
    1: 6,
    2: 60,
    3: 60,
    4: 40,
    5: 10,
    6: 100,
    7: 20,
    8: 4,
    9: 20,
}

TRANSITIONS_PER_ELEMENT_PER_TEST = {
    0: 1,
    1: 2,
    2: 2,
    3: 4,
    4: 1,
    5: 2,
    6: 1,
    7: 2,
    8: 1,
    9: 2,
}

TARGET_PER_TEST = {i: int(N_PER_TEST[i] * 0.9) - 1 for i in N_PER_TEST}

BRANCHOUT_FACTOR: int = BRANCHOUT_FACTOR_PER_TEST[TEST_NR]
TARGET: int = TARGET_PER_TEST[TEST_NR]
TRANSITIONS_PER_ELEMENT = TRANSITIONS_PER_ELEMENT_PER_TEST[TEST_NR]


def generate_element(element_id: int) -> str:
    if element_id < 4:
        return ["apa", "aer", "pamant", "foc"][element_id]

    if element_id == TARGET:
        return "piatra-filozofala"

    # For now, just print the element.
    return str(element_id)


# Generate transitions.
transitions: list[Tuple[list[str], str]] = []

for element_id in range(4, N_PER_TEST[TEST_NR]):
    for _ in range(random.randint(1, TRANSITIONS_PER_ELEMENT)):
        pre_elements = random.randint(1, min(element_id, BRANCHOUT_FACTOR))
        elements: set[int] = set()
        while len(elements) < pre_elements:
            elements.add(random.randint(0, element_id - 1))

        transitions.append(
            ([generate_element(i) for i in elements], generate_element(element_id))
        )

# Print the board.
print(len(transitions))
for pre, post in transitions:
    print(f"{" + ".join(pre)} => {post}")
