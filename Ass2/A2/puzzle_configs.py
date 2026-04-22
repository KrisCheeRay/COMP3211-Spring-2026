"""
Puzzle configurations for Rush Hour
Each puzzle is a dictionary where:
- Key: Vehicle ID (string) or 'blocks' for obstacles
- Value: Dictionary with 'pos' (row, col), 'length', and 'orientation' ('H' or 'V')
        OR list of (row, col) tuples for blocks

To add blocks to a puzzle, simply add: 'blocks': [(row1, col1), (row2, col2), ...]

PUBLIC TEST MAPS:
- easy_1: 1 easy puzzle
- medium_1, medium_2: 2 medium puzzles
- hard_1, hard_2: 2 hard puzzles
"""

PUZZLES = {
    # ========== PUBLIC TEST MAPS ==========
    
    # EASY - 6 moves (optimal)
    'easy_1': {
        'R': {'pos': (2, 0), 'length': 2, 'orientation': 'H'},  # Red car
        
        'A': {'pos': (0, 0), 'length': 3, 'orientation': 'H'},  # Horizontal truck
        'B': {'pos': (0, 3), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'C': {'pos': (1, 3), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'D': {'pos': (3, 0), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'E': {'pos': (3, 2), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'F': {'pos': (4, 1), 'length': 2, 'orientation': 'H'},  # Horizontal car

        'G': {'pos': (1, 2), 'length': 2, 'orientation': 'V'},  # Vertical car
        'H': {'pos': (4, 3), 'length': 2, 'orientation': 'V'},  # Vertical car
        'I': {'pos': (2, 4), 'length': 2, 'orientation': 'V'},  # Vertical car
        'J': {'pos': (0, 5), 'length': 2, 'orientation': 'V'},  # Vertical car
        'K': {'pos': (2, 5), 'length': 2, 'orientation': 'V'},  # Vertical car
    },
    
    # MEDIUM 1 - 17 moves (optimal)
    'medium_1': {
        'R': {'pos': (2, 1), 'length': 2, 'orientation': 'H'},  # Red car

        'A': {'pos': (0, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'B': {'pos': (3, 2), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'C': {'pos': (4, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'D': {'pos': (5, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car

        'E': {'pos': (0, 2), 'length': 2, 'orientation': 'V'},  # Vertical car
        'F': {'pos': (4, 2), 'length': 2, 'orientation': 'V'},  # Vertical car
        'G': {'pos': (0, 3), 'length': 2, 'orientation': 'V'},  # Vertical car
        'H': {'pos': (4, 3), 'length': 2, 'orientation': 'V'},  # Vertical car
        'I': {'pos': (1, 4), 'length': 3, 'orientation': 'V'},  # Vertical truck

        'blocks': [(3 ,1)],
    },
    
    # MEDIUM 2 - 19 moves (optimal)
    'medium_2': {
        'R': {'pos': (2, 0), 'length': 2, 'orientation': 'H'},  # Red car
        
        'A': {'pos': (0, 2), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'B': {'pos': (0, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'C': {'pos': (3, 0), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'D': {'pos': (3, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'E': {'pos': (4, 2), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'F': {'pos': (5, 1), 'length': 3, 'orientation': 'H'},  # Horizontal truck

        'G': {'pos': (0, 1), 'length': 2, 'orientation': 'V'},  # Vertical car
        'H': {'pos': (2, 2), 'length': 2, 'orientation': 'V'},  # Vertical car
        'I': {'pos': (2, 3), 'length': 2, 'orientation': 'V'},  # Vertical car
        'J': {'pos': (4, 4), 'length': 2, 'orientation': 'V'},  # Vertical car
        'K': {'pos': (4, 5), 'length': 2, 'orientation': 'V'},  # Vertical car

        'blocks': [(4, 0), (1, 3)],
    },
    
    # HARD 1 - 30 moves (optimal)
    'hard_1': {
        'R': {'pos': (2, 2), 'length': 2, 'orientation': 'H'},  # Red car
        
        'A': {'pos': (0, 0), 'length': 3, 'orientation': 'H'},  # Horizontal truck
        'B': {'pos': (0, 3), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'C': {'pos': (1, 2), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'D': {'pos': (3, 1), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'E': {'pos': (4, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'F': {'pos': (5, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car

        'G': {'pos': (1, 0), 'length': 2, 'orientation': 'V'},  # Vertical car
        'H': {'pos': (4, 2), 'length': 2, 'orientation': 'V'},  # Vertical car
        'I': {'pos': (3, 3), 'length': 3, 'orientation': 'V'},  # Vertical truck
        'J': {'pos': (2, 4), 'length': 2, 'orientation': 'V'},  # Vertical car
        'K': {'pos': (0, 5), 'length': 2, 'orientation': 'V'},  # Vertical car
        'L': {'pos': (2, 5), 'length': 2, 'orientation': 'V'},  # Vertical car

        'blocks': [(3, 0), (5, 1)],
    },
    
    # HARD 2 - 44 moves (optimal)
    'hard_2': {
        'R': {'pos': (2, 1), 'length': 2, 'orientation': 'H'},  # Red car
        
        'A': {'pos': (1, 2), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'B': {'pos': (3, 4), 'length': 2, 'orientation': 'H'},  # Horizontal car
        'C': {'pos': (4, 3), 'length': 2, 'orientation': 'H'},  # Horizontal car
        
        'D': {'pos': (0, 0), 'length': 3, 'orientation': 'V'},  # Vertical Truck
        'E': {'pos': (0, 1), 'length': 2, 'orientation': 'V'},  # Vertical car
        'F': {'pos': (3, 2), 'length': 2, 'orientation': 'V'},  # Vertical car
        'G': {'pos': (2, 3), 'length': 2, 'orientation': 'V'},  # Vertical car
        'H': {'pos': (1, 4), 'length': 2, 'orientation': 'V'},  # Vertical car
        'I': {'pos': (4, 5), 'length': 2, 'orientation': 'V'},  # Vertical car

        'blocks': [(0, 3), (0, 4)],
    },
}


def print_puzzle_info():
    """Print information about all available puzzles"""
    print("\n" + "=" * 60)
    print("AVAILABLE RUSH HOUR PUZZLES")
    print("=" * 60)
    
    for name, config in PUZZLES.items():
        vehicles = {k: v for k, v in config.items() if k != 'blocks'}
        blocks = config.get('blocks', [])
        print(f"\n{name}:")
        print(f"  Vehicles: {len(vehicles)}")
        print(f"  IDs: {', '.join(vehicles.keys())}")
        if blocks:
            print(f"  Blocks: {len(blocks)} obstacles at {blocks}")


if __name__ == "__main__":
    print_puzzle_info()
