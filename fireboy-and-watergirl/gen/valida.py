#!/usr/bin/env python3
# Validator for Fireboy & Watergirl.
# task-maker passes: argv[1]=input_file, argv[2]=subtask_id (1-indexed)
#   Subtask 1 (basic):    N,M<=6, no doors/fire/water
#   Subtask 2 (no-doors): no door/button cells (fire/water OK)
#   Subtask 3 (full):     only global constraints

import sys

input_file = sys.argv[1]
st = int(sys.argv[2]) if len(sys.argv) >= 3 else 3

with open(input_file) as f:
    lines = f.read().split()

idx = 0
N = int(lines[idx]); idx += 1
M = int(lines[idx]); idx += 1

assert 1 <= N <= 20, f"N={N} out of range"
assert 1 <= M <= 20, f"M={M} out of range"

B_count = G_count = IB_count = IG_count = 0
door_ids = set()
button_ids = set()
has_fire = has_water = has_doors = False

for i in range(N):
    for j in range(M):
        v = lines[idx]; idx += 1
        if v == 'B': B_count += 1
        elif v == 'G': G_count += 1
        elif v == 'IB': IB_count += 1
        elif v == 'IG': IG_count += 1
        elif v == 'F': has_fire = True
        elif v == 'A': has_water = True
        elif v == '#' or v == '.': pass
        elif v[0] == 'U':
            nr = int(v[1:])
            assert nr not in door_ids, f"Duplicate door U{nr}"
            door_ids.add(nr)
            has_doors = True
        elif v[0] == 'B' and len(v) > 1:
            nr = int(v[1:])
            assert nr not in button_ids, f"Duplicate button B{nr}"
            button_ids.add(nr)
            has_doors = True
        else:
            assert False, f"Unknown cell value '{v}' at ({i},{j})"

assert B_count == 1, f"Expected 1 'B', got {B_count}"
assert G_count == 1, f"Expected 1 'G', got {G_count}"
assert IB_count == 1, f"Expected 1 'IB', got {IB_count}"
assert IG_count == 1, f"Expected 1 'IG', got {IG_count}"
assert door_ids == button_ids, f"Door ids {door_ids} don't match button ids {button_ids}"
assert len(door_ids) <= 4, f"Too many door pairs: {len(door_ids)}"

if st == 1:
    assert N <= 6 and M <= 6, f"Subtask 1: N={N},M={M} exceed 6x6"
    assert not has_fire,  "Subtask 1: fire cells not allowed"
    assert not has_water, "Subtask 1: water cells not allowed"
    assert not has_doors, "Subtask 1: door/button cells not allowed"

if st == 2:
    assert not has_fire,  "Subtask 2: fire cells not allowed"
    assert not has_water, "Subtask 2: water cells not allowed"
