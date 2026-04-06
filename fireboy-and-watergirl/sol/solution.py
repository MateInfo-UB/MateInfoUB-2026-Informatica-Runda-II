#! /bin/env python3

import sys
from typing import Tuple

sys.setrecursionlimit(10**7)

N, M = [int(i) for i in input().split()]
matrix = [input().split() for _ in range(N)]

# Sanity check.
assert len(matrix) == N and all([len(i) == M for i in matrix])


def button_for_door(door: str) -> str:
    assert door[0] == "U"
    return "B" + door[1:]


def check_doors_valid(b_x, b_y, g_x, g_y) -> bool:
    """
    Returns if the state is valid.
    """
    # Should hold from how we compute the state.
    assert matrix[b_x][b_y] != "A" and matrix[g_x][g_y] != "F"
    assert matrix[b_x][b_y] != "#" and matrix[g_x][g_y] != "#"

    if matrix[b_x][b_y][0] == "U" and matrix[g_x][g_y] != button_for_door(
        matrix[b_x][b_y]
    ):
        return False

    if matrix[g_x][g_y][0] == "U" and matrix[b_x][b_y] != button_for_door(
        matrix[g_x][g_y]
    ):
        return False

    return True


def check_state_win(b_x: int, b_y: int, g_x: int, g_y: int) -> bool:
    return matrix[g_x][g_y] == "IG" and matrix[b_x][b_y] == "IB"


delta_list = [(-1, 0, "U"), (1, 0, "D"), (0, 1, "R"), (0, -1, "L"), (0, 0, ".")]


def compute_cell_nei(x: int, y: int, avoid: str) -> list[Tuple[int, int, str]]:
    answer = []
    for dx, dy, dir in delta_list:
        if x + dx < 0 or x + dx >= N or y + dy < 0 or y + dy >= M:
            continue
        if matrix[x + dx][y + dy] == "#" or matrix[x + dx][y + dy] == avoid:
            continue
        answer.append((x + dx, y + dy, dir))
    return answer


g_x, g_y, b_x, b_y = -1, -1, -1, -1

for i in range(N):
    for j in range(M):
        if matrix[i][j] == "G":
            g_x, g_y = i, j
        elif matrix[i][j] == "B":
            b_x, b_y = i, j

# Initialize backpropagation dict.
visited = set()

# Answer
ans_g, ans_b = [], []


def dfs(b_x, b_y, g_x, g_y) -> bool:
    visited.add((b_x, b_y, g_x, g_y))
    if check_state_win(b_x, b_y, g_x, g_y):
        return True

    for new_b_x, new_b_y, b_move in compute_cell_nei(b_x, b_y, "A"):
        for new_g_x, new_g_y, g_move in compute_cell_nei(g_x, g_y, "F"):
            if not check_doors_valid(new_b_x, new_b_y, new_g_x, new_g_y):
                continue
            if (new_b_x, new_b_y, new_g_x, new_g_y) in visited:
                continue
            if dfs(new_b_x, new_b_y, new_g_x, new_g_y):
                ans_b.append(b_move)
                ans_g.append(g_move)
                return True

    return False


if not dfs(b_x, b_y, g_x, g_y):
    print("Not great!")
    print(visited)

ans_b_str = "".join(ans_b[::-1])
ans_g_str = "".join(ans_g[::-1])

print(len(ans_b_str))
print(ans_b_str)
print(ans_g_str)
