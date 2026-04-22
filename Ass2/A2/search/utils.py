"""
Utility functions for search algorithms
"""

from typing import Dict, List, Tuple


def state_to_tuple(state: Dict) -> tuple:
    """
    Convert state dictionary to immutable tuple for hashing
    
    Args:
        state: Dictionary of vehicle configurations
    
    Returns:
        Tuple representation that can be hashed
    """
    return tuple(sorted(
        (vehicle_id, vehicle['pos'], vehicle['length'], vehicle['orientation'])
        for vehicle_id, vehicle in state.items()
    ))


def tuple_to_state(state_tuple: tuple) -> Dict:
    """
    Convert tuple representation back to state dictionary
    
    Args:
        state_tuple: Tuple representation of state
    
    Returns:
        Dictionary representation of state
    """
    state = {}
    for vehicle_id, pos, length, orientation in state_tuple:
        state[vehicle_id] = {
            'pos': pos,
            'length': length,
            'orientation': orientation
        }
    return state


def get_all_successors(env, state: Dict) -> List[Tuple[Dict, str, str, int]]:
    """
    Get all possible successor states from current state
    
    Args:
        env: RushHourEnv instance
        state: Current state dictionary
    
    Returns:
        List of tuples: (new_state, vehicle_id, direction, distance)
    """
    successors = []
    
    # Set environment to current state
    env.set_state(state)
    
    # Try moving each vehicle in each valid direction (sorted for determinism)
    for vehicle_id in sorted(state.keys()):
        vehicle = state[vehicle_id]
        orientation = vehicle['orientation']
        
        # Determine valid directions based on orientation
        if orientation == 'H':
            directions = ['left', 'right']
        else:
            directions = ['up', 'down']
        
        for direction in directions:
            # Try moving different distances (1 to max possible)
            for distance in range(1, env.grid_size):
                cells_moved, error = env.move_vehicle(vehicle_id, direction, distance)
                
                if cells_moved == distance:
                    # Valid move - record the new state
                    new_state = env.get_state()
                    successors.append((new_state, vehicle_id, direction, distance))
                    
                    # Reset to original state for next attempt
                    env.set_state(state)
                else:
                    # Can't move this distance, no point trying larger distances
                    break
    
    return successors
