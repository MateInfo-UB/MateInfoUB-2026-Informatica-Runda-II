#! /bin/env python3

from typing import Tuple

nr_transitions = int(input())

owned: set[str] = set(["apa", "foc", "pamant", "aer"])
transitions: list[Tuple[set[str], str]] = []

for _ in range(nr_transitions):
    tokens = input().split()
    assert len(tokens) >= 3
    assert tokens[-2] == "=>"

    result = tokens[-1]
    tokens = tokens[:-2]

    assert all([i == "+" for i in tokens[1::2]])
    source = tokens[::2]
    assert len(source) == len(set(source))
    assert "+" not in source

    transitions.append((set(source), result))

operations: list[str] = []
progress = True

while progress:
    progress = False
    for source_elements, target_element in transitions:
        if target_element in owned:
            continue

        if all(i in owned for i in source_elements):
            owned.add(target_element)
            operations.append(" + ".join(source_elements) + " => " + target_element)
            progress = True

assert "piatra-filozofala" in owned

print(len(operations))
for op in operations:
    print(op)
