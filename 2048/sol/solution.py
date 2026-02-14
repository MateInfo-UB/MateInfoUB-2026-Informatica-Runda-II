#!/usr/bin/env python3


def read_matrix():
    matrix = []
    for _ in range(4):
        row = list(map(int, input().strip().split()))
        matrix.append(row)
    return matrix


def can_push_up(matrix):
    for col in range(4):
        for row in range(1, 4):
            if matrix[row][col] != 0:
                if (
                    matrix[row - 1][col] == 0
                    or matrix[row - 1][col] == matrix[row][col]
                ):
                    return True
    return False


def can_push_left(matrix):
    for row in range(4):
        for col in range(1, 4):
            if matrix[row][col] != 0:
                if (
                    matrix[row][col - 1] == 0
                    or matrix[row][col - 1] == matrix[row][col]
                ):
                    return True
    return False


matrix = [[0] * 4 for _ in range(4)]

while matrix[0][0] != 8192:
    # Check if we can merge lines.
    for i in range(3, 0, -1):
        if matrix[i][0] != 0 and matrix[i][0] == matrix[i - 1][3]:
            print("RIGHT", flush=True)
            print("UP", flush=True)
            matrix[i][0] = 0
            matrix[i - 1][3] *= 2
            for j in range(3, 0, -1):
                if matrix[i - 1][j] == matrix[i - 1][j - 1]:
                    print("LEFT", flush=True)
                    matrix[i - 1][j - 1] *= 2
                    matrix[i - 1][j] = 0

            print("SHOW", flush=True)
            matrix2 = read_matrix()
            assert matrix2 == matrix

    # Request a new piece.
    print("DROP", flush=True)
    print("UP", flush=True)

    row, col = 3, 3
    while row > 0 and matrix[row - 1][col] <= 1:
        row -= 1

    if matrix[row][col] == 1:
        matrix[row][col] = 2
    else:
        matrix[row][col] = 1

    while col > 0 and matrix[row][col - 1] <= matrix[row][col]:
        print("LEFT", flush=True)
        a = matrix[row][col]
        matrix[row][col] = 0
        while col > 0 and matrix[row][col - 1] == 0:
            col -= 1
        if col > 0 and matrix[row][col - 1] == a:
            matrix[row][col - 1] *= 2
            col -= 1
        else:
            matrix[row][col] = a

    print("SHOW", flush=True)
    m2 = read_matrix()
    assert m2 == matrix, f"{m2} != {matrix}"

print("STOP", flush=True)
