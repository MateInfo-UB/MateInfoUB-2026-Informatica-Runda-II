#!/usr/bin/env python3
import random


def read_matrix():
    print("SHOW", flush=True)
    matrix = []
    for _ in range(4):
        row = list(map(int, input().strip().split()))
        matrix.append(row)
    return matrix


while True:
    if random.random() < 0.2:
        print("DOWN", flush=True)
    if random.random() < 0.2:
        print("RIGHT", flush=True)

    if random.random() < 0.5:
        print("UP\nLEFT", flush=True)
    else:
        print("LEFT\nUP", flush=True)

    board = read_matrix()

    if board[3][3] != 0:
        print("STOP", flush=True)
        break

    print("DROP", flush=True)
