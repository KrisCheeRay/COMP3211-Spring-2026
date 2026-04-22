"""
Manual control script for testing the Rush Hour environment with keyboard input
"""

import pygame
import sys
import argparse
from rush_hour_env import RushHourEnv
from puzzle_configs import PUZZLES


def parse_move_command(command: str):
    """
    Parse a move command in format: <vehicle_id><direction><distance>
    Examples: 'AU1' = Car A, Up, 1 cell
              'RL2' = Red car, Left, 2 cells
              'BD3' = Car B, Down, 3 cells
              'DR1' = Car D, Right, 1 cell
              'DL2' = Car D, Left, 2 cells
    
    Returns:
        Tuple of (vehicle_id, direction, distance) or None if invalid
    """
    if len(command) < 3:
        return None
    
    # Direction mapping
    direction_map = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
    
    # Strategy: Find the last direction character followed by digits
    # This handles cases where vehicle ID might be 'D', 'L', 'R', or 'U'
    
    # Search from the end to find digits
    distance_start = -1
    for i in range(len(command) - 1, -1, -1):
        if not command[i].isdigit():
            distance_start = i + 1
            break
    
    if distance_start == -1 or distance_start >= len(command):
        return None
    
    # The character before digits should be the direction
    if distance_start < 2:  # Need at least 1 char for vehicle ID + 1 for direction
        return None
    
    direction_idx = distance_start - 1
    direction_char = command[direction_idx].upper()
    
    if direction_char not in direction_map:
        return None
    
    # Vehicle ID is everything before direction
    vehicle_id = command[:direction_idx].upper()
    
    if not vehicle_id:  # Vehicle ID cannot be empty
        return None
    
    # Distance is from distance_start to end
    distance_str = command[distance_start:]
    
    try:
        distance = int(distance_str)
        if distance <= 0:
            return None
    except ValueError:
        return None
    
    direction = direction_map[direction_char]
    
    return (vehicle_id, direction, distance)


def process_pygame_events():
    """Process pygame events and return False if window was closed"""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
    return True


def get_user_input():
    """Get input from user with proper pygame event handling"""
    command = ""
    print("> ", end="", flush=True)
    
    while True:
        # Process pygame events to keep window responsive
        if not process_pygame_events():
            return None
        
        # Check if there's input available (non-blocking)
        import sys
        import select
        
        # For Windows, we need a different approach
        if sys.platform == 'win32':
            import msvcrt
            if msvcrt.kbhit():
                char = msvcrt.getch().decode('utf-8', errors='ignore')
                if char == '\r':  # Enter key
                    print()
                    return command.strip()
                elif char == '\x08':  # Backspace
                    if command:
                        command = command[:-1]
                        print('\b \b', end="", flush=True)
                elif char.isprintable():
                    command += char
                    print(char, end="", flush=True)
        else:
            # For Unix-like systems
            if select.select([sys.stdin], [], [], 0.01)[0]:
                char = sys.stdin.read(1)
                if char == '\n':
                    print()
                    return command.strip()
                elif char == '\x7f':  # Backspace
                    if command:
                        command = command[:-1]
                        print('\b \b', end="", flush=True)
                elif char.isprintable():
                    command += char
                    print(char, end="", flush=True)
        
        pygame.time.wait(10)  # Small delay to prevent busy-waiting


def main():
    """Run manual control for Rush Hour"""
    
    parser = argparse.ArgumentParser(description='Manual control for Rush Hour puzzle')
    parser.add_argument(
        '--puzzle',
        type=str,
        default='easy_1',
        choices=list(PUZZLES.keys()),
        help='Puzzle to load (default: easy_1)'
    )
    parser.add_argument(
        '--tile-size',
        type=int,
        default=80,
        help='Size of tiles in pixels (default: 80)'
    )
    
    args = parser.parse_args()
    puzzle_name = args.puzzle
    
    if puzzle_name not in PUZZLES:
        print(f"Puzzle '{puzzle_name}' not found!")
        print(f"Available puzzles: {list(PUZZLES.keys())}")
        return
    
    print("\n" + "=" * 60)
    print("RUSH HOUR - Manual Control")
    print("=" * 60)
    print(f"Puzzle: {puzzle_name}")
    vehicles = {k: v for k, v in PUZZLES[puzzle_name].items() if k != 'blocks'}
    blocks = PUZZLES[puzzle_name].get('blocks', [])
    print(f"Vehicles: {len(vehicles)}")
    if blocks:
        print(f"Blocks: {len(blocks)} obstacles")
    print("\nControls:")
    print("  - Type commands in terminal in format: <VehicleID><Direction><Distance>")
    print("    Examples:")
    print("      'AU1' - Move car A Up by 1 cell")
    print("      'RR2' - Move Red car Right by 2 cells")
    print("      'BD3' - Move car B Down by 3 cells")
    print("  - 'reset' or 'r' - Reset puzzle")
    print("  - 'quit' or 'q' - Quit")
    print("  - 'help' or 'h' - Show this help")
    print("  - Close the pygame window to quit")
    print("=" * 60)
    
    # Create environment
    env = RushHourEnv(PUZZLES[puzzle_name], render_mode='human', tile_size=args.tile_size)
    env.reset()
    env.render()
    env.print_state()
    
    move_count = 0
    running = True
    
    print("\nEnter your move (e.g., 'AU1', 'RR2'):")
    
    try:
        while running:
            # Get user input while keeping pygame window responsive
            command = get_user_input()
            
            if command is None:  # Window was closed
                running = False
                break
            
            if not command:
                continue
            
            command = command.upper()
            
            if command in ['QUIT', 'Q', 'EXIT']:
                running = False
                break
            
            elif command in ['RESET', 'R']:
                env.reset()
                env.render()
                move_count = 0
                print("\n🔄 Puzzle reset!")
                env.print_state()
                print("\nEnter your move (e.g., 'AU1', 'RR2'):")
            
            elif command in ['HELP', 'H', '?']:
                print("\nCommand format: <VehicleID><Direction><Distance>")
                print("  Directions: U (up), D (down), L (left), R (right)")
                print("  Examples: AU1, RR2, BD3")
                print("  Other commands: reset, quit, help")
                print(f"  Available vehicles: {', '.join(sorted(env.vehicles.keys()))}")
            
            else:
                # Parse and execute move
                parsed = parse_move_command(command)
                if parsed:
                    vehicle_id, direction, distance = parsed
                    
                    if vehicle_id not in env.vehicles:
                        print(f"❌ Invalid vehicle ID: {vehicle_id}")
                        print(f"   Available vehicles: {', '.join(sorted(env.vehicles.keys()))}")
                    else:
                        cells_moved, error_type = env.move_vehicle(vehicle_id, direction, distance)
                        
                        # Update the display after move
                        env.render()
                        
                        if error_type == 'orientation':
                            # Wrong direction for vehicle orientation
                            vehicle = env.vehicles[vehicle_id]
                            orientation = "Horizontal" if vehicle['orientation'] == 'H' else "Vertical"
                            allowed_dirs = "left/right" if vehicle['orientation'] == 'H' else "up/down"
                            print(f"❌ Invalid direction: {vehicle_id} is {orientation}, can only move {allowed_dirs}")
                        elif cells_moved == distance:
                            move_count += 1
                            print(f"✓ Move {move_count}: {vehicle_id} → {direction} by {distance} cell{'s' if distance > 1 else ''}")
                            
                            if env.is_goal():
                                print("\n" + "🎉" * 20)
                                print(f"CONGRATULATIONS! Puzzle solved in {move_count} moves!")
                                print("🎉" * 20)
                                env.print_state()
                        elif cells_moved == 0:
                            print(f"❌ Blocked: {vehicle_id} cannot move {direction} by {distance} cell(s)")
                            print(f"   (Path is blocked by another vehicle or board edge)")
                        else:
                            print(f"❌ Blocked: {vehicle_id} can only move {cells_moved} cell(s) {direction}, not {distance}")
                            print(f"   (Path is blocked after {cells_moved} cell(s))")
                else:
                    print(f"❌ Invalid command format: '{command}'")
                    print("   Use format: <VehicleID><Direction><Distance>")
                    print("   Example: AU1, RR2, BD3")
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    
    finally:
        running = False
        env.close()
        print("\nThanks for playing!")


if __name__ == "__main__":
    main()
