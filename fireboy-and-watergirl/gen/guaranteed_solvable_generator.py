#!/usr/bin/env python3

import sys
import random
from typing import List, Tuple, Dict, Set

def create_solvable_test(test_nr: int) -> str:
    """Create a test case that is guaranteed to have a solution"""
    random.seed(test_nr)
    
    # Base parameters - keep maps small to medium size for solvability
    n, m = 8 + (test_nr % 5), 8 + (test_nr % 5)  # 8-12 size
    
    # Initialize empty grid
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Define start and end positions
    g_start = (1, 1)
    b_start = (n-2, m-2)
    g_end = (n-2, 1)
    b_end = (1, m-2)
    
    grid[g_start[0]][g_start[1]] = 'G'
    grid[b_start[0]][b_start[1]] = 'B'
    grid[g_end[0]][g_end[1]] = 'IG'
    grid[b_end[0]][b_end[1]] = 'IB'
    
    # Create main paths that are guaranteed to work
    # Watergirl path: top row
    for j in range(1, m-1):
        grid[1][j] = '.'
    
    # Fireboy path: bottom row  
    for j in range(1, m-1):
        grid[n-2][j] = '.'
    
    # Add some cooperation elements
    if test_nr % 2 == 0:
        # Add a door that watergirl needs fireboy to open
        door_pos = (1, m//2)
        button_pos = (n-2, m//2 + 1)
        grid[door_pos[0]][door_pos[1]] = 'U1'
        grid[button_pos[0]][button_pos[1]] = 'B1'
    
    if test_nr % 3 == 0:
        # Add a door that fireboy needs watergirl to open
        door_pos = (n-2, m//3)
        button_pos = (1, m//3 + 1)
        grid[door_pos[0]][door_pos[1]] = 'U2'
        grid[button_pos[0]][button_pos[1]] = 'B2'
    
    # Add some obstacles but ensure paths remain open
    for i in range(2, n-2):
        for j in range(2, m-2):
            if random.random() < 0.2 and grid[i][j] == '.':
                grid[i][j] = '#'
    
    # Add some water and fire areas in safe locations
    if m > 8:
        # Water area (only fireboy can pass)
        for j in range(3, 5):
            if grid[n-3][j] == '.':
                grid[n-3][j] = 'F'
        
        # Fire area (only watergirl can pass)
        for j in range(m-5, m-3):
            if grid[2][j] == '.':
                grid[2][j] = 'A'
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def create_simple_cooperation_test(test_nr: int) -> str:
    """Create a simple test requiring basic cooperation"""
    random.seed(test_nr + 100)
    
    n, m = 6, 6
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Start positions
    grid[1][1] = 'G'
    grid[4][4] = 'B'
    
    # End positions
    grid[4][1] = 'IG'
    grid[1][4] = 'IB'
    
    # Add one door and button requiring cooperation
    grid[2][2] = 'U1'  # Door blocking watergirl
    grid[3][3] = 'B1'  # Button fireboy can press
    
    # Add some walls for structure
    grid[2][3] = '#'
    grid[3][2] = '#'
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def create_medium_complexity_test(test_nr: int) -> str:
    """Create a medium complexity test with multiple cooperation points"""
    random.seed(test_nr + 200)
    
    n, m = 10, 10
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Start and end positions
    grid[1][1] = 'G'
    grid[8][8] = 'B'
    grid[8][1] = 'IG'
    grid[1][8] = 'IB'
    
    # Create main paths
    for i in range(1, 8):
        grid[i][1] = '.'  # Left column for watergirl
        grid[i][8] = '.'  # Right column for fireboy
    
    for j in range(1, 8):
        grid[1][j] = '.'  # Top row
        grid[8][j] = '.'  # Bottom row
    
    # Add cooperation elements
    grid[2][3] = 'U1'  # Door 1
    grid[7][6] = 'B1'  # Button 1
    
    grid[6][3] = 'U2'  # Door 2
    grid[2][6] = 'B2'  # Button 2
    
    # Add some obstacles
    obstacles = [(3, 3), (4, 4), (5, 5), (3, 6), (4, 5), (5, 4)]
    for i, j in obstacles:
        if grid[i][j] == '.':
            grid[i][j] = '#'
    
    # Add water and fire areas
    grid[3][2] = 'F'  # Water
    grid[6][7] = 'A'  # Fire
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def create_challenge_test(test_nr: int) -> str:
    """Create a more challenging but still solvable test"""
    random.seed(test_nr + 300)
    
    n, m = 12, 12
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Start and end positions
    grid[1][1] = 'G'
    grid[10][10] = 'B'
    grid[10][1] = 'IG'
    grid[1][10] = 'IB'
    
    # Create a central corridor
    for i in range(1, 11):
        grid[i][6] = '.'
    for j in range(1, 11):
        grid[6][j] = '.'
    
    # Add multiple doors and buttons
    doors_buttons = [
        ((2, 6), (9, 5), 'U1', 'B1'),
        ((9, 6), (2, 7), 'U2', 'B2'),
        ((6, 3), (6, 9), 'U3', 'B3')
    ]
    
    for (dx, dy), (bx, by), door, button in doors_buttons:
        grid[dx][dy] = door
        grid[bx][by] = button
    
    # Add some obstacles but keep paths open
    for i in range(2, 10):
        for j in range(2, 10):
            if (i, j) not in [(dx, dy) for (dx, dy), _, _, _ in doors_buttons] and \
               (i, j) not in [(bx, by) for _, (bx, by), _, _ in doors_buttons]:
                if random.random() < 0.15 and grid[i][j] == '.':
                    grid[i][j] = '#'
    
    # Add water and fire challenges
    for i in range(3, 5):
        for j in range(8, 10):
            if grid[i][j] == '.':
                grid[i][j] = 'F'
    
    for i in range(8, 10):
        for j in range(3, 5):
            if grid[i][j] == '.':
                grid[i][j] = 'A'
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def main():
    if len(sys.argv) != 2:
        print("Usage: python guaranteed_solvable_generator.py <test_number>")
        sys.exit(1)
    
    test_nr = int(sys.argv[1])
    
    # Create different types of solvable tests
    generators = [
        create_solvable_test,
        create_simple_cooperation_test,
        create_medium_complexity_test,
        create_challenge_test,
    ]
    
    # Cycle through different generator types
    generator = generators[test_nr % 4]
    test_content = generator(test_nr)
    
    print(test_content, end='')

if __name__ == "__main__":
    main()