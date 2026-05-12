#!/usr/bin/env python3
"""
Test generator for Fireboy & Watergirl.

Usage: python3 generatore.py <seed> <N> <M> [features]
  seed     : random seed
  N, M     : grid dimensions
  features : comma-separated subset of "doors,fire,water"
             special value "fire_barrier" or "water_barrier" forces a blocking wall

Strategy: path-first + optional barriers.
  1. Lay BFS paths for Fireboy and Watergirl.
  2. For *_barrier: fill one column/row with hazard, paths go around it.
  3. For doors: insert a door on B path whose button is on G path.
  4. Fill remaining cells with walls, verify solvability.
"""

import sys
import random
from collections import deque

SEED     = int(sys.argv[1])
N        = int(sys.argv[2])
M        = int(sys.argv[3])
FEATURES   = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else set()
WALL_RATIO = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0  # fraction of wall candidates to attempt

rng = random.Random(SEED)

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def bfs_path(start, end, n, m, blocked):
    prev = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur == end:
            path = []
            while cur is not None:
                path.append(cur)
                cur = prev[cur]
            path.reverse()
            return path
        x, y = cur
        dirs = [(-1,0),(1,0),(0,-1),(0,1)]
        rng.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = x+dx, y+dy
            nxt = (nx, ny)
            if 0 <= nx < n and 0 <= ny < m and nxt not in prev and nxt not in blocked:
                prev[nxt] = cur
                q.append(nxt)
    return None

def reachable(start, end, n, m, blocked):
    prev = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        if (x,y) == end:
            return True
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            nx, ny = x+dx, y+dy
            nxt = (nx, ny)
            if 0 <= nx < n and 0 <= ny < m and nxt not in prev and nxt not in blocked:
                prev.add(nxt)
                q.append(nxt)
    return False

def is_solvable(grid, n, m):
    b_start = g_start = ib_pos = ig_pos = None
    for i in range(n):
        for j in range(m):
            v = grid[i][j]
            if v == 'B': b_start = (i,j)
            elif v == 'G': g_start = (i,j)
            elif v == 'IB': ib_pos = (i,j)
            elif v == 'IG': ig_pos = (i,j)

    if None in (b_start, g_start, ib_pos, ig_pos):
        return False

    def is_door(v): return len(v) > 1 and v[0] == 'U'
    def btn_for(v): return 'B' + v[1:]

    def doors_ok(bx, by, gx, gy):
        bv, gv = grid[bx][by], grid[gx][gy]
        if is_door(bv) and gv != btn_for(bv): return False
        if is_door(gv) and bv != btn_for(gv): return False
        return True

    def nb(x, y, avoid):
        res = []
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1),(0,0)]:
            nx, ny = x+dx, y+dy
            if 0 <= nx < n and 0 <= ny < m:
                v = grid[nx][ny]
                if v != '#' and v != avoid:
                    res.append((nx,ny))
        return res

    start = (b_start[0], b_start[1], g_start[0], g_start[1])
    visited = {start}
    q = deque([start])
    while q:
        bx, by, gx, gy = q.popleft()
        if (bx,by) == ib_pos and (gx,gy) == ig_pos:
            return True
        for nbx, nby in nb(bx, by, 'A'):
            for ngx, ngy in nb(gx, gy, 'F'):
                if doors_ok(nbx, nby, ngx, ngy):
                    ns = (nbx, nby, ngx, ngy)
                    if ns not in visited:
                        visited.add(ns)
                        q.append(ns)
    return False

def output_grid(grid, n, m):
    print(n, m)
    for row in grid:
        print(' '.join(row))

# ---------------------------------------------------------------------------
# barrier generation: force players around a hazard wall
# ---------------------------------------------------------------------------

def make_barrier_grid(hazard, n, m):
    """
    Build a grid where a hazard strip forces one player to detour via the bottom.

    Layout (fire example, n=8 m=10):
      - Row 0: open with G on left, IG on right (Watergirl's goal row)
      - Rows 1..n-2: hazard column fills col mid except bottom row
      - Row n-1: open detour row with B on left and IB on right
      - The top row is fully open so ignore_fire can shortcut directly.
      - Correct solution: Watergirl detours via bottom row.

    hazard='F': Watergirl blocked, Fireboy trivial (both on same side)
    hazard='A': Fireboy blocked, Watergirl trivial (both on same side)
    """
    grid = [['.' for _ in range(m)] for _ in range(n)]

    mid = m // 2
    # Hazard column spans rows 0..n-2 (blocks direct path across top/bottom of grid).
    # Row n-1 is fully open — this is the DETOUR row.
    # The ignore-hazard solution cuts across row 0 (or row n-1 for water) through the hazard.
    # The correct solution detours via columns 0 and m-1, connected through the open row.
    for r in range(n - 1):
        grid[r][mid] = hazard

    if hazard == 'F':
        # Fire blocks Watergirl: G at top-left, IG at top-right.
        # Direct path: right along row 0 through fire at (0, mid).
        # Correct path: down col 0, across row n-1, up col m-1.
        # Fireboy: stays in bottom row, trivial.
        gx, gy   = 0, 0
        igx, igy = 0, m - 1
        bx, by   = n - 1, 1
        ibx, iby = n - 1, m - 2
    else:
        # Water blocks Fireboy: B at bottom-left, IB at bottom-right.
        # Direct path: right along row n-1 through water at (n-1, mid).
        # Correct path: up col 0, across row 0, down col m-1.
        # Water at col mid, rows 0..n-2 => row n-1 col mid is open.
        # Actually for water we place barrier in row n-1 via symmetry:
        # flip: hazard spans rows 1..n-1, row 0 is detour row.
        for r in range(n - 1):
            grid[r][mid] = '.'   # clear the fire placements
        for r in range(1, n):
            grid[r][mid] = hazard
        bx, by   = n - 1, 0
        ibx, iby = n - 1, m - 1
        gx, gy   = 0, 1
        igx, igy = 0, m - 2

    grid[bx][by]   = 'B'
    grid[gx][gy]   = 'G'
    grid[ibx][iby] = 'IB'
    grid[igx][igy] = 'IG'

    # Wall off interior cells to funnel players along the edges.
    # Keep col 0, col m-1, and the hazard column open; wall everything else in interior rows.
    if hazard == 'F':
        # Keep row 0, row n-1, col 0, col m-1 open.
        for r in range(1, n - 1):
            for c in range(1, m - 1):
                if grid[r][c] == '.':
                    grid[r][c] = '#'
    else:
        # Keep row 0, row n-1, col 0, col m-1 open.
        for r in range(1, n - 1):
            for c in range(1, m - 1):
                if grid[r][c] == '.':
                    grid[r][c] = '#'

    if not is_solvable(grid, n, m):
        for r in range(n):
            for c in range(m):
                if grid[r][c] == '#':
                    grid[r][c] = '.'

    return grid

# ---------------------------------------------------------------------------
# main generation
# ---------------------------------------------------------------------------

def make_barrier_door_grid(hazard, n, m):
    """
    Barrier grid (same layout as make_barrier_grid) PLUS a required door.

    For hazard='F' (fire):
      Fireboy is in the bottom row; we place door U1 in the middle of his path
      and button B1 on Watergirl's detour path (col 0 or col m-1).
      - ignore_fire fails because Watergirl shortcuts through fire.
      - ignore_doors fails because the door is required for Fireboy.

    For hazard='A' (water):
      Watergirl is in the top row; we place door U1 in the middle of her path
      and button B1 on Fireboy's detour path (col 0 or col m-1).
    """
    grid = make_barrier_grid(hazard, n, m)

    # Find positions
    b_start = g_start = ib_pos = ig_pos = None
    for i in range(n):
        for j in range(m):
            v = grid[i][j]
            if v == 'B': b_start = (i,j)
            elif v == 'G': g_start = (i,j)
            elif v == 'IB': ib_pos = (i,j)
            elif v == 'IG': ig_pos = (i,j)

    if hazard == 'F':
        # Fireboy in bottom row: B at (n-1,1), IB at (n-1,m-2).
        # Place door at midpoint of Fireboy's row, button on col 0 (Watergirl's detour path).
        door_col = (1 + (m - 2)) // 2
        door_r, door_c = n - 1, door_col
        btn_r, btn_c = n // 2, 0          # col 0 is always open in the barrier
    else:
        # Watergirl in top row: G at (0,1), IG at (0,m-2).
        door_col = (1 + (m - 2)) // 2
        door_r, door_c = 0, door_col
        btn_r, btn_c = n // 2, m - 1      # col m-1 is always open

    grid[door_r][door_c] = 'U1'
    grid[btn_r][btn_c]   = 'B1'

    if not is_solvable(grid, n, m):
        # Fallback: clear the door
        grid[door_r][door_c] = '.'
        grid[btn_r][btn_c]   = '.'

    return grid


if "fire_barrier" in FEATURES:
    output_grid(make_barrier_grid('F', N, M), N, M)
    sys.exit(0)

if "water_barrier" in FEATURES:
    output_grid(make_barrier_grid('A', N, M), N, M)
    sys.exit(0)

if "fire_barrier_door" in FEATURES:
    output_grid(make_barrier_door_grid('F', N, M), N, M)
    sys.exit(0)

if "water_barrier_door" in FEATURES:
    output_grid(make_barrier_door_grid('A', N, M), N, M)
    sys.exit(0)

# ---------------------------------------------------------------------------
# place starts and exits at random distinct cells
# ---------------------------------------------------------------------------

all_cells = [(r,c) for r in range(N) for c in range(M)]
rng.shuffle(all_cells)
b_start, g_start, ib_pos, ig_pos = all_cells[:4]

grid = [['.' for _ in range(M)] for _ in range(N)]
grid[b_start[0]][b_start[1]] = 'B'
grid[g_start[0]][g_start[1]] = 'G'
grid[ib_pos[0]][ib_pos[1]] = 'IB'
grid[ig_pos[0]][ig_pos[1]] = 'IG'

fixed = {b_start, g_start, ib_pos, ig_pos}

# ---------------------------------------------------------------------------
# build paths (randomised BFS)
# ---------------------------------------------------------------------------

b_path = bfs_path(b_start, ib_pos, N, M, set())
g_path = bfs_path(g_start, ig_pos, N, M, set())

if b_path is None or g_path is None:
    output_grid(grid, N, M)
    sys.exit(0)

path_cells = set(b_path) | set(g_path)

# ---------------------------------------------------------------------------
# optionally insert a door pair (cell on b_path -> button on g_path)
# ---------------------------------------------------------------------------

door_cell = button_cell = None
if "doors" in FEATURES and N >= 4 and M >= 4:
    b_mid = [c for c in b_path[1:-1] if c not in fixed and c not in set(g_path)]
    g_mid = [c for c in g_path[1:-1] if c not in fixed]
    rng.shuffle(b_mid)
    rng.shuffle(g_mid)

    for dc_ in b_mid:
        for bc_ in g_mid:
            if bc_ == dc_:
                continue
            grid[dc_[0]][dc_[1]] = 'U1'
            grid[bc_[0]][bc_[1]] = 'B1'
            if is_solvable(grid, N, M):
                door_cell = dc_
                button_cell = bc_
                fixed.add(door_cell)
                fixed.add(button_cell)
                break
            grid[dc_[0]][dc_[1]] = '.'
            grid[bc_[0]][bc_[1]] = '.'
        if door_cell:
            break

# ---------------------------------------------------------------------------
# optionally add fire/water hazards on non-path cells
# ---------------------------------------------------------------------------

non_path = [c for c in all_cells if c not in path_cells and c not in fixed and grid[c[0]][c[1]] == '.']
rng.shuffle(non_path)

def blocked_set(hazard):
    s = set()
    for i in range(N):
        for j in range(M):
            if grid[i][j] in ('#', hazard):
                s.add((i,j))
    return s

if "fire" in FEATURES:
    n_fire = max(2, len(non_path) // 5)
    placed = 0
    for cell in non_path:
        if placed >= n_fire:
            break
        if grid[cell[0]][cell[1]] != '.':
            continue
        grid[cell[0]][cell[1]] = 'F'
        if not reachable(g_start, ig_pos, N, M, blocked_set('F')):
            grid[cell[0]][cell[1]] = '.'
        else:
            placed += 1

if "water" in FEATURES:
    non_path2 = [c for c in all_cells if c not in path_cells and c not in fixed and grid[c[0]][c[1]] == '.']
    rng.shuffle(non_path2)
    n_water = max(2, len(non_path2) // 5)
    placed = 0
    for cell in non_path2:
        if placed >= n_water:
            break
        if grid[cell[0]][cell[1]] != '.':
            continue
        grid[cell[0]][cell[1]] = 'A'
        if not reachable(b_start, ib_pos, N, M, blocked_set('A')):
            grid[cell[0]][cell[1]] = '.'
        else:
            placed += 1

# ---------------------------------------------------------------------------
# fill non-path free cells randomly with walls, verify solvability
# ---------------------------------------------------------------------------

wall_candidates = [(r,c) for r in range(N) for c in range(M)
                   if (r,c) not in path_cells and (r,c) not in fixed
                   and grid[r][c] == '.']
rng.shuffle(wall_candidates)
n_wall_attempts = int(len(wall_candidates) * WALL_RATIO)

# Fast individual reachability checks (O(NM)) for wall-filling.
def b_reach(grid, n, m):
    bl = {(i,j) for i in range(n) for j in range(m) if grid[i][j] in ('#','A')}
    return reachable(b_start, ib_pos, n, m, bl)

def g_reach(grid, n, m):
    bl = {(i,j) for i in range(n) for j in range(m) if grid[i][j] in ('#','F')}
    return reachable(g_start, ig_pos, n, m, bl)

for r, c in wall_candidates[:n_wall_attempts]:
    grid[r][c] = '#'
    if not (b_reach(grid, N, M) and g_reach(grid, N, M)):
        grid[r][c] = '.'

# ---------------------------------------------------------------------------
# if a door was placed, enforce that it is required (no bypass path exists)
# ---------------------------------------------------------------------------

if door_cell and button_cell:
    def fireboy_bypass(door):
        """BFS path for Fireboy treating the door as a wall (O(NM))."""
        bl = {(i,j) for i in range(N) for j in range(M)
              if grid[i][j] in ('#','A') or (i,j) == door}
        return bfs_path(b_start, ib_pos, N, M, bl)

    for _ in range(N * M):
        bypass = fireboy_bypass(door_cell)
        if bypass is None:
            break  # door is required
        mid = len(bypass) // 2
        candidates = sorted(range(len(bypass)), key=lambda i: abs(i - mid))
        blocked_one = False
        for idx in candidates:
            cell = bypass[idx]
            if cell in fixed or grid[cell[0]][cell[1]] != '.':
                continue
            grid[cell[0]][cell[1]] = '#'
            if b_reach(grid, N, M) and g_reach(grid, N, M):
                blocked_one = True
                break
            grid[cell[0]][cell[1]] = '.'
        if not blocked_one:
            break

# ---------------------------------------------------------------------------
# single final joint-BFS sanity check
# ---------------------------------------------------------------------------

if not is_solvable(grid, N, M):
    # Something broke joint solvability; clear added walls and try once more.
    for r in range(N):
        for c in range(M):
            if grid[r][c] == '#' and (r, c) not in fixed:
                grid[r][c] = '.'

# ---------------------------------------------------------------------------
# output
# ---------------------------------------------------------------------------

output_grid(grid, N, M)
