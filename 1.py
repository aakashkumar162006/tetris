import pygame, random

class Board:
    def __init__(self):
        self.board = [[[0, 0] for _ in range(10)] for _ in range(10)]

    def is_within_bounds(self, r, c):
        if r < 0 or c < 0 or r > 9 or c > 9:
            return False
        return True

    def is_occupied(self, r, c):
        if self.is_within_bounds(r, c):
            return self.board[r][c][0] == 1
        raise IndexError

    def occupy_cell(self, r, c, color = 'black'):
        if self.is_within_bounds(r, c):
            self.board[r][c] = [1, color]
        else:
            raise IndexError

    def vacate_cell(self, r, c):
        if self.is_within_bounds(r, c):
            self.board[r][c] = [0, 0]
        else:
            raise IndexError

    def display_board(self):
        for i in range(10):
            for j in range(10):
                print(self.board[i][j][0], end = ' ')
            print()

    def draw(self, screen):
        for i in range(10):
            for j in range(10):
                if self.board[i][j][0] == 1:
                    x = 50 + j * 60
                    y = 50 + i * 70
                    rect = pygame.Rect(x, y, 60, 70)

                    pygame.draw.rect(screen, self.board[i][j][1], rect)
                    pygame.draw.rect(screen, 'black', rect, 1)

    def line_clear(self):
        remove = set()
        for i in range(10):
            if all(j[0] == 1 for j in self.board[i]):
                remove.add(i)

        new_board = []
        for i in range(10):
            if i in remove:
                continue
            new_board.append(self.board[i])

        for i in range(len(remove)):
            new_board.insert(0, [[0, 0] for _ in range(10)])

        self.board = new_board
        lines_cleared = len(remove)
        score = lines_cleared * 10

        return score


# Tetriminoes
class Tetrimino:
    tetriminoes = {
        "I": [[1, 1, 1, 1]],

        "O": [[1, 1],
            [1, 1]],

        "T": [[0, 1, 0],
            [1, 1, 1]],

        "S": [[0, 1, 1],
            [1, 1, 0]],

        "Z": [[1, 1, 0],
            [0, 1, 1]],

        "J": [[1, 0, 0],
            [1, 1, 1]],

        "L": [[1, 0],
            [1, 0],
            [1, 1]]
    }
    colors = {
        "I": 'purple',
        "O": 'red',
        "T": 'orange',
        "S": 'yellow',
        "Z": 'green',
        "J": 'pink',
        "L": 'blue'
    }

    def __init__(self, shape, row, column):
        if row < 0 or column < 0 or row > 9 or column > 9:
            raise IndexError
        else:
            self.shape = [row.copy() for row in self.tetriminoes[shape]]
            self.row = row
            self.column = column
            self.color = self.colors[shape]

    def move_down(self):
        self.row += 1

    def move_horizontal(self, direction):
        if direction not in (-1, 1):
            raise ValueError("Direction must be -1 or 1")

        self.column += direction

    def can_place(self, board, r = None, c = None):
        if r is not None: row = r
        else: row = self.row
        if c is not None: col = c
        else: col = self.column

        for i in range(len(self.shape)):
            for j in range(len(self.shape[0])):     
                if self.shape[i][j] == 0:
                    continue
                abs_row, abs_col = row + i, col + j
                # print(abs_row, abs_col)

                if not board.is_within_bounds(abs_row, abs_col):
                    return False

                if board.is_occupied(abs_row, abs_col):
                    return False
        return True

    def place(self, board, r = None, c = None):
        if r is not None: row = r
        else: row = self.row
        if c is not None: col = c
        else: col = self.column

        if not self.can_place(board, r, c):
            return False

        for i in range(len(self.shape)):
            for j in range(len(self.shape[0])):
                if self.shape[i][j] == 0:
                    continue

                abs_row, abs_col = row + i, col + j
                board.occupy_cell(abs_row, abs_col, self.color)

        return True

    def remove(self, board):
        for i in range(len(self.shape)):
            for j in range(len(self.shape[0])):
                if self.shape[i][j] == 0:
                    continue

                abs_row, abs_col = self.row + i, self.column + j
                board.vacate_cell(abs_row, abs_col)
        return True

    def try_move(self, board, del_row, del_col):
        og_row, og_col = self.row, self.column
        self.row += del_row
        self.column += del_col

        verdict = self.can_place(board)
        if verdict:
            return True

        else:
            self.row, self.column = og_row, og_col
            return False

    def rotate(self):
        new_shape = [[] for _ in range(len(self.shape[0]))]
        for j in range(len(self.shape[0])):
            for i in range(len(self.shape) - 1, -1, -1):
                new_shape[j].append(self.shape[i][j])

        self.shape = new_shape

    def try_rotate(self, board):
        new_shape = [[] for _ in range(len(self.shape[0]))]
        og_shape = self.shape
        for j in range(len(self.shape[0])):
            for i in range(len(self.shape) - 1, -1, -1):
                new_shape[j].append(self.shape[i][j])

        self.shape = new_shape
        if self.can_place(board):
            return True

        elif self.can_place(board, self.row, self.column - 1):
            self.column -= 1
            return True

        elif self.can_place(board, self.row, self.column + 1):
            self.column += 1
            return True

        else:
            self.shape = og_shape
            return False

    def hard_drop(self, board):
        while self.try_move(board, 1, 0):
            pass

        return self.lock_piece(board)

    def lock_piece(self, board):
        if not self.place(board):
            return 0
        
        return board.line_clear()

    def draw(self, screen):
        for i in range(len(self.shape)):
            for j in range(len(self.shape[0])):
                if self.shape[i][j]:
                    x = 50 + (self.column + j) * 60
                    y = 50 + (self.row + i) * 70

                    rect = pygame.Rect(x, y, 60, 70)
                    pygame.draw.rect(screen, self.color, rect)
                    pygame.draw.rect(screen, 'black', rect, 1)

    def draw_preview(self, screen):
        rows = len(self.shape)
        cols = len(self.shape[0])

        offset_x = 750 + (350 - cols * 60) // 2
        offset_y = 350 + (350 - rows * 70) // 2

        for i in range(rows):
            for j in range(cols):
                if self.shape[i][j]:
                    x = offset_x + j * 60
                    y = offset_y + i * 70

                    rect = pygame.Rect(x, y, 60, 70)
                    pygame.draw.rect(screen, self.color, rect)
                    pygame.draw.rect(screen, 'black', rect, 1)


# b = Board()
# L = Tetrimino("L", 1, 1)
# for i in range(2, 5):
#     for j in range(10):
#         b.occupy_cell(i, j)

# b.occupy_cell(1,1)
# b.line_clear()
# b.display_board()

# Initial Setup
pygame.init()
screen = pygame.display.set_mode((1200, 800))
width = 1200
height = 800 # Screen size
clock = pygame.time.Clock() # Framerate instance
running = True # Game status
rect = pygame.Rect(50, 50, 600, 700)
gravity_interval = 1.0
pygame.display.set_caption("Tetris")

# Score
font = pygame.font.SysFont("Arial", 36)
text_surface = font.render("Score: 0", True, (0, 0, 0))
text_rect = text_surface.get_rect(center=(850, 200))
next_tetrimino_val = random.choice(["L", "I", "S", "Z", "O", "T", "J"])

# Preview
preview_font = pygame.font.SysFont("Arial", 30)
preview_text = preview_font.render("Preview", True, (0, 0, 0))
preview_text_rect = preview_text.get_rect(center=(925, 320))
preview_rect = pygame.Rect(750, 350, 350, 350)
game_over_font = pygame.font.SysFont("Arial", 60)
restart_font = pygame.font.SysFont("Arial", 30)

game_over_text = game_over_font.render(
    "GAME OVER", True, "red"
)

restart_text = restart_font.render(
    "Press R to Restart", True, "black"
)
game_over_rect = game_over_text.get_rect(center=(600, 300))
restart_rect = restart_text.get_rect(center=(600, 380))

b = Board()
score = 0
dt = 0
game_state = "playing"
while running:
    if game_state == "playing":    
        tetrimino_val = next_tetrimino_val
        next_tetrimino_val = random.choice(["L", "I", "S", "Z", "O", "T", "J"])
        preview = Tetrimino(next_tetrimino_val, 0, 0)

        new_tetrimino = Tetrimino(tetrimino_val, 0, 0)
        if not new_tetrimino.can_place(b):
            print("GAME OVER: Spawn position occupied")
            b.display_board()
            game_state = "game_over"

        else:
            piece_status = True
            dt = 0
            while piece_status and running:
            # if user clicks 'X', quit
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                        

                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_s:
                            if not new_tetrimino.try_move(b, 1, 0):
                                score += new_tetrimino.lock_piece(b)
                                piece_status = False

                        elif event.key == pygame.K_a:
                            new_tetrimino.try_move(b, 0, -1)

                        elif event.key == pygame.K_d:
                            new_tetrimino.try_move(b, 0, 1)

                        elif event.key == pygame.K_w:
                            new_tetrimino.try_rotate(b)

                        elif event.key == pygame.K_SPACE:
                            score += new_tetrimino.hard_drop(b)
                            piece_status = False

                screen.fill('grey')

                pygame.draw.rect(screen, 'white', rect)
                # Columns
                for i in range(11):
                    pygame.draw.line(screen, 'black', (50 + i * 60, 50), (50 + i * 60, 750), 1)

                # Rows
                for i in range(11):
                    pygame.draw.line(screen, 'black', (50, 50 + i * 70), (650, 50 + i * 70), 1)

                if dt > gravity_interval:
                    if not new_tetrimino.try_move(b, 1, 0):
                        score += new_tetrimino.lock_piece(b)
                        piece_status = False
                    dt -= gravity_interval            

                
                text_surface = font.render(f"Score: {score}", True, (0, 0, 0))

                screen.blit(text_surface, text_rect)
                b.draw(screen)
                new_tetrimino.draw(screen)
                pygame.draw.rect(screen, 'black', preview_rect)
                preview.draw_preview(screen)
                screen.blit(preview_text, preview_text_rect)
                pygame.display.flip()
                dt += clock.tick(60) / 1000

    elif game_state == "game_over":
        screen.blit(game_over_text, game_over_rect)
        screen.blit(restart_text, restart_rect)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game_state = "playing"
                    b = Board()
                    score = 0
                    dt = 0
                    next_tetrimino_val = random.choice(["L", "I", "S", "Z", "O", "T", "J"])

        clock.tick(60)

pygame.quit()