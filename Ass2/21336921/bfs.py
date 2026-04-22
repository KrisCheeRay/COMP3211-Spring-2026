"""
Breadth-First Search (BFS) for Rush Hour puzzle
"""

from collections import deque
from typing import Dict, List, Tuple, Optional
import time
from .utils import state_to_tuple, tuple_to_state, get_all_successors


def breadth_first_search(env, initial_state: Dict, verbose: bool = True) -> Optional[List[Tuple[str, str, int]]]:
    """
    Breadth-First Search to solve Rush Hour puzzle
    
    BFS explores all states at depth d before exploring states at depth d+1.
    Guarantees finding the optimal solution (fewest moves).
    
    Args:
        env: RushHourEnv instance
        initial_state: Starting state of the puzzle
        verbose: Print progress information
    
    Returns:
        List of moves [(vehicle_id, direction, distance), ...] or None if no solution
    """
    if verbose:
        print("\n" + "=" * 60)
        print("Starting Breadth-First Search (BFS)")
        print("=" * 60)
    
    start_time = time.time()
    
    # ========================================
    # STEP 1: Check if initial state is already the goal
    # ========================================
    # Before starting the search, check if we're already at the goal.
    # Use env.set_state() to load the state, then env.is_goal() to check.
    env.set_state(initial_state)
    if env.is_goal():
        if verbose:
            print("Initial state is already the goal!")
        return []
    
    # ========================================
    # STEP 2: Initialize BFS data structures
    # ========================================
    # BFS uses a QUEUE (FIFO) to explore states level by level.
    # Key data structures:
    # 1. queue: Use collections.deque()
    # 2. visited: Set to track explored states
    # 3. parent: Dictionary to track where each state came from (for path reconstruction)
    # 4. move_to_state: Dictionary to track which move led to each state
    #
    # IMPORTANT: States must be converted to tuples using state_to_tuple()

    # ======== TODO 1-3 BEGIN ========

    # TODO 1: Initialize the queue with the initial state
    initial_tuple = state_to_tuple(initial_state)
    queue = deque([initial_state])
    

    # TODO 2: Track visited states to avoid exploring the same state multiple times
    visited = {initial_tuple}


    # TODO 3: Track parent and move for path reconstruction
    # parent[state] = previous_state (or None for initial state)
    # move_to_state[state] = (vehicle_id, direction, distance) that led to this state
    parent = {initial_tuple: None}
    move_to_state = {initial_tuple: None}

    # ======== TODO 1-3 END ========
    
    nodes_expanded = 0
    max_queue_size = 1
    
    # ========================================
    # STEP 3: Main BFS loop
    # ========================================
    # BFS explores states in order of increasing depth (distance from start).
    # This guarantees that the first solution found is optimal (fewest moves).
    #
    # Loop structure:
    # 1. Dequeue the next state from the FRONT of the queue (FIFO)
    # 2. Expand this state by generating all possible successor states
    # 3. For each successor:
    #    - Check if already visited (skip if yes)
    #    - Mark as visited
    #    - Check if it's the goal (return solution if yes)
    #    - Add to the BACK of the queue for later exploration
    while queue:
        # Track statistics
        max_queue_size = max(max_queue_size, len(queue))
        

        # ====== TODO 4 BEGIN ======

        # # TODO 4: Dequeue from FRONT (FIFO) - this is critical for BFS!
        # Use popleft() not pop() - pop() would make it DFS (LIFO)
        current_state = queue.popleft()
    
        # ====== TODO 4 END ======


        nodes_expanded += 1
        
        if verbose and nodes_expanded % 100 == 0:
            print(f"Nodes expanded: {nodes_expanded}, Queue size: {len(queue)}, Visited: {len(visited)}")
        
        # ======== TODO 5 BEGIN ========
        # TODO 5: Generate successor states
        # ========================================
        # Use the provided get_all_successors() function to generate all valid moves
        # from the current state. This function returns a list of tuples:
        # [(new_state, vehicle_id, direction, distance), ...]
        successors = get_all_successors(env, current_state)
        
        # ======== TODO 5 END ========


        # ======== TODO 6 BEGIN ========
        # STEP 4: Process each successor state (pseudocode)
        # For each possible move from current state:
        # 1. Convert state to tuple (for hashing)
        # 2. Check if already visited (skip if yes - avoid cycles)
        # 3. Mark as visited (we're exploring it now)
        # 4. Record parent and move (needed for path reconstruction)
        # 5. Check if goal state (if yes, reconstruct and return path)
        # 6. Add to queue (explore its children later)

        for new_state, vehicle_id, direction, distance in successors:
            new_tuple = state_to_tuple(new_state)
            
            # 2. Skip if already visited - prevents cycles and redundant exploration
            if new_tuple in visited:
                continue
            
            # 3. Mark as visited NOW (before checking goal) to prevent adding it multiple times
            visited.add(new_tuple)
            
            # 4. Record parent and move for path reconstruction
            current_tuple = state_to_tuple(current_state)
            parent[new_tuple] = current_tuple
            move_to_state[new_tuple] = (vehicle_id, direction, distance)
            
            env.set_state(new_state)
            # 5. Check if goal state

            
            if env.is_goal():
                # Reconstruct path by walking backwards through parent pointers
                # Start at goal state, follow parents back to initial state
                path = []
                trace_tuple = new_tuple
                while parent[trace_tuple] is not None:
                    path.append(move_to_state[trace_tuple])  # Move that led to this state
                    trace_tuple = parent[trace_tuple]  # Move to parent state

                # Path was built backwards (goal -> start), so reverse it
                path.reverse()
                
                elapsed_time = time.time() - start_time
                
                if verbose:
                    print("\n" + "=" * 60)
                    print("✓ SOLUTION FOUND!")
                    print("=" * 60)
                    print(f"Solution length: {len(path)} moves")
                    print(f"Nodes expanded: {nodes_expanded}")
                    print(f"States visited: {len(visited)}")
                    print(f"Max queue size: {max_queue_size}")
                    print(f"Time elapsed: {elapsed_time:.3f} seconds")
                    print("=" * 60)
                
                return path
            
            
            # 7. Add successor to queue for later exploration
            # If not the goal, add to the BACK of the queue.
            # It will be explored after all states at the current depth.
            # This is what makes BFS explore level-by-level.
            queue.append(new_state)
    

        # ======== TODO 6 END ========



    # ===== DO NOT MODIFY BELOW THIS LINE =====
    # ========================================
    # STEP 5: Handle case when no solution exists
    # ========================================
    # If the queue becomes empty without finding a goal, no solution exists.
    # This means we've explored all reachable states from the initial state.
    elapsed_time = time.time() - start_time
    
    if verbose:
        print("\n" + "=" * 60)
        print("✗ NO SOLUTION FOUND")
        print("=" * 60)
        print(f"Nodes expanded: {nodes_expanded}")
        print(f"States visited: {len(visited)}")
        print(f"Time elapsed: {elapsed_time:.3f} seconds")
        print("=" * 60)
    
    return None
