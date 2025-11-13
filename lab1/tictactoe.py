from enum import Enum


class CellState(Enum):
    EMPTY = " "
    X = "X"
    O = "O"


class Board:
    def __init__(self, size=3):
        
        self.size = size
        
        self.cells = [
            [CellState.EMPTY for _ in range(size)]
            for _ in range(size)
        ]

    def get_cell(self, row, col):
        return self.cells[row][col]

    def set_cell(self, row, col, value: CellState): 
        self.cells[row][col] = value

    def clear_cell(self, row, col):
        self.cells[row][col] = CellState.EMPTY

    def is_cell_empty(self, row, col):
        return self.cells[row][col] == CellState.EMPTY

    def is_full(self):
        for row in self.cells:
            for cell in row:
                if cell == CellState.EMPTY:
                    return False
        return True

    def has_winner(self):

        lines = []

        lines.extend(self.cells)

        for c in range(self.size):
            column = [self.cells[r][c] for r in range(self.size)]
            lines.append(column)

       
        diag1 = [self.cells[i][i] for i in range(self.size)]
        
        diag2 = [self.cells[i][self.size - 1 - i] for i in range(self.size)]
        lines.append(diag1)
        lines.append(diag2)

        
        for line in lines:
            if line[0] != CellState.EMPTY and all(cell == line[0] for cell in line):
                return line[0]  

        return None  

    def __str__(self):
        rows = []
        for r in range(self.size):
            row_str = " | ".join(self.cells[r][c].value for c in range(self.size))
            rows.append(row_str)
        return "\n---------\n".join(rows)



class ICommand:
    def execute(self):
        raise NotImplementedError

    def undo(self):
        raise NotImplementedError



class PlaceMarkCommand(ICommand):
    def __init__(self, board: Board, row, col, player: CellState):
        self.board = board
        self.row = row
        self.col = col
        self.player = player
        self.prev_value = None  

    def execute(self):

        if not self.board.is_cell_empty(self.row, self.col):
            raise ValueError("Клітинка вже зайнята")

        self.prev_value = self.board.get_cell(self.row, self.col)

        self.board.set_cell(self.row, self.col, self.player)

    def undo(self):

        if self.prev_value is not None:
            self.board.set_cell(self.row, self.col, self.prev_value)



class Game:
    def __init__(self):
        self.board = Board()
        self.current_player = CellState.X  
        self.history = []  

    def switch_player(self):
        if self.current_player == CellState.X:
            self.current_player = CellState.O
        else:
            self.current_player = CellState.X

    def make_move(self, row, col):
        command = PlaceMarkCommand(self.board, row, col, self.current_player)
        command.execute()
        self.history.append(command)

    def undo_move(self):
        if not self.history:
            print("Немає ходів для відміни.")
            return
        last_command = self.history.pop()
        last_command.undo()
        self.switch_player()

    def check_winner(self):
        winner = self.board.has_winner()
        if winner == CellState.X:
            return "X"
        if winner == CellState.O:
            return "O"
        if self.board.is_full():
            return "draw"
        return None 

    def print_board(self):
        print(self.board)



def main():
    game = Game()
    print("Гра 'Хрестики-нулики'")
    print("Введи хід у форматі: рядок стовпець (наприклад: 1 1)")
    print("Введи 'undo' щоб скасувати останній хід, або 'exit' щоб вийти.")

    while True:
        game.print_board()
        print(f"Хід гравця: {game.current_player.value}")
        user_input = input("Твій хід: ").strip().lower()

        if user_input == "exit":
            print("Вихід з гри.")
            break

        if user_input == "undo":
            game.undo_move()
            continue

        parts = user_input.split()
        if len(parts) != 2 or not all(p.isdigit() for p in parts):
            print("Невірний формат. Введи: рядок стовпець (наприклад: 1 1)")
            continue


        row = int(parts[0]) - 1
        col = int(parts[1]) - 1

        if not (0 <= row < 3 and 0 <= col < 3):
            print("Координати поза межами поля. Використовуй числа від 1 до 3.")
            continue

        try:
            game.make_move(row, col)
        except ValueError as e:
            print(e)
            continue

        result = game.check_winner()
        if result == "X":
            game.print_board()
            print("Переміг гравець X")
            break
        elif result == "O":
            game.print_board()
            print("Переміг гравець O")
            break
        elif result == "draw":
            game.print_board()
            print("Нічия")
            break

        game.switch_player()


if __name__ == "__main__":
    main()
