"""
Visualize the solution to a Rush Hour puzzle
"""

import pygame
import argparse
import time
from rush_hour_env import RushHourEnv
from puzzle_configs import PUZZLES
from search.bfs import breadth_first_search
from search.astar import a_star_search
from search.heuristics import null_heuristic, blocking_vehicles_heuristic, recursive_blocking_heuristic


def visualize_solution(env, solution, initial_state, delay: float = 1.0):
    """
    Visualize the solution step by step with interactive controls
    
    Args:
        env: RushHourEnv instance
        solution: List of moves [(vehicle_id, direction, distance), ...]
        initial_state: Initial state of the puzzle
        delay: Initial delay in seconds between moves
    """
    if solution is None or len(solution) == 0:
        print("No solution to visualize!")
        return
    
    print("\n" + "=" * 60)
    print(f"VISUALIZING SOLUTION ({len(solution)} moves)")
    print("=" * 60)
    print("Controls:")
    print("  - LEFT/RIGHT Arrow: Navigate backward/forward")
    print("  - SPACE: Toggle auto-play")
    print("  - Numbers 1-9: Set speed (1=slowest, 9=fastest)")
    print("  - Q or ESC: Quit visualization")
    print("=" * 60)
    
    move_index = 0
    auto_play = False
    running = True
    last_move_time = time.time()
    current_delay = delay
    
    # Speed presets (1=slowest, 9=fastest)
    speed_map = {
        pygame.K_1: 2.0,
        pygame.K_2: 1.5,
        pygame.K_3: 1.0,
        pygame.K_4: 0.75,
        pygame.K_5: 0.5,
        pygame.K_6: 0.35,
        pygame.K_7: 0.25,
        pygame.K_8: 0.15,
        pygame.K_9: 0.05,
    }
    
    def apply_moves_up_to(target_index):
        """Apply all moves from start up to target_index"""
        env.set_state(initial_state)
        for i in range(target_index):
            if i < len(solution):
                vehicle_id, direction, distance = solution[i]
                env.move_vehicle(vehicle_id, direction, distance)
    
    # Show initial state
    env.render()
    print(f"\nInitial state")
    print(f"Move: 0/{len(solution)} | Speed: {current_delay:.2f}s | Auto-play: OFF")
    env.print_state()
    
    while running:
        # Process pygame events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False
                
                elif event.key == pygame.K_SPACE:
                    # Toggle auto-play
                    auto_play = not auto_play
                    print(f"\n{'▶' if auto_play else '⏸'} Auto-play: {'ON' if auto_play else 'OFF'} (Speed: {current_delay:.2f}s)")
                    last_move_time = time.time()
                
                elif event.key == pygame.K_RIGHT:
                    # Move forward
                    if move_index < len(solution):
                        move_index += 1
                        apply_moves_up_to(move_index)
                        env.render()
                        
                        if move_index > 0:
                            vehicle_id, direction, distance = solution[move_index - 1]
                            print(f"\n→ Move {move_index}/{len(solution)}: {vehicle_id} → {direction} by {distance}")
                        
                        if env.is_goal():
                            print("\n" + "🎉" * 20)
                            print("GOAL REACHED!")
                            print("🎉" * 20)
                    else:
                        print("\n⚠ Already at the end of solution")
                
                elif event.key == pygame.K_LEFT:
                    # Move backward
                    if move_index > 0:
                        move_index -= 1
                        apply_moves_up_to(move_index)
                        env.render()
                        
                        if move_index == 0:
                            print(f"\n← Back to initial state (Move 0/{len(solution)})")
                        else:
                            vehicle_id, direction, distance = solution[move_index - 1]
                            print(f"\n← Move {move_index}/{len(solution)}: After {vehicle_id} → {direction} by {distance}")
                    else:
                        print("\n⚠ Already at the start")
                
                elif event.key in speed_map:
                    # Change speed
                    current_delay = speed_map[event.key]
                    speed_num = list(speed_map.keys()).index(event.key) + 1
                    print(f"\n⚡ Speed changed to level {speed_num} ({current_delay:.2f}s per move)")
        
        # Auto-play mode
        if auto_play and move_index < len(solution):
            current_time = time.time()
            if current_time - last_move_time >= current_delay:
                move_index += 1
                apply_moves_up_to(move_index)
                env.render()
                
                vehicle_id, direction, distance = solution[move_index - 1]
                print(f"\n▶ Move {move_index}/{len(solution)}: {vehicle_id} → {direction} by {distance}")
                last_move_time = current_time
                
                if env.is_goal():
                    print("\n" + "🎉" * 20)
                    print("GOAL REACHED!")
                    print("🎉" * 20)
                    auto_play = False
        
        # Auto-pause at end
        if auto_play and move_index >= len(solution):
            auto_play = False
            print("\n✓ Finished visualizing all moves! Auto-play paused.")
            print("   Press Q or ESC to exit, or use arrow keys to review.")
        
        env.clock.tick(30)
    
    print("\n✓ Visualization window closed!")


def main():
    """Main function to run visualization"""
    parser = argparse.ArgumentParser(description='Visualize Rush Hour puzzle solution')
    parser.add_argument(
        '--puzzle',
        type=str,
        default='easy_1',
        choices=list(PUZZLES.keys()),
        help='Puzzle to solve (default: easy_1)'
    )
    parser.add_argument(
        '--algorithm',
        type=str,
        default='bfs',
        choices=['bfs', 'astar'],
        help='Search algorithm to use (default: bfs)'
    )
    parser.add_argument(
        '--heuristic',
        type=str,
        default='blocking',
        choices=['null', 'blocking', 'recursive'],
        help='Heuristic for A* (default: blocking). null=h(n)=0, blocking=count blockers, recursive=transitive blocking'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='Delay between moves in seconds (default: 1.0)'
    )
    parser.add_argument(
        '--tile-size',
        type=int,
        default=80,
        help='Size of tiles in pixels (default: 80)'
    )
    
    args = parser.parse_args()
    
    # Create environment
    env = RushHourEnv(PUZZLES[args.puzzle], render_mode='human', tile_size=args.tile_size)
    initial_state = env.reset()
    
    print("\n" + "=" * 60)
    print(f"Solving puzzle: {args.puzzle}")
    print(f"Algorithm: {args.algorithm.upper()}")
    if args.algorithm == 'astar':
        print(f"Heuristic: {args.heuristic}")
    print("=" * 60)
    
    # Solve puzzle
    solution = None
    if args.algorithm == 'bfs':
        solution = breadth_first_search(env, initial_state, verbose=True)
    elif args.algorithm == 'astar':
        # Select heuristic function
        heuristic_map = {
            'null': null_heuristic,
            'blocking': blocking_vehicles_heuristic,
            'recursive': recursive_blocking_heuristic
        }
        heuristic_func = heuristic_map[args.heuristic]
        solution = a_star_search(env, initial_state, heuristic_func, verbose=True)
    
    if solution is None:
        print("\n❌ No solution found or algorithm not implemented yet!")
        env.close()
        return
    
    # Reset environment to initial state for visualization
    env.reset()
    
    # Visualize solution (pass initial_state for backward navigation)
    visualize_solution(env, solution, initial_state, delay=args.delay)
    
    env.close()
    print("\nVisualization complete!")


if __name__ == "__main__":
    main()
