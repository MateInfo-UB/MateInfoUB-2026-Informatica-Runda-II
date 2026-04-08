#!/usr/bin/env python3

from collections import deque

N, M = [int(i) for i in input().split()]
matrix = [input().split() for _ in range(N)]

assert len(matrix) == N and all(len(row) == M for row in matrix)


def button_for_door(door: str) -> str:
    assert door[0] == "U"
    return "B" + door[1:]


def check_doors_valid(b_x, b_y, g_x, g_y) -> bool:
    bc = matrix[b_x][b_y]
    gc = matrix[g_x][g_y]
    if bc[0] == "U" and gc != button_for_door(bc):
        return False
    if gc[0] == "U" and bc != button_for_door(gc):
        return False
    return True


delta_list = [(-1, 0, "U"), (1, 0, "D"), (0, 1, "R"), (0, -1, "L"), (0, 0, ".")]


def compute_cell_nei(x, y, avoid):
    result = []
    for dx, dy, d in delta_list:
        nx, ny = x + dx, y + dy
        if 0 <= nx < N and 0 <= ny < M:
            cell = matrix[nx][ny]
            if cell != "#" and cell != avoid:
                result.append((nx, ny, d))
    return result


b_x = g_x = b_y = g_y = -1
for i in range(N):
    for j in range(M):
        if matrix[i][j] == "B":
            b_x, b_y = i, j
        elif matrix[i][j] == "G":
            g_x, g_y = i, j

# BFS over (b_x, b_y, g_x, g_y); store parent to reconstruct path.
start = (b_x, b_y, g_x, g_y)
parent = {start: None}          # state -> (prev_state, b_move, g_move)
queue = deque([start])

found = None
while queue:
    bx, by, gx, gy = queue.popleft()
    if matrix[bx][by] == "IB" and matrix[gx][gy] == "IG":
        found = (bx, by, gx, gy)
        break
    for nbx, nby, bm in compute_cell_nei(bx, by, "A"):
        for ngx, ngy, gm in compute_cell_nei(gx, gy, "F"):
            if not check_doors_valid(nbx, nby, ngx, ngy):
                continue
            ns = (nbx, nby, ngx, ngy)
            if ns not in parent:
                parent[ns] = ((bx, by, gx, gy), bm, gm)
                queue.append(ns)

if found is None:
    print("Not great!")
else:
    # Reconstruct path.
    b_moves = []
    g_moves = []
    state = found
    while parent[state] is not None:
        prev, bm, gm = parent[state]
        b_moves.append(bm)
        g_moves.append(gm)
        state = prev
    b_moves.reverse()
    g_moves.reverse()
    print(len(b_moves))
    print("".join(b_moves))
    print("".join(g_moves))
