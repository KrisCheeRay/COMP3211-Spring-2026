"""
Rush Hour Environment
A sliding block puzzle where the goal is to move the Red Car to the exit.
"""

import pygame
import numpy as np
import copy
from typing import Dict, Tuple, List, Optional


class RushHourEnv:
    """
    Rush Hour puzzle environment
    
    Grid: 6x6
    Vehicles: Dictionary with vehicle_id -> properties
    Goal: Move Red Car ('R') to the exit on the right edge
    """
    
    # Colors for visualization
    COLORS = {
        'R': (255, 50, 50),      # Red Car (target)
        'background': (240, 240, 240),
        'grid': (180, 180, 180),
        'exit': (100, 200, 100),
        'exit_border': (0, 150, 0),
        'default': (70, 130, 200),  # Blue for all non-red vehicles
        'selected': (255, 255, 0),
        'text': (0, 0, 0),
        'exit_text': (255, 255, 255),
        'block': (80, 80, 80),       # Dark gray for obstacles
        'block_border': (50, 50, 50)
    }
    
    def __init__(self, puzzle_config: Dict, render_mode: Optional[str] = None, tile_size: int = 80):
        """
        Initialize Rush Hour environment
        
        Args:
            puzzle_config: Dictionary defining the puzzle
                Format: {
                    'R': {'pos': (row, col), 'length': 2, 'orientation': 'H'},
                    'A': {'pos': (row, col), 'length': 3, 'orientation': 'V'},
                    'blocks': [(row1, col1), (row2, col2)],  # Optional
                    ...
                }
            render_mode: 'human' for visualization, None for no rendering
            tile_size: Size of each grid cell in pixels
        """
        self.grid_size = 6
        
        # Extract blocks if present, then copy vehicles only
        self.blocks = set(puzzle_config.get('blocks', []))  # Immutable obstacles
        self.vehicles = {k: v for k, v in puzzle_config.items() if k != 'blocks'}
        self.initial_state = {k: v for k, v in puzzle_config.items() if k != 'blocks'}
        
        self.render_mode = render_mode
        self.tile_size = tile_size
        
        # Visualization
        self.window = None
        self.clock = None
        self.selected_vehicle = None
        
        # Assign colors to vehicles (Red for 'R', Blue for all others)
        self.vehicle_colors = {}
        for vid in self.vehicles:
            if vid == 'R':
                self.vehicle_colors[vid] = self.COLORS['R']
            else:
                self.vehicle_colors[vid] = self.COLORS['default']  # All non-red vehicles are blue
        
        if render_mode == 'human':
            self._init_pygame()
    
    def _init_pygame(self):
        """Initialize pygame for rendering"""
        pygame.init()
        window_size = self.grid_size * self.tile_size
        self.window = pygame.display.set_mode((window_size, window_size))
        pygame.display.set_caption("Rush Hour Puzzle")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
    
    def reset(self):
        """Reset environment to initial state"""
        # Deep copy to avoid reference issues
        self.vehicles = {}
        for vid, vehicle_data in self.initial_state.items():
            self.vehicles[vid] = vehicle_data.copy()
        self.selected_vehicle = None
        if self.render_mode == 'human':
            self.render()
        return self.get_state()
    
    def get_state(self) -> Dict:
        """Get current state"""
        return copy.deepcopy(self.vehicles)
    
    def set_state(self, state: Dict):
        """Set environment to a specific state"""
        self.vehicles = copy.deepcopy(state)
    
    def get_grid(self) -> np.ndarray:
        """Get 2D grid representation of current state"""
        grid = np.full((self.grid_size, self.grid_size), ' ', dtype=object)
        
        # Place blocks first
        for block_pos in self.blocks:
            row, col = block_pos
            if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
                grid[row][col] = 'X'  # Mark blocks with 'X'
        
        # Then place vehicles
        for vehicle_id, vehicle in self.vehicles.items():
            row, col = vehicle['pos']
            length = vehicle['length']
            orientation = vehicle['orientation']
            
            if orientation == 'H':
                for i in range(length):
                    if 0 <= col + i < self.grid_size:
                        grid[row][col + i] = vehicle_id
            else:  # 'V'
                for i in range(length):
                    if 0 <= row + i < self.grid_size:
                        grid[row + i][col] = vehicle_id
        
        return grid
    
    def is_valid_position(self, vehicle_id: str, new_pos: Tuple[int, int]) -> bool:
        """Check if moving a vehicle to new_pos is valid"""
        vehicle = self.vehicles[vehicle_id]
        length = vehicle['length']
        orientation = vehicle['orientation']
        row, col = new_pos
        
        # Create temporary state to check
        temp_state = self.vehicles.copy()
        temp_state[vehicle_id] = {
            'pos': new_pos,
            'length': length,
            'orientation': orientation
        }
        
        # Build grid with all other vehicles and blocks
        occupied = set(self.blocks)  # Start with blocks
        for vid, v in temp_state.items():
            if vid == vehicle_id:
                continue
            vrow, vcol = v['pos']
            if v['orientation'] == 'H':
                for i in range(v['length']):
                    occupied.add((vrow, vcol + i))
            else:
                for i in range(v['length']):
                    occupied.add((vrow + i, vcol))
        
        # Check if new position is valid
        cells_to_occupy = []
        if orientation == 'H':
            if col < 0 or col + length > self.grid_size:
                return False
            cells_to_occupy = [(row, col + i) for i in range(length)]
        else:  # 'V'
            if row < 0 or row + length > self.grid_size:
                return False
            cells_to_occupy = [(row + i, col) for i in range(length)]
        
        # Check for collisions
        for cell in cells_to_occupy:
            if cell in occupied:
                return False
        
        return True
    
    def move_vehicle(self, vehicle_id: str, direction: str, distance: int = None) -> tuple:
        """
        Move a vehicle in the specified direction
        In Rush Hour, vehicles slide as far as possible until hitting an obstacle or board edge.
        
        Args:
            vehicle_id: ID of the vehicle to move
            direction: 'up', 'down', 'left', or 'right'
            distance: Optional - specific number of cells to move. 
                     If None, moves as far as possible (Rush Hour behavior)
        
        Returns:
            Tuple of (cells_moved, error_type) where:
            - cells_moved: Number of cells actually moved
            - error_type: None if successful, 'orientation' if wrong direction, 
                         'blocked' if blocked/out of bounds
        """
        if vehicle_id not in self.vehicles:
            return (0, 'invalid_vehicle')
        
        vehicle = self.vehicles[vehicle_id]
        row, col = vehicle['pos']
        orientation = vehicle['orientation']
        
        # Check if movement is allowed based on orientation
        if orientation == 'H' and direction in ['up', 'down']:
            return (0, 'orientation')
        if orientation == 'V' and direction in ['left', 'right']:
            return (0, 'orientation')
        
        # Determine direction delta
        delta = (0, 0)
        if direction == 'up':
            delta = (-1, 0)
        elif direction == 'down':
            delta = (1, 0)
        elif direction == 'left':
            delta = (0, -1)
        elif direction == 'right':
            delta = (0, 1)
        
        # If distance is specified, try to move exactly that amount
        if distance is not None:
            new_pos = (row + delta[0] * distance, col + delta[1] * distance)
            if self.is_valid_position(vehicle_id, new_pos):
                self.vehicles[vehicle_id]['pos'] = new_pos
                return (distance, None)
            return (0, 'blocked')
        
        # Otherwise, slide as far as possible (default Rush Hour behavior)
        cells_moved = 0
        current_pos = (row, col)
        
        while True:
            # Try next position
            next_pos = (current_pos[0] + delta[0], current_pos[1] + delta[1])
            
            if self.is_valid_position(vehicle_id, next_pos):
                current_pos = next_pos
                cells_moved += 1
            else:
                break
        
        # Apply the final position if we moved
        if cells_moved > 0:
            self.vehicles[vehicle_id]['pos'] = current_pos
        
        return (cells_moved, None if cells_moved > 0 else 'blocked')
    
    def move_vehicle_one_cell(self, vehicle_id: str, direction: str) -> bool:
        """
        Move a vehicle exactly one cell in the specified direction.
        This is useful for algorithms that need fine-grained control.
        
        Args:
            vehicle_id: ID of the vehicle to move
            direction: 'up', 'down', 'left', or 'right'
        
        Returns:
            True if move was successful, False otherwise
        """
        cells_moved, error = self.move_vehicle(vehicle_id, direction, distance=1)
        return cells_moved > 0
    
    def is_goal(self) -> bool:
        """Check if puzzle is solved (Red Car at exit)"""
        if 'R' not in self.vehicles:
            return False
        
        red_car = self.vehicles['R']
        row, col = red_car['pos']
        length = red_car['length']
        
        # Red car must be at the rightmost position (exit)
        # Typically row 2, columns 4-5 for a length-2 car
        return col + length == self.grid_size
    
    def get_valid_moves(self) -> List[Tuple[str, str]]:
        """Get all valid moves from current state"""
        moves = []
        
        for vehicle_id, vehicle in self.vehicles.items():
            orientation = vehicle['orientation']
            
            if orientation == 'H':
                directions = ['left', 'right']
            else:
                directions = ['up', 'down']
            
            for direction in directions:
                row, col = vehicle['pos']
                new_pos = [row, col]
                
                if direction == 'up':
                    new_pos[0] -= 1
                elif direction == 'down':
                    new_pos[0] += 1
                elif direction == 'left':
                    new_pos[1] -= 1
                elif direction == 'right':
                    new_pos[1] += 1
                
                if self.is_valid_position(vehicle_id, tuple(new_pos)):
                    moves.append((vehicle_id, direction))
        
        return moves
    
    def select_vehicle_at(self, grid_pos: Tuple[int, int]) -> Optional[str]:
        """Select vehicle at grid position"""
        row, col = grid_pos
        grid = self.get_grid()
        
        if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
            vehicle_id = grid[row][col]
            if vehicle_id != ' ':
                return vehicle_id
        
        return None
    
    def render(self):
        """Render the current state"""
        if self.render_mode != 'human' or self.window is None:
            return
        
        # Clear screen
        self.window.fill(self.COLORS['background'])
        
        # Draw grid lines
        for i in range(self.grid_size + 1):
            # Horizontal lines
            pygame.draw.line(
                self.window,
                self.COLORS['grid'],
                (0, i * self.tile_size),
                (self.grid_size * self.tile_size, i * self.tile_size),
                2
            )
            # Vertical lines
            pygame.draw.line(
                self.window,
                self.COLORS['grid'],
                (i * self.tile_size, 0),
                (i * self.tile_size, self.grid_size * self.tile_size),
                2
            )
        
        # Draw exit indicator (right edge of red car row) - More visible
        if 'R' in self.vehicles:
            red_row = self.vehicles['R']['pos'][0]
            
            # Draw exit background stripe across entire rightmost column
            exit_stripe = pygame.Rect(
                (self.grid_size - 1) * self.tile_size,
                red_row * self.tile_size,
                self.tile_size,
                self.tile_size
            )
            pygame.draw.rect(self.window, self.COLORS['exit'], exit_stripe)
            
            # Draw bold border around exit
            pygame.draw.rect(self.window, self.COLORS['exit_border'], exit_stripe, 4)
            
            # Draw "EXIT" text
            exit_font = pygame.font.Font(None, 28)
            exit_text = exit_font.render("EXIT", True, self.COLORS['exit_text'])
            exit_text_rect = exit_text.get_rect(center=exit_stripe.center)
            self.window.blit(exit_text, exit_text_rect)
        
        # Draw blocks (unmovable obstacles)
        for block_pos in self.blocks:
            row, col = block_pos
            rect = pygame.Rect(
                col * self.tile_size + 4,
                row * self.tile_size + 4,
                self.tile_size - 8,
                self.tile_size - 8
            )
            pygame.draw.rect(self.window, self.COLORS['block'], rect, border_radius=4)
            pygame.draw.rect(self.window, self.COLORS['block_border'], rect, 3, border_radius=4)
            
            # Draw X pattern on blocks
            margin = 15
            pygame.draw.line(
                self.window,
                self.COLORS['block_border'],
                (rect.left + margin, rect.top + margin),
                (rect.right - margin, rect.bottom - margin),
                4
            )
            pygame.draw.line(
                self.window,
                self.COLORS['block_border'],
                (rect.right - margin, rect.top + margin),
                (rect.left + margin, rect.bottom - margin),
                4
            )
        
        # Draw vehicles
        for vehicle_id, vehicle in self.vehicles.items():
            row, col = vehicle['pos']
            length = vehicle['length']
            orientation = vehicle['orientation']
            
            # Determine color
            color = self.vehicle_colors.get(vehicle_id, self.COLORS['default'])
            
            # Highlight selected vehicle
            border_color = self.COLORS['selected'] if vehicle_id == self.selected_vehicle else color
            border_width = 4 if vehicle_id == self.selected_vehicle else 0
            
            # Draw vehicle rectangle
            if orientation == 'H':
                rect = pygame.Rect(
                    col * self.tile_size + 4,
                    row * self.tile_size + 4,
                    length * self.tile_size - 8,
                    self.tile_size - 8
                )
            else:  # 'V'
                rect = pygame.Rect(
                    col * self.tile_size + 4,
                    row * self.tile_size + 4,
                    self.tile_size - 8,
                    length * self.tile_size - 8
                )
            
            pygame.draw.rect(self.window, color, rect, border_radius=8)
            
            if border_width > 0:
                pygame.draw.rect(self.window, border_color, rect, border_width, border_radius=8)
            
            # Draw vehicle ID
            text = self.font.render(vehicle_id, True, self.COLORS['text'])
            text_rect = text.get_rect(center=rect.center)
            self.window.blit(text, text_rect)
        
        # Check if goal reached
        if self.is_goal():
            overlay = pygame.Surface((self.grid_size * self.tile_size, self.grid_size * self.tile_size))
            overlay.set_alpha(200)
            overlay.fill((255, 255, 255))
            self.window.blit(overlay, (0, 0))
            
            win_text = self.font.render("GOAL REACHED!", True, (0, 200, 0))
            win_rect = win_text.get_rect(center=(self.grid_size * self.tile_size // 2, self.grid_size * self.tile_size // 2))
            self.window.blit(win_text, win_rect)
        
        pygame.display.flip()
        self.clock.tick(30)
    
    def close(self):
        """Clean up resources"""
        if self.window is not None:
            pygame.quit()
            self.window = None
    
    def print_state(self):
        """Print text representation of current state"""
        grid = self.get_grid()
        print("\n" + "=" * (self.grid_size * 3 + 1))
        for i, row in enumerate(grid):
            row_str = "|"
            for cell in row:
                row_str += f" {cell} "
            if i == self.vehicles['R']['pos'][0]:
                row_str += " →EXIT"
            print(row_str)
        print("=" * (self.grid_size * 3 + 1))
        if self.is_goal():
            print("🎉 GOAL REACHED! 🎉")
