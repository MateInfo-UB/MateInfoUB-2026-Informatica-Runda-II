#!/usr/bin/env python3

import sys
import random
from typing import List, Tuple, Set

def generate_isolated_paths_test() -> str:
    """Generate a test where fireboy and watergirl are completely isolated but need to help each other with doors"""
    # Create a map where they start in separate areas
    # Fireboy needs to press buttons for watergirl and vice versa
    n, m = 10, 10
    
    # Initialize empty grid
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Add walls to create separation
    for i in range(n):
        grid[i][5] = '#'  # Vertical wall
    for j in range(m):
        grid[5][j] = '#'  # Horizontal wall
    
    # Place start positions
    grid[1][1] = 'G'  # Watergirl start
    grid[8][8] = 'B'  # Fireboy start
    
    # Place exits
    grid[1][8] = 'IG'  # Watergirl exit
    grid[8][1] = 'IB'  # Fireboy exit
    
    # Add doors and buttons that require cooperation
    # Watergirl needs fireboy to open door for her
    grid[1][3] = 'U1'  # Door for watergirl
    grid[8][6] = 'B1'  # Button for fireboy to press
    
    # Fireboy needs watergirl to open door for him  
    grid[8][3] = 'U2'  # Door for fireboy
    grid[1][6] = 'B2'  # Button for watergirl to press
    
    # Add some obstacles
    grid[3][3] = '#'
    grid[7][7] = '#'
    grid[2][2] = '#'
    grid[6][6] = '#'
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def generate_islands_test() -> str:
    """Generate a test with islands that only one character can access"""
    n, m = 12, 12
    
    # Initialize empty grid
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Create main path
    for i in range(1, n-1):
        grid[i][6] = '.'
    for j in range(1, m-1):
        grid[6][j] = '.'
    
    # Place start positions
    grid[1][1] = 'G'  # Watergirl start
    grid[n-2][m-2] = 'B'  # Fireboy start
    
    # Place exits
    grid[n-2][1] = 'IG'  # Watergirl exit
    grid[1][m-2] = 'IB'  # Fireboy exit
    
    # Create water island (only fireboy can go)
    for i in range(2, 5):
        for j in range(8, 11):
            grid[i][j] = 'F'  # Water - only fireboy can pass
    grid[3][9] = 'B1'  # Button only fireboy can reach
    
    # Create fire island (only watergirl can go)
    for i in range(8, 11):
        for j in range(2, 5):
            grid[i][j] = 'A'  # Fire - only watergirl can pass
    grid[9][3] = 'B2'  # Button only watergirl can reach
    
    # Add doors that require the buttons
    grid[6][3] = 'U1'  # Door requiring button B1
    grid[3][6] = 'U2'  # Door requiring button B2
    
    # Add some regular obstacles
    grid[4][4] = '#'
    grid[8][8] = '#'
    grid[2][7] = '#'
    grid[9][9] = '#'
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def generate_path_based_test() -> str:
    """Generate a test by first defining the path, then adding obstacles"""
    n, m = 15, 15
    
    # Initialize empty grid with some random obstacles
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Add some random walls (but leave space for paths)
    for i in range(n):
        for j in range(m):
            if random.random() < 0.1 and (i < 2 or i > n-3 or j < 2 or j > m-3):
                grid[i][j] = '#'
    
    # Define paths for both characters
    # Watergirl path: (1,1) -> (1,5) -> (5,5) -> (5,10) -> (10,10)
    # Fireboy path: (13,13) -> (13,8) -> (8,8) -> (8,3) -> (3,3)
    
    # Place start and end positions
    grid[1][1] = 'G'
    grid[10][10] = 'IG'
    grid[13][13] = 'B'
    grid[3][3] = 'IB'
    
    # Add some doors and buttons along the paths
    grid[1][7] = 'U1'  # Door on watergirl path
    grid[13][10] = 'B1'  # Button fireboy can press
    
    grid[8][13] = 'U2'  # Door on fireboy path
    grid[5][1] = 'B2'  # Button watergirl can press
    
    # Add some water and fire areas
    for i in range(3, 6):
        for j in range(8, 11):
            if grid[i][j] == '.':
                grid[i][j] = 'F'  # Water area
    
    for i in range(8, 11):
        for j in range(3, 6):
            if grid[i][j] == '.':
                grid[i][j] = 'A'  # Fire area
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def generate_large_maze_test() -> str:
    """Generate a larger maze-like test"""
    n, m = 20, 20
    
    # Initialize empty grid
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Create maze pattern
    for i in range(1, n-1, 2):
        for j in range(1, m-1, 2):
            if random.random() < 0.7:
                grid[i][j] = '#'
    
    # Place start and end positions
    grid[1][1] = 'G'
    grid[n-2][m-2] = 'IG'
    grid[n-2][1] = 'B'
    grid[1][m-2] = 'IB'
    
    # Add multiple doors and buttons
    doors_buttons = [('U1', 'B1'), ('U2', 'B2'), ('U3', 'B3')]
    
    for i, (door, button) in enumerate(doors_buttons):
        # Place door somewhere in the maze
        while True:
            dx, dy = random.randint(2, n-3), random.randint(2, m-3)
            if grid[dx][dy] == '.':
                grid[dx][dy] = door
                break
        
        # Place corresponding button
        while True:
            bx, by = random.randint(2, n-3), random.randint(2, m-3)
            if grid[bx][by] == '.' and abs(bx - dx) + abs(by - dy) > 5:  # Not too close
                grid[bx][by] = button
                break
    
    # Add some water and fire areas
    for _ in range(3):
        wx, wy = random.randint(2, n-3), random.randint(2, m-3)
        for i in range(max(1, wx-1), min(n-2, wx+2)):
            for j in range(max(1, wy-1), min(m-2, wy+2)):
                if grid[i][j] == '.':
                    grid[i][j] = 'F'
    
    for _ in range(3):
        ax, ay = random.randint(2, n-3), random.randint(2, m-3)
        for i in range(max(1, ax-1), min(n-2, ax+2)):
            for j in range(max(1, ay-1), min(m-2, ay+2)):
                if grid[i][j] == '.':
                    grid[i][j] = 'A'
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def generate_complex_cooperation_test() -> str:
    """Generate a test requiring complex cooperation between characters"""
    n, m = 14, 14
    
    # Initialize grid
    grid = [['.' for _ in range(m)] for _ in range(n)]
    
    # Create separate zones
    # Zone 1: Watergirl start area
    for i in range(1, 5):
        for j in range(1, 5):
            grid[i][j] = '.'
    
    # Zone 2: Fireboy start area
    for i in range(10, 14):
        for j in range(10, 14):
            grid[i][j] = '.'
    
    # Zone 3: Middle area with challenges
    for i in range(6, 9):
        for j in range(6, 9):
            grid[i][j] = '.'
    
    # Add walls between zones
    for i in range(5, 7):
        for j in range(1, 14):
            grid[i][j] = '#'
    
    for i in range(9, 11):
        for j in range(1, 14):
            grid[i][j] = '#'
    
    for j in range(5, 7):
        for i in range(1, 14):
            grid[i][j] = '#'
    
    for j in range(9, 11):
        for i in range(1, 14):
            grid[i][j] = '#'
    
    # Place start positions
    grid[2][2] = 'G'
    grid[11][11] = 'B'
    
    # Place exits in opposite zones
    grid[11][2] = 'IG'  # Watergirl exit in fireboy's zone
    grid[2][11] = 'IB'  # Fireboy exit in watergirl's zone
    
    # Add doors and buttons requiring cooperation
    # Door 1: Watergirl needs fireboy to open
    grid[2][7] = 'U1'  # In watergirl's path
    grid[11][8] = 'B1'  # Only fireboy can reach
    
    # Door 2: Fireboy needs watergirl to open
    grid[11][7] = 'U2'  # In fireboy's path
    grid[2][8] = 'B2'  # Only watergirl can reach
    
    # Door 3: Both need to coordinate
    grid[7][2] = 'U3'
    grid[7][11] = 'B3'
    
    # Add some water and fire challenges in middle
    grid[7][7] = 'F'  # Water challenge
    grid[7][8] = 'A'  # Fire challenge
    
    return f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"

def main():
    if len(sys.argv) != 2:
        print("Usage: python strong_generator.py <test_number>")
        sys.exit(1)
    
    test_nr = int(sys.argv[1])
    
    # Set random seed for reproducibility
    random.seed(test_nr)
    
    # Generate different types of tests based on test number
    generators = [
        generate_isolated_paths_test,
        generate_islands_test,
        generate_path_based_test,
        generate_large_maze_test,
        generate_complex_cooperation_test,
    ]
    
    # For tests 0-4, use our specific generators
    if test_nr < 5:
        test_content = generators[test_nr]()
    # For tests 5-19, create variations
    else:
        generator = generators[test_nr % 5]
        # Modify the generated test to create variation
        base_content = generator()
        lines = base_content.strip().split('\n')
        
        # Parse grid size
        n, m = map(int, lines[0].split())
        grid_lines = lines[1:1+n]
        grid = [line.split() for line in grid_lines]
        
        # Add some random modifications
        for _ in range(5):  # Add 5 random obstacles
            i, j = random.randint(1, n-2), random.randint(1, m-2)
            if grid[i][j] == '.':
                grid[i][j] = '#'
        
        # Add some random water/fire areas
        for _ in range(2):
            i, j = random.randint(1, n-2), random.randint(1, m-2)
            if grid[i][j] == '.':
                grid[i][j] = random.choice(['A', 'F'])
        
        # Reconstruct the test
        test_content = f"{n} {m}\n" + "\n".join(" ".join(row) for row in grid) + "\n"
    
    print(test_content, end='')

if __name__ == "__main__":
    main()