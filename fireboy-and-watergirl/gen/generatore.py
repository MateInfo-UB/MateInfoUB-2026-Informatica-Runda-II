#!/usr/bin/env python3
"""
Strong generator for Fireboy & Watergirl.
Always generates solvable maps by verifying with BFS.

Test distribution (20 tests total):
  0-3:   Tiny grids (4x4 to 6x6), no doors/hazards         [backtracking]
  4-7:   Small grids (6x6 to 9x9), with 1 door             [bfs]
  8-11:  Medium grids (9x9 to 13x13), doors + hazards       [bfs / solution.py]
  12-15: Large grids (13x13 to 17x17), complex              [solution.py]
  16-19: Stress grids (17x17 to 20x20), all features        [solution.py stress]
"""

import sys
import random
from collections import deque


# ---------------------------------------------------------------------------
# BFS solvability checker (mirrors the checker logic)
# ---------------------------------------------------------------------------

def _get_door_button_map(grid, N, M):
    """Returns dict: door_pos -> button_pos."""
    doors = {}   # id -> (r, c)
    buttons = {}  # id -> (r, c)
    for i in range(N):
        for j in range(M):
            cell = grid[i][j]
            if len(cell) > 1 and cell[0] == 'U' and cell[1:].isdigit():
                doors[int(cell[1:])] = (i, j)
            elif len(cell) > 1 and cell[0] == 'B' and cell[1:].isdigit():
                buttons[int(cell[1:])] = (i, j)
    result = {}
    for id_, dpos in doors.items():
        if id_ in buttons:
            result[dpos] = buttons[id_]
    return result


def _is_door_cell(cell):
    return len(cell) > 1 and cell[0] == 'U' and cell[1:].isdigit()


def _neighbors(x, y, avoid, grid, N, M):
    result = []
    for dx, dy in [(-1, 0), (1, 0), (0, 1), (0, -1), (0, 0)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < N and 0 <= ny < M:
            cell = grid[nx][ny]
            if cell != '#' and cell != avoid:
                result.append((nx, ny))
    return result


def _doors_valid(bx, by, gx, gy, grid, door_to_button):
    bc = grid[bx][by]
    gc = grid[gx][gy]
    if _is_door_cell(bc) and door_to_button.get((bx, by)) != (gx, gy):
        return False
    if _is_door_cell(gc) and door_to_button.get((gx, gy)) != (bx, by):
        return False
    return True


def is_solvable(grid, N, M):
    """Returns True if BFS finds a solution."""
    b_start = g_start = None
    has_ib = has_ig = False
    for i in range(N):
        for j in range(M):
            c = grid[i][j]
            if c == 'B':
                b_start = (i, j)
            elif c == 'G':
                g_start = (i, j)
            elif c == 'IB':
                has_ib = True
            elif c == 'IG':
                has_ig = True
    if b_start is None or g_start is None or not has_ib or not has_ig:
        return False

    door_to_button = _get_door_button_map(grid, N, M)
    start = (b_start[0], b_start[1], g_start[0], g_start[1])
    visited = {start}
    queue = deque([start])

    while queue:
        bx, by, gx, gy = queue.popleft()
        if grid[bx][by] == 'IB' and grid[gx][gy] == 'IG':
            return True
        for nbx, nby in _neighbors(bx, by, 'A', grid, N, M):
            for ngx, ngy in _neighbors(gx, gy, 'F', grid, N, M):
                if not _doors_valid(nbx, nby, ngx, ngy, grid, door_to_button):
                    continue
                state = (nbx, nby, ngx, ngy)
                if state not in visited:
                    visited.add(state)
                    queue.append(state)
    return False


# ---------------------------------------------------------------------------
# Grid construction helpers
# ---------------------------------------------------------------------------

def _pick_positions(grid, N, M, count, exclude):
    """Pick `count` distinct free positions not in `exclude`."""
    free = [(i, j) for i in range(N) for j in range(M)
            if grid[i][j] == '.' and (i, j) not in exclude]
    if len(free) < count:
        return None
    return random.sample(free, count)


def make_random_grid(N, M, num_doors, fire_cells, water_cells, wall_prob):
    """
    Build a random grid.  Returns (grid, N, M) or None if placement fails.
    """
    grid = [['.' for _ in range(M)] for _ in range(N)]
    taken = set()

    # Place B, G, IB, IG
    all_cells = [(i, j) for i in range(N) for j in range(M)]
    if len(all_cells) < 4 + 2 * num_doors + fire_cells + water_cells:
        return None
    corners = random.sample(all_cells, 4)
    b_pos, g_pos, ib_pos, ig_pos = corners
    grid[b_pos[0]][b_pos[1]] = 'B'
    grid[g_pos[0]][g_pos[1]] = 'G'
    grid[ib_pos[0]][ib_pos[1]] = 'IB'
    grid[ig_pos[0]][ig_pos[1]] = 'IG'
    taken.update(corners)

    # Place door-button pairs
    for d_id in range(1, num_doors + 1):
        placed = False
        for _ in range(200):
            dp = (random.randint(0, N - 1), random.randint(0, M - 1))
            bp = (random.randint(0, N - 1), random.randint(0, M - 1))
            if dp not in taken and bp not in taken and dp != bp:
                grid[dp[0]][dp[1]] = f'U{d_id}'
                grid[bp[0]][bp[1]] = f'B{d_id}'
                taken.add(dp)
                taken.add(bp)
                placed = True
                break
        if not placed:
            return None

    # Place fire (watergirl can't enter)
    for _ in range(fire_cells):
        for _ in range(200):
            fp = (random.randint(0, N - 1), random.randint(0, M - 1))
            if fp not in taken:
                grid[fp[0]][fp[1]] = 'F'
                taken.add(fp)
                break

    # Place water (fireboy can't enter)
    for _ in range(water_cells):
        for _ in range(200):
            wp = (random.randint(0, N - 1), random.randint(0, M - 1))
            if wp not in taken:
                grid[wp[0]][wp[1]] = 'A'
                taken.add(wp)
                break

    # Place walls
    for i in range(N):
        for j in range(M):
            if (i, j) not in taken and random.random() < wall_prob:
                grid[i][j] = '#'

    return grid


def generate_solvable(seed_base, N, M, num_doors=0, fire_cells=0,
                      water_cells=0, wall_prob=0.15, max_attempts=500):
    """
    Generate a solvable grid with the given parameters.
    Falls back to a trivial open grid if all attempts fail.
    """
    for attempt in range(max_attempts):
        random.seed(seed_base * 1000 + attempt)
        grid = make_random_grid(N, M, num_doors, fire_cells, water_cells, wall_prob)
        if grid is not None and is_solvable(grid, N, M):
            return grid

    # Fallback: open grid with B/G/IB/IG at corners, 1 door in the middle
    grid = [['.' for _ in range(M)] for _ in range(N)]
    grid[0][0] = 'B'
    grid[0][M - 1] = 'G'
    grid[N - 1][0] = 'IB'
    grid[N - 1][M - 1] = 'IG'
    if num_doors >= 1:
        grid[0][M // 2] = 'U1'
        grid[N - 1][M // 2] = 'B1'
    assert is_solvable(grid, N, M), "Fallback grid must be solvable"
    return grid


# ---------------------------------------------------------------------------
# Test generation
# ---------------------------------------------------------------------------

def get_params(test_nr):
    """
    Return (N, M, num_doors, fire_cells, water_cells, wall_prob) for a test.
    Tests are grouped by difficulty:
      0-3:   tiny, no features
      4-7:   small, 1 door
      8-11:  medium, 1-2 doors, hazards
      12-15: large, 2-3 doors, more hazards
      16-19: stress, 3-4 doors, many hazards
    """
    if test_nr <= 3:
        n = 4 + test_nr % 3       # 4..6
        m = 4 + (test_nr + 1) % 3  # 4..6
        return n, m, 0, 0, 0, 0.10

    if test_nr <= 7:
        t = test_nr - 4
        n = 6 + t % 4             # 6..9
        m = 6 + (t + 1) % 4       # 6..9
        return n, m, 1, 0, 0, 0.12

    if test_nr <= 11:
        t = test_nr - 8
        n = 9 + t * 2             # 9, 11, 13, 15  → clamp to 9..13
        m = 9 + ((t + 1) % 4) * 2
        n = min(n, 13)
        m = min(m, 13)
        doors = 1 + t % 2
        fire = 1 + t
        water = 1 + t
        return n, m, doors, fire, water, 0.15

    if test_nr <= 15:
        t = test_nr - 12
        n = 13 + t * 2            # 13, 15, 17, 17
        m = 13 + ((t + 1) % 3) * 2
        n = min(n, 17)
        m = min(m, 17)
        doors = 2 + t % 2
        fire = 3 + t
        water = 3 + t
        return n, m, doors, fire, water, 0.18

    # 16-19: stress
    t = test_nr - 16
    n = 17 + t % 4               # 17..20
    m = 17 + (t + 1) % 4
    doors = 3 + t % 2
    fire = 6 + t * 2
    water = 6 + t * 2
    return n, m, doors, fire, water, 0.20


def main():
    if len(sys.argv) != 2:
        print("Usage: python generatore.py <test_number>", file=sys.stderr)
        sys.exit(1)

    test_nr = int(sys.argv[1])
    N, M, num_doors, fire_cells, water_cells, wall_prob = get_params(test_nr)

    grid = generate_solvable(
        seed_base=test_nr,
        N=N, M=M,
        num_doors=num_doors,
        fire_cells=fire_cells,
        water_cells=water_cells,
        wall_prob=wall_prob,
    )

    print(N, M)
    for row in grid:
        print(' '.join(row))


if __name__ == '__main__':
    main()
