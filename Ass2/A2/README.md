# COMP3211 Assignment 2: Rush Hour Puzzle

## Overview

In this assignment, you will implement search algorithms to solve the Rush Hour sliding block puzzle. You will implement both uninformed search (BFS) and informed search (A*), design heuristic functions, and compare their performance on puzzles of varying difficulty.

### Learning Objectives

By completing this assignment, you will:
- Understand and implement **Breadth-First Search (BFS)** for optimal path finding
- Implement **A\* Search** with priority queue management
- Design and implement **admissible heuristics** for informed search
- Handle **cycle detection** in reversible state spaces
- Gain practical experience with algorithmic complexity analysis

### Assignment Tasks

You are required to implement **three components**:

1. **Breadth-First Search (BFS)**
   - Queue-based graph search for optimal solutions
   - Cycle detection with visited set
   - Path reconstruction

2. **A\* Search**
   - Priority queue ordered by f(n) = g(n) + h(n)
   - Support for multiple heuristic functions
   - Optimal solution with admissible heuristics

3. **Heuristic Functions**
   - `blocking_vehicles_heuristic`: Count direct blockers
   - `recursive_blocking_heuristic`: Consider transitive blocking

### The Environment

- **Rush Hour puzzle** on a 6×6 grid with sliding vehicles
- **Goal**: Move the Red Car to the exit on the right edge
- **Vehicles**: Can only move along their orientation (H or V)
- **Constraints**: Vehicles cannot overlap; moves are reversible (creates cycles)
- **Five difficulty levels**: From easy (6 moves) to hard (35+ moves)

**Environment Characteristics:**
1. **Reversible actions**: Any move can be undone, creating cycles in the state space
2. **Exponential branching**: Vehicle can move multiple cells, creating many successors per state
3. **Large state space**: Even small puzzles can have thousands of reachable states

### Grading Criteria

**Testing Protocol:**

- Your implementations can be tested on **5 public test puzzles** (provided for practice)
- Additional **hidden test puzzles** will be used for final grading
- Each puzzle will be evaluated on:

  - **Solution optimality**: Does it find the shortest path?
  - **Correctness**: Does it find a valid solution and reach the goal?
  - **Performance**: Completes within reasonable time limits

- During grading, your implemented search algorithms with your heuristic functions will be tested on **multiple hidden test puzzles with different levels of difficulty**.

    - You will receive full scores (25) on this assignment if **all hidden tests** are passed. 
    - You will receive partial scores if some of your implementations cannot pass all hidden tests.

## Setup Instructions

### Prerequisites
- Python 3.8 (recommended)

### Installation

```bash
# Create environment by Conda
conda create --name 3211A2 python=3.8
conda activate 3211A2

# Install required packages
pip install pygame numpy
```

### Verify Installation

Test the environment with manual control:

```bash
python manual_control.py --puzzle easy_1
```

If you see a 6×6 grid with colored vehicles and can move them with commands, you're ready to go!

---

## Project Structure
```
A2/
├── rush_hour_env.py              # Core game environment (DO NOT MODIFY)
├── puzzle_configs.py             # 5 test puzzles (DO NOT MODIFY)
├── manual_control.py             # Manual testing tool
├── visualize_steps.py            # Solution visualizer
├── search/
│   ├── __init__.py              # Package initialization
│   ├── utils.py                 # Helper functions (PROVIDED)
│   ├── bfs.py                   # TODO: IMPLEMENT THIS
│   ├── astar.py                 # TODO: IMPLEMENT THIS
│   └── heuristics.py            # TODO: IMPLEMENT THIS
└── README.md                    # This file
```

### Key Files for Implementation

- **[search/bfs.py](search/bfs.py)**: Implement `breadth_first_search()` function
- **[search/astar.py](search/astar.py)**: Implement `a_star_search()` function
- **[search/heuristics.py](search/heuristics.py)**: Implement `blocking_vehicles_heuristic()` and `recursive_blocking_heuristic()`

---

## Getting Started

### Step 1: Understand the Environment

**The Rush Hour Puzzle:**
- 6×6 grid with vehicles that slide horizontally (H) or vertically (V)
- **Red Car** (labeled 'R') must reach the rightmost edge (columns 4-5)
- Vehicles have different lengths (2 or 3 cells)
- Blocks are static obstacles
- Vehicles cannot overlap with blocks or other vehicles, or pass through each other
- Each move slides a vehicle by 1+ cells in its orientation direction

Run manual control to understand the game mechanics:

```bash
# Simple puzzle - learn the basics
python manual_control.py --puzzle easy_1

# Medium difficulty - more blocking
python manual_control.py --puzzle medium_1

# Hard puzzle - complex interactions
python manual_control.py --puzzle hard_1
```

**Manual Control Commands:**
- **Command Format**: `<VehicleID><Direction><Distance>`
- **Example**: `RR2` (Move Red car Right 2 cells)
- **Directions**: `U`=Up, `D`=Down, `L`=Left, `R`=Right
- **Other**: `reset` or `r`, `quit` or `q`, `help` or `h`

### Step 2: Study the State Representation

In [rush_hour_env.py](rush_hour_env.py), each state is a dictionary mapping vehicle IDs to their properties:

**State Dictionary:**
```python
{
    'R': {'pos': (2, 0), 'length': 2, 'orientation': 'H'},
    'A': {'pos': (0, 3), 'length': 3, 'orientation': 'V'},
    'B': {'pos': (1, 1), 'length': 2, 'orientation': 'H'},
    # ... more vehicles
}
```

**Key Concepts:**
- `pos`: (row, col) of vehicle's top-left cell
- `length`: Number of cells the vehicle occupies
- `orientation`: 'H' (horizontal) or 'V' (vertical)

**NOTE**: Blocks are NOT in state; they are static obstacles and stored separately in `self.blocks`.

### Step 3: Understand the Helper Functions

Check [search/utils.py](search/utils.py) to understand provided utilities:

Example usage:
```python
# Convert state dict to hashable tuple (for visited sets)
state_tuple = state_to_tuple(state)

# Generate all valid successor states
for next_state, (vehicle_id, direction, distance) in get_all_successors(env, state):
    # Process successor...
    pass

# Check if goal is reached
if env.is_goal():
    # Goal reached!
    pass
```

**Important:** The `get_all_successors()` function generates ALL possible moves from a state, including moves of varying distances (e.g., moving 1, 2, or 3 cells if space allows).

### Step 4: Implement Breadth-First Search

**What you need to implement:**
- `breadth_first_search(env, initial_state, verbose)` in [search/bfs.py](search/bfs.py)

**Algorithm Requirements:**
1. Use a queue (FIFO) for frontier management (use `collections.deque`)
2. Maintain a `visited` set to track explored states (use `state_to_tuple()`)
3. Track parent pointers or path for solution reconstruction
4. Return list of moves: `[(vehicle_id, direction, distance), ...]`

**Key Challenge:** Rush Hour has **reversible moves** (a car can move back and forth). Without a visited set, BFS will explore infinitely. You MUST track visited states!

**Expected behavior:**
- Guarantees optimal solution (shortest path)
- May explore many states on hard puzzles (10,000+)

### Step 5: Implement A\* Search

**What you need to implement:**
- `a_star_search(env, initial_state, heuristic_func, verbose)` in [search/astar.py](search/astar.py)

**Algorithm Requirements:**
1. Use a priority queue ordered by f(n) = g(n) + h(n) (use `heapq`)
2. Track `g_scores` dictionary to find better paths to states
3. Maintain a `visited` set for explored states
4. Support any heuristic function passed as parameter
5. Return list of moves: `[(vehicle_id, direction, distance), ...]`

**Priority Queue Tip:**
```python
import heapq
frontier = []
heapq.heappush(frontier, (f_score, counter, state_tuple, g_score, path))
f, cnt, state_tuple, g, path = heapq.heappop(frontier)
```

Use a `counter` to break ties when f-scores are equal.

**Expected behavior:**
- Finds optimal solution with admissible heuristics
- Explores fewer states than BFS with good heuristics

### Step 6: Implement Heuristics

**What you need to implement:**
- `blocking_vehicles_heuristic(env, state)` in [search/heuristics.py](search/heuristics.py)
- `recursive_blocking_heuristic(env, state)` in [search/heuristics.py](search/heuristics.py)

**Blocking Vehicles Heuristic:**
- Count vehicles **directly blocking** Red Car's path to exit
- Only count vertical vehicles in the Red Car's row, to the right of it
- Must be **admissible** (never overestimate true cost)

**Why it's admissible:** Each blocking vehicle must move at least once, so the count is a lower bound.

**Recursive Blocking Heuristic:**
- Consider transitive dependencies (vehicles blocking the blockers)
- Recursively compute minimum moves needed
- Must remain admissible (never overestimate)

### Step 7: Test Your Implementation

Visualize your solutions step-by-step:

```bash
# Test BFS on easy puzzle
python visualize_steps.py --puzzle easy_1 --algorithm bfs

# Test BFS on medium puzzle
python visualize_steps.py --puzzle medium_1 --algorithm bfs

# Test A* with null heuristic (should behave like BFS)
python visualize_steps.py --puzzle easy_1 --algorithm astar --heuristic null

# Test A* with blocking heuristic (should be faster)
python visualize_steps.py --puzzle hard_1 --algorithm astar --heuristic blocking

# Test A* with recursive heuristic (should be fastest)
python visualize_steps.py --puzzle hard_2 --algorithm astar --heuristic recursive
```

**Visualization Controls:**
- **LEFT/RIGHT Arrow**: Navigate through solution steps
- **SPACE**: Toggle auto-play
- **1-9**: Adjust playback speed (1=slowest, 9=fastest)
- **ESC or Q**: Quit

---

## Performance Expectations

Upon successful implementation, your algorithms should achieve:

| Puzzle   | Optimal Moves |
| -------- | ------------- |
| easy_1   | 6             |
| medium_1 | 17            |
| medium_2 | 19            |
| hard_1   | 30            |
| hard_2   | 44            |

---

## Common Issues and Tips

### Debugging Tips

1. **Use visualization**: Watch your solution step-by-step to verify correctness
2. **Test on easy_1 first**: Don't start with hard puzzles
3. **Verify optimality**: Compare solution length with BFS (should be identical)
4. **Check visited set**: Print its size to ensure cycle detection is working

### Common Mistakes

1. **Forgetting cycle detection**: Results in infinite loops or never terminating
2. **Not using state_to_tuple()**: Dict objects aren't hashable for sets
3. **Wrong priority queue**: f(n) must be the primary sort key, not g(n)

### Getting Help

If your implementation isn't working:
1. Check that you're using the provided utility functions correctly
2. Test each component separately (BFS first, then A*, then heuristics)
3. Verify your heuristic never overestimates (print h(n) vs actual cost)
4. Use print statements to debug state expansion order

---

## Submission Guidelines

**Code Files to Submit:**
1. `search/bfs.py` - Your BFS implementation
2. `search/astar.py` - Your A\* implementation
3. `search/heuristics.py` - Your heuristic implementations

**Important:** Ensure your code runs on the provided test puzzles without errors.

---

## Additional Resources

- **Python Priority Queue**: https://docs.python.org/3/library/heapq.html
- **Python Deque**: https://docs.python.org/3/library/collections.html#collections.deque

Good luck! 🚗🎯