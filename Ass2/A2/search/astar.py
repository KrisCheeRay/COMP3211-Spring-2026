"""
A* Search for Rush Hour puzzle
"""

import heapq
from typing import Dict, List, Tuple, Optional, Callable
import time
from .utils import state_to_tuple, tuple_to_state, get_all_successors


def a_star_search(env, initial_state: Dict, heuristic_func: Callable, verbose: bool = True) -> Optional[List[Tuple[str, str, int]]]:
    """
    A* Search to solve Rush Hour puzzle
    
    A* uses f(n) = g(n) + h(n) where:
    - g(n) is the actual cost from start to node n
    - h(n) is the estimated cost from node n to goal (heuristic)
    
    TODO: Students need to implement this function
    
    Implementation hints:
    - Use a priority queue (heapq) ordered by f(n) = g(n) + h(n)
    - Track visited states with their g-values
    - Only revisit a state if you found a better path (lower g)
    - Use the provided heuristic_func(env, state) to compute h(n)
    - Ensure tie-breaking for consistent behavior
    
    Args:
        env: RushHourEnv instance
        initial_state: Starting state of the puzzle
        heuristic_func: Heuristic function h(env, state) -> float
        verbose: Print progress information
    
    Returns:
        List of moves [(vehicle_id, direction, distance), ...] or None if no solution
    """
    if verbose:
        print("\n" + "=" * 60)
        print(f"Starting A* Search with {heuristic_func.__name__}")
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
    # STEP 2: Initialize A* data structures
    # ========================================
    # A* uses a PRIORITY QUEUE ordered by f(n) = g(n) + h(n)
    # Key data structures:
    # 1. frontier: Priority queue (use heapq) stores (f_score, counter, state_tuple, g_score)
    # 2. g_scores: Dictionary tracking best cost from start to each state
    # 3. visited: Set to track expanded states (prevents re-expansion)
    # 4. parent: Dictionary to track where each state came from
    # 5. move_to_state: Dictionary to track which move led to each state
    # 6. counter: Tie-breaker for states with equal f-scores (ensures determinism)
    #
    # IMPORTANT: States must be converted to tuples using state_to_tuple()

    # ======== TODO 1-5 BEGIN ========

    # TODO 1: Calculate initial heuristic value
    # Use the provided heuristic function to estimate cost from initial state to goal
    h_initial = heuristic_func(env, initial_state)

    # TODO 2: Initialize priority queue with initial state
    # Priority queue entries are tuples: (f_score, counter, state_tuple, g_score)
    # f_score = g + h, where g=0 for initial state
    # counter ensures deterministic ordering when f_scores are equal, counter is 0 at first and increments with each insertion
    initial_tuple = state_to_tuple(initial_state)
    frontier = []
    heapq.heappush(frontier, (0 + h_initial, 0, initial_tuple, 0))


    # TODO 3: Initialize g_scores dictionary
    # Tracks the best known cost (g) from start to each state
    g_scores = {initial_tuple: 0}


    # TODO 4: Initialize visited set
    # Tracks which states have been expanded (not just discovered)
    visited = set()


    # TODO 5: Track parent and move for path reconstruction
    # parent[state] = previous_state (or None for initial state)
    # move_to_state[state] = (vehicle_id, direction, distance) that led to this state
    parent = {initial_tuple: None}
    move_to_state = {initial_tuple: None}

    # ======== TODO 1-5 END ========
    
    nodes_expanded = 0
    counter = 1  # Counter starts at 1 (initial state used 0)
    max_frontier_size = 1
    
    # ========================================
    # STEP 3: Main A* loop
    # ========================================
    # A* explores states in order of increasing f(n) = g(n) + h(n).
    # This guarantees optimal solution if heuristic is admissible.
    #
    # Loop structure:
    # 1. Pop state with lowest f-score from priority queue
    # 2. Skip if already visited (avoid re-expansion)
    # 3. Mark as visited
    # 4. Late goal test: check if this expanded state is the goal
    #    (checking on expansion, not generation, ensures optimality with admissible heuristics)
    # 5. Generate successors
    # 6. For each successor:
    #    - Calculate new g-score
    #    - Skip if we've found a better path already
    #    - Calculate f-score and add to priority queue
    while frontier:
        # Track statistics
        max_frontier_size = max(max_frontier_size, len(frontier))
        
        # ======== TODO 6-7 BEGIN ========

        # TODO 6: Pop state with lowest f-score from priority queue
        # Use heapq.heappop() which returns the tuple (f_score, counter, state_tuple, g_score)
        f_current, _, current_tuple, g_current = heapq.heappop(frontier)

        # TODO 7: Skip if already visited (avoid re-expansion)
        # A* may add the same state multiple times with different f-scores.
        # Only expand each state once (the first time, which has lowest f-score).
        if current_tuple in visited:
            continue

        # ======== TODO 6-7 END ========
        
        # Mark as visited and convert to state dict
        visited.add(current_tuple)
        current_state = tuple_to_state(current_tuple)
        nodes_expanded += 1

        # ======== TODO 8 BEGIN ========
        # STEP 4: Late goal test — check if the current (just-expanded) state is the goal.
        # Checking here (on expansion) rather than on generation guarantees optimality
        # with admissible heuristics: a node is only expanded once it has the globally
        # lowest f-score, so the first time we expand a goal it must be via the optimal path.
        #
        # If goal reached:
        #   - Reconstruct path by walking parent pointers from current_tuple back to start
        #   - Reverse the path (it was built goal -> start)
        #   - Print stats and return path
        env.set_state(current_state)
        if env.is_goal():
            path = []
            trace_tuple = current_tuple

            while parent[trace_tuple] is not None:
                path.append(move_to_state[trace_tuple])
                trace_tuple = parent[trace_tuple]

            path.reverse()

            elapsed_time = time.time() - start_time

            if verbose:
                print("\n" + "=" * 60)
                print("✓ SOLUTION FOUND!")
                print("=" * 60)
                print(f"Solution length: {len(path)} moves")
                print(f"Nodes expanded: {nodes_expanded}")
                print(f"States visited: {len(visited)}")
                print(f"Max frontier size: {max_frontier_size}")
                print(f"Time elapsed: {elapsed_time:.3f} seconds")
                print("=" * 60)

            return path
        # ======== TODO 8 END ========

        if verbose and nodes_expanded % 100 == 0:
            print(f"Nodes expanded: {nodes_expanded}, Frontier size: {len(frontier)}, f={f_current:.1f}, g={g_current}")
        
        # ========================================
        # STEP 4: Generate successor states
        # ========================================
        # Use the provided get_all_successors() function to generate all valid moves
        # from the current state. Returns: [(new_state, vehicle_id, direction, distance), ...]
        successors = get_all_successors(env, current_state)
        
        # ======== TODO 9 BEGIN ========
        # STEP 5: Process each successor state (pseudocode)
        # For each possible move from current state:
        # 1. Convert state to tuple (for hashing)
        # 2. Skip if already visited (avoid re-expansion)
        # 3. Calculate new g_score = g_current + 1
        # 4. Skip if we've found a better or equal path to this state already
        # 5. Update g_scores, parent, and move_to_state
        # 6. Calculate heuristic h for successor
        # 7. Calculate f_score = g + h
        # 8. Push to priority queue with (f, counter, state_tuple, g)
        # 9. Increment counter

        for new_state, vehicle_id, direction, distance in successors:
            new_tuple = state_to_tuple(new_state)
            
            # 2. Skip if already visited - prevents re-expansion
            if new_tuple in visited:
                continue
            
            # 3. Calculate new g_score (current path cost + 1 move)
            g_new = g_current + 1
            
            # 4. Skip if we already have a better or equal path to this state (Don't forget to check whether the new_tuple in g_scores)
            # This pruning is critical for A* efficiency
            if new_tuple in g_scores and g_new >= g_scores[new_tuple]:
                continue

            # 5. Update g_scores and path tracking
            # This is a new best path to this state
            g_scores[new_tuple] = g_new
            parent[new_tuple] = current_tuple
            move_to_state[new_tuple] = (vehicle_id, direction, distance)

            # 6. Calculate heuristic h for successor
            # Set env state first so the heuristic can inspect the board
            env.set_state(new_state)
            h_new = heuristic_func(env, new_state)
            
            # 7. Calculate f_score = g + h
            f_new = g_new + h_new

            # 8. Push to priority queue
            # Format: (f_score, counter, state_tuple, g_score)
            # Counter ensures deterministic tie-breaking
            heapq.heappush(frontier, (f_new, counter, new_tuple, g_new))
            
            # 9. Increment counter for next insertion
            counter += 1

        # ======== TODO 9 END ========

    # ===== DO NOT MODIFY BELOW THIS LINE =====
    # ========================================
    # STEP 6: Handle case when no solution exists
    # ========================================
    # If the priority queue becomes empty without finding a goal, no solution exists.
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
