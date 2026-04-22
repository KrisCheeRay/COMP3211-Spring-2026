"""
Heuristic functions for A* search in Rush Hour puzzle

All heuristics must be admissible (never overestimate) to guarantee optimal solutions.
"""

from typing import Dict


def null_heuristic(env, state: Dict) -> int:
    """
    Null heuristic - always returns 0
    
    This reduces A* to Uniform Cost Search (equivalent to BFS for uniform costs).
    Used as a baseline for comparison.
    
    Args:
        env: RushHourEnv instance
        state: Current puzzle state
    
    Returns:
        0 (no heuristic guidance)
    """
    return 0


def blocking_vehicles_heuristic(env, state: Dict) -> int:
    """
    Count the number of vehicles directly blocking the Red Car's path to exit
    
    This heuristic counts vehicles that are:
    - Vertically oriented
    - Located in columns between the Red Car and the exit
    - Intersecting the Red Car's row
    
    Admissibility: Each blocking vehicle must move at least once to clear the path.
    Therefore, the count never overestimates the actual cost.
    
    Args:
        env: RushHourEnv instance
        state: Current puzzle state
    
    Returns:
        Number of vehicles blocking the Red Car's path
    """
    # ========================================
    # STEP 1: Check if Red Car exists
    # ========================================
    if 'R' not in state:
        return 0
    
    # ========================================
    # STEP 2: Get Red Car information
    # ========================================
    # Extract Red Car's position and calculate its right edge
    # The exit is on the right side of the grid, so we need to check
    # all columns from the Red Car's right edge to the exit
    
    # ======== TODO 1 BEGIN ========
    
    # TODO 1: Get Red Car information
    # Get the Red Car's row (which row it's in)
    # Calculate the Red Car's right edge (column after its rightmost cell)
    # Hint: use red_car['pos'] and red_car['length']
    red_car = state['R']
    red_row = red_car['pos'][0]
    red_right_edge = red_car['pos'][1] + red_car['length']
    
    # ======== TODO 1 END ========
    
    blocking_count = 0
    
    # ========================================
    # STEP 3: Count blocking vehicles
    # ========================================
    # Iterate through all vehicles and count those that:
    # 1. Are vertically oriented (only vertical vehicles can block horizontal Red Car)
    # 2. Are in a column to the right of the Red Car
    # 3. Intersect the Red Car's row
    
    # ======== TODO 2 BEGIN ========
    
    # TODO 2: Iterate through all vehicles and count blockers
    # For each vehicle in state:
    #   1. Skip if it's the Red Car ('R') or 'blocks'
    #   2. Check if vehicle is vertical ('V' orientation), if YES
    #       (a) Get vehicle's column position
    #       (b) Get vehicle's row range (start and end)
    #       (c) Check if vehicle is in Red Car's path:
    #           - Column must be >= red_right_edge (to the right)
    #           - Column must be < env.grid_size (within grid)
    #           - Vehicle must intersect Red Car's row
    #       (d) If all conditions met, increment blocking_count
    for vehicle_id, vehicle in state.items():

        if vehicle_id == 'R' or vehicle_id == 'blocks':
            continue
        
        if vehicle['orientation'] == 'V':
            vehicle_col = vehicle['pos'][1]
            vehicle_row_start = vehicle['pos'][0]
            vehicle_row_end = vehicle_row_start + vehicle['length'] - 1
            
            if (vehicle_col >= red_right_edge and 
                vehicle_col < env.grid_size and 
                vehicle_row_start <= red_row <= vehicle_row_end):
                blocking_count += 1
    
    
    # ======== TODO 2 END ========
    
    # ========================================
    # STEP 4: Check for immovable blocks
    # ========================================
    # If there are immovable blocks in the Red Car's path, the puzzle is unsolvable
    
    # ======== TODO 3 BEGIN ========
    
    # TODO 3: Check for blocks in the path
    # If env has blocks (hasattr(env, 'blocks')):
    #   For each block position:
    #     If block is in Red Car's row and to the right of Red Car:
    #       Return float('inf') (puzzle is unsolvable)
    if hasattr(env, 'blocks'):
        for block_pos in env.blocks:
            block_row, block_col = block_pos
            if block_row == red_row and block_col >= red_right_edge:
                return float('inf')
    
    # ======== TODO 3 END ========
    
    return blocking_count


def recursive_blocking_heuristic(env, state: Dict) -> int:
    """
    Advanced heuristic that considers transitive blocking relationships
    
    This heuristic recursively computes the minimum number of moves needed to clear 
    the Red Car's path by considering:
    1. Vehicles directly blocking the Red Car
    2. Vehicles blocking those blockers (secondary blockers)
    3. Recursive dependencies through all levels
    
    The heuristic performs a recursive dependency analysis to determine which vehicles
    must move to create a clear path, ensuring admissibility by counting each vehicle
    at most once and always underestimating.
    
    Admissibility: We count each vehicle at most once in the dependency chain and use
    MIN when there are multiple ways to clear a blocker, ensuring we never overestimate.
    
    Args:
        env: RushHourEnv instance
        state: Current puzzle state
    
    Returns:
        Estimated minimum moves to clear path
    """
    # ========================================
    # STEP 1: Check if Red Car exists
    # ========================================
    if 'R' not in state:
        return 0
    
    # ========================================
    # STEP 2: Get Red Car information and build occupancy grid
    # ========================================
    red_car = state['R']
    red_row = red_car['pos'][0]
    red_right_edge = red_car['pos'][1] + red_car['length']
    
    # Build occupancy grid - shows which vehicle occupies each cell
    grid = [[None for _ in range(env.grid_size)] for _ in range(env.grid_size)]
    
    for vehicle_id, vehicle in state.items():
        if vehicle_id == 'blocks':
            continue
        
        row, col = vehicle['pos']
        length = vehicle['length']
        orientation = vehicle['orientation']
        
        if orientation == 'H':
            for i in range(length):
                if 0 <= col + i < env.grid_size:
                    grid[row][col + i] = vehicle_id
        else:  # 'V'
            for i in range(length):
                if 0 <= row + i < env.grid_size:
                    grid[row + i][col] = vehicle_id
    
    # Add blocks to grid
    if hasattr(env, 'blocks'):
        for block_pos in env.blocks:
            block_row, block_col = block_pos
            if 0 <= block_row < env.grid_size and 0 <= block_col < env.grid_size:
                grid[block_row][block_col] = 'BLOCK'
    
    # Check for immovable blocks in path
    for col in range(red_right_edge, env.grid_size):
        if grid[red_row][col] == 'BLOCK':
            return float('inf')
    
    # ========================================
    # STEP 3: Initialize memoization
    # ========================================
    # Memoization to avoid counting same vehicle multiple times
    counted_vehicles = set()
    
    # ========================================
    # STEP 4: Define recursive helper function
    # ========================================
    def compute_clearing_cost(vehicle_id: str) -> int:
        """
        Recursively compute minimum moves needed to clear a vehicle from Red Car's path
        
        Returns the minimum number of vehicles that must move to allow this vehicle
        to move out of the way.
        """
        # Base cases - avoid double counting or invalid vehicles
        if vehicle_id in counted_vehicles:
            return 0  # Already counted in this dependency chain
        
        if vehicle_id == 'R' or vehicle_id == 'BLOCK' or vehicle_id == 'blocks':
            return 0
        
        if vehicle_id not in state:
            return 0
        
        # Mark as counted to avoid double-counting
        counted_vehicles.add(vehicle_id)
        
        vehicle = state[vehicle_id]
        row, col = vehicle['pos']
        length = vehicle['length']
        orientation = vehicle['orientation']
        
        # Cost starts at 1 for moving this vehicle itself
        cost = 1
        
        if orientation == 'V':
            # ======== TODO 1 BEGIN ========
            # TODO 1: Check if vertical vehicle can move up or down
            # Check if space above is free: row > 0 and grid[row - 1][col] is None
            # Check if space below is free: row + length < env.grid_size and grid[row + length][col] is None
            # If either direction is free, return cost (vehicle can move with 1 move)
            can_move_up = row > 0 and grid[row - 1][col] is None
            can_move_down = row + length < env.grid_size and grid[row + length][col] is None

            if can_move_up or can_move_down:
                return cost  # Vehicle can move with 1 move
            
            # ======== TODO 1 END ========
            
            # ======== TODO 2 BEGIN ========
            # TODO 2: Both directions blocked - recursively compute clearing costs
            # Initialize cost_up and cost_down to float('inf')
            # If space above exists and is blocked:
            #   Get blocker_up = grid[row - 1][col]
            #   If blocker exists and not already counted:
            #     cost_up = compute_clearing_cost(blocker_up)
            # If space below exists and is blocked:
            #   Get blocker_down = grid[row + length][col]
            #   If blocker exists and not already counted:
            #     cost_down = compute_clearing_cost(blocker_down)
            # Take MINIMUM of cost_up and cost_down (only need to clear one direction!)
            # Add min_clearing to cost if it's not infinity
            cost_up = float('inf')
            cost_down = float('inf')
            if row > 0:
                blocker_up = grid[row - 1][col]
                if blocker_up and blocker_up not in counted_vehicles:
                    cost_up = compute_clearing_cost(blocker_up)
            if row + length < env.grid_size:
                blocker_down = grid[row + length][col]
                if blocker_down and blocker_down not in counted_vehicles:
                    cost_down = compute_clearing_cost(blocker_down) 
            min_clearing = min(cost_up, cost_down)
            if min_clearing != float('inf'):
                cost += min_clearing
            
            # ======== TODO 2 END ========
            
        else:  # Horizontal vehicle
            # ======== TODO 3 BEGIN ========
            # TODO 3: Check if horizontal vehicle can move left or right
            # Check if space left is free: col > 0 and grid[row][col - 1] is None
            # Check if space right is free: col + length < env.grid_size and grid[row][col + length] is None
            # If either direction is free, return cost (vehicle can move with 1 move)
            can_move_left = col > 0 and grid[row][col - 1] is None
            can_move_right = col + length < env.grid_size and grid[row][col + length] is None
            if can_move_left or can_move_right:
                return cost  # Vehicle can move with 1 move
            
            # ======== TODO 3 END ========
            
            # ======== TODO 4 BEGIN ========
            # TODO 4: Both directions blocked - recursively compute clearing costs
            # Initialize cost_left and cost_right to float('inf')
            # If space left exists and is blocked:
            #   Get blocker_left = grid[row][col - 1]
            #   If blocker exists and not already counted:
            #     cost_left = compute_clearing_cost(blocker_left)
            # If space right exists and is blocked:
            #   Get blocker_right = grid[row][col + length]
            #   If blocker exists and not already counted:
            #     cost_right = compute_clearing_cost(blocker_right)
            # Take MINIMUM of cost_left and cost_right (only need to clear one direction!)
            # Add min_clearing to cost if it's not infinity
            cost_left = float('inf')
            cost_right = float('inf')
            if col > 0:
                blocker_left = grid[row][col - 1]
                if blocker_left and blocker_left not in counted_vehicles:
                    cost_left = compute_clearing_cost(blocker_left)
            if col + length < env.grid_size:
                blocker_right = grid[row][col + length]
                if blocker_right and blocker_right not in counted_vehicles:
                    cost_right = compute_clearing_cost(blocker_right)
            min_clearing = min(cost_left, cost_right)
            if min_clearing != float('inf'):
                cost += min_clearing
            # ======== TODO 4 END ========
        
        return cost
    
    # ========================================
    # STEP 5: Find all direct blockers and sum their clearing costs
    # ========================================
    total_cost = 0
    
    for col in range(red_right_edge, env.grid_size):
        cell_occupant = grid[red_row][col]
        if cell_occupant and cell_occupant != 'R' and cell_occupant != 'BLOCK':
            # Recursively compute cost to clear this vehicle
            total_cost += compute_clearing_cost(cell_occupant)
    
    return total_cost
