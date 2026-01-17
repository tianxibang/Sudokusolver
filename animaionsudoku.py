from collections import Counter
import time

class Sudoku():

    def __init__(self):
        self.board = self.makeboard()

    def makeboard(self):
        sudokuboard = dict()
        print("Enter Sudoku board row by row, top to bottom or type example, to get an example.")
        print("Use digits 1-9 for numbers and 0 or . for blanks.")

        cell = 1
        for row in range(1, 10):
            while True:
                row_input = input(f"Row {row} (9 numbers, use 0 or . for blank): ").strip()
                if row_input == "example":
                    sudokuboard = {1: 0, 2: 8, 3: 0, 4: 0, 5: 1, 6: 0, 7: 0, 8: 0, 9: 2, 10: 0, 11: 3, 12: 0, 13: 5, 14: 8, 15: 0, 16: 0, 17: 0, 18: 9, 19: 0, 20: 0, 21: 0, 22: 0, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 2, 31: 0, 32: 0, 33: 6, 34: 0, 35: 5, 36: 0, 37: 0, 38: 1, 39: 0, 40: 7, 41: 0, 42: 0, 43: 0, 44: 0, 45: 8, 46: 0, 47: 0, 48: 6, 49: 0, 50: 0, 51: 0, 52: 0, 53: 0, 54: 0, 55: 5, 56: 0, 57: 0, 58: 0, 59: 0, 60: 9, 61: 0, 62: 3, 63: 0, 64: 0, 65: 0, 66: 0, 67: 3, 68: 7, 69: 0, 70: 0, 71: 0, 72: 0, 73: 9, 74: 4, 75: 0, 76: 0, 77: 2, 78: 5, 79: 0, 80: 0, 81: 0}
                    return sudokuboard
                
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
            if i % 27 == 1 and i != 1:
                print("-" * 21)
            
            val = self.board[i]
            print(val if val != 0 else ".", end=" ")
            
            if i % 9 == 0:
                print()
            elif i % 3 == 0:
                print("|", end=" ")
    
    def animate_step(self, delay=0.02):
        # Move cursor up to the start of the board
        # We need to go up past: the board (11 lines) + "--- Solving with Lookahead ---" (1 line)
        print("\033[12A", end="")
        
        # Clear from cursor to end of screen to avoid artifacts
        print("\033[J", end="")
        
        # Print the board in the same position
        self.print_board()
        print("--- Solving with Lookahead ---")
        
        # Force terminal update
        print("", end="", flush=True) 
        time.sleep(delay)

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
        box_index = 3 * ((cell - 1) // 27) + ((cell - 1) % 9) // 3 + 1
        values_in_box = set()
        cell_value = self.board[cell]
        
        for i in range(1, 10):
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
            if self.board[cell] == 0:
                for test in range(1, 10):
                    if (self.check_box(cell, test) and 
                        self.check_horizontal(cell, test) and 
                        self.check_vertical(cell, test)):
                            sudokuboard_candidates.setdefault(cell, set()).add(test)
        return sudokuboard_candidates
    
    def fill_single_candidates(self):
        valuechanged = True
        
        while valuechanged:
            valuechanged = False
            candidates_board = self.get_all_candidates() 
            
            for cell in list(candidates_board.keys()):
                candidates = candidates_board[cell]
                if len(candidates) == 1:
                    value = next(iter(candidates))
                    self.board[cell] = value
                    self.animate_step(delay=0.02)  # Animate each fill
                    valuechanged = True
                    break
        return valuechanged
                
    def _process_group(self, group_indices, candidates_board):
        all_values = []
        for cell in group_indices:
            if cell in candidates_board:
                all_values.extend(candidates_board[cell])

        counts = Counter(all_values)
        unique_numbers = [num for num, count in counts.items() if count == 1]

        for unique_num in unique_numbers:
            for cell in group_indices:
                if cell in candidates_board and unique_num in candidates_board[cell]:
                    self.board[cell] = unique_num
                    self.animate_step(delay=0.02)  # Animate each fill
                    return True
        
        return False

    def fill_hidden_singles(self):
        candidates_board = self.get_all_candidates()

        for col in range(1, 10):
            col_indices = [col + (row * 9) for row in range(9)]
            if self._process_group(col_indices, candidates_board):
                return True

        for row in range(9):
            row_indices = [(row * 9) + i for i in range(1, 10)]
            if self._process_group(row_indices, candidates_board):
                return True

        for box_row in range(3):
            for box_col in range(3):
                box_indices = []
                start_cell = (box_row * 27) + (box_col * 3) + 1
                for r in range(3):
                    for c in range(3):
                        cell = start_cell + (r * 9) + c
                        box_indices.append(cell)
                
                if self._process_group(box_indices, candidates_board):
                    return True
                    
        return False

    def propagate(self):
        progress = True
        while progress:
            progress = False
            
            state_before = self.board.copy()
            self.fill_single_candidates() 
            if self.board != state_before:
                progress = True
            
            if self.fill_hidden_singles():
                progress = True
        
        candidates = self.get_all_candidates()
        for i in range(1, 82):
            if self.board[i] == 0:
                if i not in candidates or len(candidates[i]) == 0:
                    return False 
        return True

    def solve_with_lookahead(self):
        if 0 not in self.board.values():
            return True

        candidates_board = self.get_all_candidates()
        empty_cells = [cell for cell in range(1, 82) if self.board[cell] == 0]
        
        if not empty_cells:
            return True 

        for cell in empty_cells:
            if cell not in candidates_board or len(candidates_board[cell]) == 0:
                return False 

        best_cell = min(empty_cells, key=lambda x: len(candidates_board[x]))
        options = list(candidates_board[best_cell])
        
        for guess in options:
            saved_state = self.board.copy()
            
            self.board[best_cell] = guess
            self.animate_step(delay=0.02) 

            if self.propagate():
                if self.solve_with_lookahead():
                    return True
            
            self.board = saved_state
            self.animate_step(delay=0.02)
            
        return False
    
    def run(self):
        # Clear screen
        print("\033[2J\033[H", end="")
        
        print("Initial Board:")
        self.print_board()
        print("--- Solving with Lookahead ---")
        
        # Hide cursor
        print("\033[?25l", end="")
        
        start_time = time.time()
        
        try:
            if self.solve_with_lookahead():
                # Show the final completed board
                print("\033[12A", end="")
                print("\033[J", end="")
                self.print_board()
                print("--- Solving with Lookahead ---")
                print("\nSOLVED!")
            else:
                print("\n")
                print("Unsolvable.")
                
        except KeyboardInterrupt:
            print("\n")
            print("Stopped by user.")
            
        finally:
            # Show cursor again
            print("\033[?25h", end="")
            
        print(f"Time: {time.time() - start_time:.4f}s")


if __name__ == "__main__":
    Sudoku1 = Sudoku()
    Sudoku1.run()