SIZE = 15
WIN = 5
EMPTY = ''
BLACK = '흑'
WHITE = '백'


def make_board():
    board = []
    for r in range(SIZE):
        row = []
        for c in range(SIZE):
            row.append(EMPTY)
        board.append(row)
    return board


def in_board(r, c):
    return 0 <= r < SIZE and 0 <= c < SIZE


def can_place(board, r, c):
    if not in_board(r, c):
        return False
    return board[r][c] == EMPTY


def count_dir(board, r, c, dr, dc):
    stone = board[r][c]
    count = 0
    nr = r + dr
    nc = c + dc
    while in_board(nr, nc) and board[nr][nc] == stone:
        count += 1
        nr += dr
        nc += dc
    return count


def is_win(board, r, c):
    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        total = 1 + count_dir(board, r, c, dr, dc) + count_dir(board, r, c, -dr, -dc)
        if total >= WIN:
            return True
    return False


def is_open_three(board, r, c, dr, dc):
    a = count_dir(board, r, c, dr, dc)
    b = count_dir(board, r, c, -dr, -dc)
    if 1 + a + b != 3:
        return False
    r1 = r + (a + 1) * dr
    c1 = c + (a + 1) * dc
    r2 = r - (b + 1) * dr
    c2 = c - (b + 1) * dc
    return can_place(board, r1, c1) and can_place(board, r2, c2)


def is_double_three(board, r, c):
    count = 0
    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        if is_open_three(board, r, c, dr, dc):
            count += 1
    return count >= 2


def is_full(board):
    for row in board:
        if EMPTY in row:
            return False
    return True


def next_turn(stone):
    if stone == BLACK:
        return WHITE
    return BLACK


def board_text(board):
    shape = {BLACK: '●', WHITE: '○', EMPTY: '·'}
    head = '   ' + ''.join(str(c % 10) for c in range(SIZE))
    lines = [head]
    for r in range(SIZE):
        row_str = ''.join(shape[board[r][c]] for c in range(SIZE))
        lines.append(f'{r:2} ' + row_str)
    return '\n'.join(lines)