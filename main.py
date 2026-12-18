"""StockChess – Brett und Maus (Person 2), mit regeln.py und gegner.py verbunden."""
import asyncio
import pygame
import chess

from regeln import make_move, spielende
from gegner import stockfish_move

SIZE = 64
LEFT, TOP = 36, 76
WIDTH, HEIGHT = 584, 646
LIGHT = (238, 231, 213)
DARK = (111, 145, 120)
BACKGROUND = (24, 29, 34)


# ---------- MODELL ----------

def square_to_grid(square):
    # Wie python-chess: a1 = 0, h8 = 63.
    return 7 - square // 8, square % 8


def create_board(board):
    """Baut board_grid aus dem Spielzustand (board).
    8 Zeilen von Schwarz (oben) bis Weiss (unten)."""
    board_grid = [[0] * 8 for _ in range(8)]
    for square, figur in board.piece_map().items():
        row, col = square_to_grid(square)
        if figur.color == chess.WHITE:
            board_grid[row][col] = figur.piece_type
        else:
            board_grid[row][col] = -figur.piece_type
    return board_grid


# ---------- ANSICHT ----------

def draw_piece(screen, piece, x, y):
    """Zeichnet eine Figur ohne externe Bilddateien."""
    kind = abs(piece)
    fill = (252, 246, 230) if piece > 0 else (39, 46, 53)
    outline = (42, 47, 51) if piece > 0 else (226, 224, 211)

    def polygon(points):
        points = [(x + px, y + py) for px, py in points]
        pygame.draw.polygon(screen, fill, points)
        pygame.draw.polygon(screen, outline, points, 2)

    def circle(cx, cy, radius):
        pygame.draw.circle(screen, fill, (x + cx, y + cy), radius)
        pygame.draw.circle(screen, outline, (x + cx, y + cy), radius, 2)

    if kind == 1:  # Bauer
        polygon([(21, 47), (26, 31), (38, 31), (43, 47)])
        circle(32, 23, 10)
    elif kind == 2:  # Springer
        polygon([(18, 47), (24, 34), (16, 33), (18, 24),
                 (30, 12), (31, 6), (37, 12), (45, 24), (46, 47)])
        pygame.draw.circle(screen, outline, (x + 32, y + 22), 2)
    elif kind == 3:  # Laeufer
        polygon([(19, 47), (26, 31), (38, 31), (45, 47)])
        polygon([(32, 8), (43, 23), (36, 35), (28, 35), (21, 23)])
        pygame.draw.line(screen, outline, (x + 34, y + 15), (x + 29, y + 23), 2)
    elif kind == 4:  # Turm
        polygon([(18, 47), (22, 29), (17, 24), (17, 12), (24, 12),
                 (24, 19), (29, 19), (29, 12), (35, 12), (35, 19),
                 (40, 19), (40, 12), (47, 12), (47, 24), (42, 29), (46, 47)])
    elif kind == 5:  # Dame
        polygon([(18, 47), (23, 32), (15, 14), (26, 23), (32, 9),
                 (38, 23), (49, 14), (41, 32), (46, 47)])
        for cx, cy in [(15, 14), (32, 9), (49, 14)]:
            circle(cx, cy, 3)
    elif kind == 6:  # Koenig
        polygon([(19, 47), (25, 31), (20, 23), (25, 18), (39, 18),
                 (44, 23), (39, 31), (45, 47)])
        polygon([(28, 19), (28, 13), (22, 13), (22, 8), (28, 8),
                 (28, 3), (36, 3), (36, 8), (42, 8), (42, 13),
                 (36, 13), (36, 19)])

    # Gemeinsamer Sockel
    polygon([(18, 45), (46, 45), (49, 53), (15, 53)])


def draw_board(screen, board_grid, selected_square, font):
    for row in range(8):
        for col in range(8):
            x = LEFT + col * SIZE
            y = TOP + row * SIZE
            color = LIGHT if (row + col) % 2 == 0 else DARK
            square = (7 - row) * 8 + col
            pygame.draw.rect(screen, color, (x, y, SIZE, SIZE))

            if selected_square == square:
                pygame.draw.rect(screen, (237, 191, 79), (x, y, SIZE, SIZE), 5)

            piece = board_grid[row][col]
            if piece != 0:
                draw_piece(screen, piece, x, y)

    # Koordinaten des Bretts
    for i in range(8):
        letter = font.render(chr(97 + i), True, (207, 215, 220))
        number = font.render(str(8 - i), True, (207, 215, 220))
        screen.blit(letter, (LEFT + i * SIZE + 26, TOP + 8 * SIZE + 6))
        screen.blit(number, (LEFT - 19, TOP + i * SIZE + 23))


# ---------- STEUERUNG ----------

def handle_click(x, y, board, board_grid, selected_square):
    """Weisse Figur auswaehlen oder den Zug ausfuehren."""
    if not (LEFT <= x < LEFT + 8 * SIZE and TOP <= y < TOP + 8 * SIZE):
        return selected_square

    row = (y - TOP) // SIZE
    col = (x - LEFT) // SIZE
    target = (7 - row) * 8 + col
    piece = board_grid[row][col]

    # Der Spieler spielt Weiss: nur weisse Figuren (> 0) auswaehlen.
    if selected_square is None:
        return target if piece > 0 else None

    if target == selected_square:
        return None

    # Eine andere weisse Figur auswaehlen.
    if piece > 0:
        return target

    # Zug ausfuehren: die Schachregeln kommen aus regeln.py.
    make_move(board, selected_square, target)
    return None


async def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("StockChess")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 22)
    title_font = pygame.font.Font(None, 40)

    board = chess.Board()
    board_grid = create_board(board)
    selected_square = None
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if board.turn == chess.WHITE and spielende(board) == "weiter":
                    selected_square = handle_click(*event.pos, board, board_grid, selected_square)
                    board_grid = create_board(board)

        ergebnis = spielende(board)
        if ergebnis != "weiter":
            message = "Spielende: " + ergebnis
        elif board.turn == chess.WHITE:
            message = "Du bist Weiss: Figur und Zielfeld anklicken."
        else:
            message = "Stockfish denkt nach ..."

        screen.fill(BACKGROUND)
        screen.blit(title_font.render("StockChess", True, (244, 246, 248)), (36, 18))
        draw_board(screen, board_grid, selected_square, font)
        screen.blit(font.render(message, True, (207, 215, 220)), (36, 622))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

        # Erst nach dem Zeichnen: so sieht man den eigenen Zug, bevor Stockfish antwortet.
        if board.turn == chess.BLACK and ergebnis == "weiter":
            stockfish_move(board)
            board_grid = create_board(board)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
