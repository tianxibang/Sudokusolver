from collections import Counter
import time

class Sudoku():

    def __init__(self):
        # Changed from global to instance variable for safety
        self.board = self.makeboard()

    def makeboard(self):
        sudokuboard = dict()
        print("Enter Sudoku board row by row, top to bottom or type example, to get an example.")
        print("Use digits 1-9 for numbers and 0 or . for blanks.")

        cell = 1  # tracks cell number 1..81
        for row in range(1, 10):
            while True:
                row_input = input(f"Row {row} (9 numbers, use 0 or . for blank): ").strip()
                if row_input == "example":
                    sudokuboard = {1: 0, 2: 8, 3: 0, 4: 0, 5: 1, 6: 0, 7: 0, 8: 0, 9: 2, 10: 0, 11: 3, 12: 0, 13: 5, 14: 8, 15: 0, 16: 0, 17: 0, 18: 9, 19: 0, 20: 0, 21: 0, 22: 0, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 2, 31: 0, 32: 0, 33: 6, 34: 0, 35: 5, 36: 0, 37: 0, 38: 1, 39: 0, 40: 7, 41: 0, 42: 0, 43: 0, 44: 0, 45: 8, 46: 0, 47: 0, 48: 6, 49: 0, 50: 0, 51: 0, 52: 0, 53: 0, 54: 0, 55: 5, 56: 0, 57: 0, 58: 0, 59: 0, 60: 9, 61: 0, 62: 3, 63: 0, 64: 0, 65: 0, 66: 0, 67: 3, 68: 7, 69: 0, 70: 0, 71: 0, 72: 0, 73: 9, 74: 4, 75: 0, 76: 0, 77: 2, 78: 5, 79: 0, 80: 0, 81: 0}
                    return sudokuboard
                # Clean input
                row_input = row_input.replace(".", "0").replace(" ", "")
                
                if len(row_input) != 9 or not all(c.isdigit() for c in row_input):
                    print("Invalid row. Please enter exactly 9 digits (0-9).")
                    continue

                for c in row_input:
                    sudokuboard[cell] = int(c)
                    cell += 1
                break

        return sudokuboard
    
    def print_board(self):
        for i in range(1, 82):
            index = i
            if index % 27 == 1 and index != 1: # slight formatting fix
                print("-" * 22)
            
            # Use self.board instead of currentpuzzle
            val = self.board[i]
            print(val if val != 0 else ".", end=" ")
            
            if index % 9 == 0:
                print("")
            elif index % 3 == 0:
                print("|", end =" ")
    
    def check_vertical(self, cell, test):
        vertical_index = ((cell - 1) % 9) + 1
        values_in_vertical = set()
        cell_value = self.board[cell]
        
        for i in range(0, 9):
            idx = vertical_index + i * 9
            values_in_vertical.add(self.board[idx])
            
        if test not in values_in_vertical and cell_value == 0:
            return True
        else:
            return False
        
    def check_horizontal(self, cell, test):
        horizontal_index = (cell - 1) // 9
        values_in_horizontal = set()
        cell_value = self.board[cell]
        
        for i in range(1, 10):
            idx = i + horizontal_index * 9
            values_in_horizontal.add(self.board[idx])

        if test not in values_in_horizontal and cell_value == 0:
            return True
        else:
            return False
    
    def check_box(self, cell, test):
        # Identify which 3x3 box we are in
        box_index = 3 * ((cell - 1) // 27) + ((cell - 1) % 9) // 3 + 1
        values_in_box = set()
        cell_value = self.board[cell]
        
        for i in range(1, 10):
            # Complex math to find indices of all 9 cells in that box
            test_cell = ((i - 1) % 3) + 1 + ((i - 1) // 3) * 9 + \
                        ((box_index - 1) % 3) * 3 + ((box_index - 1) // 3) * 27
            values_in_box.add(self.board[test_cell])
            
        if test not in values_in_box and cell_value == 0:
            return True
        else:
            return False
        
    def get_all_candidates(self):
        sudokuboard_candidates = {}

        for cell in range(1, 82):
            # Only check candidates if the cell is actually empty
            if self.board[cell] == 0:
                for test in range(1, 10):
                    if (self.check_box(cell, test) and 
                        self.check_horizontal(cell, test) and 
                        self.check_vertical(cell, test)):
                            sudokuboard_candidates.setdefault(cell, set()).add(test)
        return sudokuboard_candidates
    
    def fill_single_candidates(self):
        valuechanged = True
        
        # Keep running until no "Naked Singles" are found
        while valuechanged:
            valuechanged = False
            candidates_board = self.get_all_candidates() 
            
            for cell in list(candidates_board.keys()):
                candidates = candidates_board[cell]
                if len(candidates) == 1:
                    value = next(iter(candidates))
                    self.board[cell] = value
                    
                    print(f"Naked Single: Cell {cell} set to {value}")
                    valuechanged = True
                    break # Restart loop with fresh candidates
        return valuechanged
                
    def _process_group(self, group_indices, candidates_board):
        """
        Helper function: Checks a specific list of cell indices
        for numbers that appear as a candidate exactly once.
        """
        # 1. Collect all candidates in this specific group
        all_values = []
        for cell in group_indices:
            if cell in candidates_board:
                all_values.extend(candidates_board[cell])

        # 2. Count frequencies
        counts = Counter(all_values)
        unique_numbers = [num for num, count in counts.items() if count == 1]

        # 3. Fill the unique numbers
        for unique_num in unique_numbers:
            for cell in group_indices:
                if cell in candidates_board and unique_num in candidates_board[cell]:
                    print(f"Hidden Single: Cell {cell} set to {unique_num}")
                    
                    self.board[cell] = unique_num
                    
                    # IMPORTANT: We made a change. We must stop immediately 
                    # and return True so the main loop can refresh candidates.
                    return True
        
        return False

    def fill_hidden_singles(self):
        """
        Scans Verticals, Horizontals, and Boxes for Hidden Singles.
        """
        # Get candidates at the start
        candidates_board = self.get_all_candidates()

        # --- CHECK VERTICALS ---
        for col in range(1, 10):
            col_indices = [col + (row * 9) for row in range(9)]
            if self._process_group(col_indices, candidates_board):
                return True # <--- BUG FIX: Return immediately on change

        # --- CHECK HORIZONTALS ---
        for row in range(9):
            row_indices = [(row * 9) + i for i in range(1, 10)]
            if self._process_group(row_indices, candidates_board):
                return True # <--- BUG FIX: Return immediately on change

        # --- CHECK 3x3 BOXES ---
        for box_row in range(3):
            for box_col in range(3):
                box_indices = []
                start_cell = (box_row * 27) + (box_col * 3) + 1
                for r in range(3):
                    for c in range(3):
                        cell = start_cell + (r * 9) + c
                        box_indices.append(cell)
                
                if self._process_group(box_indices, candidates_board):
                    return True # <--- BUG FIX: Return immediately on change
                    
        return False

    def propagate(self):
        """
        Runs logical solvers repeatedly until they stop making progress.
        Returns False if the board becomes invalid (a cell has 0 options),
        True otherwise.
        """
        progress = True
        while progress:
            progress = False
            
            # 1. Run Naked Singles
            # Capture state before running to check for changes
            state_before = self.board.copy()
            self.fill_single_candidates() 
            if self.board != state_before:
                progress = True
            
            # 2. Run Hidden Singles
            # Your hidden singles function returns True if it changed something
            if self.fill_hidden_singles():
                progress = True
        
        # 3. Validation Check
        # Check if we broke the board (empty cell with NO candidates)
        candidates = self.get_all_candidates()
        for i in range(1, 82):
            if self.board[i] == 0:
                # If an empty cell has no candidates, it's a dead end
                if i not in candidates or len(candidates[i]) == 0:
                    return False 
        return True

    def solve_with_lookahead(self):
        # 1. Check if Solved (no 0s left in values)
        if 0 not in self.board.values():
            return True

        # 2. Find the best cell to guess (Minimum Remaining Values)
        candidates_board = self.get_all_candidates()
        
        # Filter only empty cells
        empty_cells = [cell for cell in range(1, 82) if self.board[cell] == 0]
        
        if not empty_cells:
            return True 
            
        # Check for immediate dead ends (empty cells with 0 options)
        for cell in empty_cells:
            if cell not in candidates_board or len(candidates_board[cell]) == 0:
                return False 

        # Pick cell with fewest candidates
        best_cell = min(empty_cells, key=lambda x: len(candidates_board[x]))
        options = list(candidates_board[best_cell])
        
        # 3. The Guessing Loop
        for guess in options:
            # A. SNAPSHOT: Save the board before we mess with it
            saved_state = self.board.copy()
            
            # B. GUESS: Apply the number
            self.board[best_cell] = guess
            print(f"Guessing {guess} on cell {best_cell}...") # Optional debug

            # C. PROPAGATE: Run all logic rules to see consequences
            if self.propagate():
                # D. RECURSE: If logic succeeded (board valid), try to solve the rest
                if self.solve_with_lookahead():
                    return True
            
            # E. BACKTRACK: If we get here, the guess failed.
            # Restore the board EXACTLY as it was before the guess
            print(f"Guess: {guess} on cell {best_cell} was wrong, backtrack!")
            self.board = saved_state
            
        return False

    def run(self):
        if __name__ == "__main__":
            self.print_board()
            print("\n--- Solving with Lookahead ---")
            
            # Start the timer
            start_time = time.time()
            
            success = self.solve_with_lookahead()
            # Stop the timer
            end_time = time.time()
            duration = end_time - start_time
            
            if success:
                print("\nSOLVED!")
                self.print_board()
                # Print the time formatted to 4 decimal places
                print(f"\nTime taken: {duration:.4f} seconds")
            else:
                print("\nUnsolvable puzzle.")

Sudoku1 = Sudoku()
Sudoku1.run()