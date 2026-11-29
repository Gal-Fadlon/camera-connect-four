import random


def print_board(board):
    for row in board:
        print(" ".join(["X" if cell == 1 else "O" if cell == 2 else "-" for cell in row]))
    print("1 2 3 4 5 6 7")


def create_board():
    return [[0 for _ in range(7)] for _ in range(6)]


def find_legal_moves(board):
    return [c for c in range(7) if board[0][c] == 0]


def make_move(board, column, disc):
    for row in reversed(board):
        if row[column] == 0:
            row[column] = disc
            return True
    return False  # If the column is full, return False


def computer_move_level_1(board):
    legal_moves = find_legal_moves(board)

    # Choose the first legal move
    return random.choice(legal_moves) if legal_moves else -1  # Return -1 if no moves are possible


def computer_move_level_2(board):
    legal_moves = find_legal_moves(board)

    # Start with a basic defensive strategy
    for column in legal_moves:
        # Simulate the move
        temp_board = [list(row) for row in board]
        make_move(temp_board, column, 2)
        if check_win(temp_board):
            return column  # Play the winning move

    # If no immediate threats, choose the first legal move
    return random.choice(legal_moves) if legal_moves else -1  # Return -1 if no moves are possible


def computer_move_level_3(board):
    legal_moves = find_legal_moves(board)

    # Start with a basic defensive strategy
    for column in legal_moves:
        # Simulate the move
        temp_board = [list(row) for row in board]
        make_move(temp_board, column, 2)
        if check_win(temp_board):
            return column  # Play the winning move

    # Block the player's winning move
    for column in legal_moves:
        temp_board = [list(row) for row in board]
        make_move(temp_board, column, 1)
        if check_win(temp_board):
            return column  # Block player's win

    # If no immediate threats, choose the first legal move
    return random.choice(legal_moves) if legal_moves else -1  # Return -1 if no moves are possible


def check_line(line):
    count = 0
    last_disc = 0
    for disc in line:
        if disc == last_disc and disc != 0:
            count += 1
        else:
            count = 1
            last_disc = disc
        if count == 4:
            return True
    return False


def check_win(board):
    # Check horizontal lines
    for row in board:
        if check_line(row):
            return True

    # Check vertical lines
    for col in range(7):
        column = [board[row][col] for row in range(6)]
        if check_line(column):
            return True

    # Check diagonal lines
    # Diagonals from bottom-left to top-right and bottom-right to top-left
    for c in range(4):  # Only the first four columns can start a winning diagonal
        for r in range(3):  # Only the bottom three rows can start a winning diagonal
            if check_line([board[r + i][c + i] for i in range(4)]) or \
                    check_line([board[r + i][c + 3 - i] for i in range(4)]):
                return True

    return False


# main
if __name__ == "__main__":
        board = create_board()

        computer_level = int(input("Choose computer level between 1 to 3 when 1 is the easiest and 3 is the hardest:"))
        player = 1
        while True:
            print_board(board)
            move = int(input("Enter your move: ")) - 1
            if move not in find_legal_moves(board):
                print("Illegal move")
                continue
            make_move(board, move, player)
            if check_win(board):
                print_board(board)
                print(f"Player {player} wins!")
                break
            player = 3 - player  # Switch player
            if computer_level == 1:
                move = computer_move_level_1(board)
            elif computer_level == 2:
                move = computer_move_level_2(board)
            else:
                move = computer_move_level_3(board)
            print(f"Computer move: {move + 1}")
            make_move(board, move, player)
            if check_win(board):
                print_board(board)
                print(f"Player {player} wins!")
                break
            player = 3 - player  # Switch player

    # move = computer_move_level_3([
    #     [0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0],
    #     [1, 0, 0, 0, 0, 0, 0],
    #     [1, 0, 0, 0, 2, 0, 0],
    #     [1, 1, 0, 2, 2, 0, 0]
    # ])
    #
    # print(move)