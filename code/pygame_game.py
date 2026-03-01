import pygame
import sys
import os
import subprocess
from game_logic import GameLogic
from ai_logic import AIPlayer

pygame.init()

# ─── Constants ───────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 700, 780
BOARD_SIZE = 5
MARGIN = 90
CELL = (WIDTH - 2 * MARGIN) // (BOARD_SIZE - 1)

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bagh-Chaal  |  बाघ-चाल")

# ─── Colors ──────────────────────────────────────────────────────────────────
BG_COLOR      = (44, 24, 16)
BOARD_COLOR   = (205, 170, 100)
LINE_COLOR    = (80, 45, 10)
DOT_COLOR     = (80, 45, 10)
SELECT_COLOR  = (255, 220, 0)
TEXT_COLOR    = (245, 218, 170)
HEADER_COLOR  = (200, 165, 80)
CAPTURE_COLOR = (220, 60, 60)
BTN_COLOR     = (100, 55, 20)
BTN_HOVER     = (140, 80, 30)
BTN_TEXT      = (245, 218, 170)

# ─── Fonts ───────────────────────────────────────────────────────────────────
font_large  = pygame.font.SysFont("Georgia", 22, bold=True)
font_medium = pygame.font.SysFont("Georgia", 16)
font_small  = pygame.font.SysFont("Arial", 13)
font_btn    = pygame.font.SysFont("Georgia", 13, bold=True)

# ─── Helpers ─────────────────────────────────────────────────────────────────
def grid_to_pixel(r, c):
    x = MARGIN + c * CELL
    y = MARGIN + r * CELL
    return x, y

def pixel_to_grid(px, py):
    c = round((px - MARGIN) / CELL)
    r = round((py - MARGIN) / CELL)
    return r, c

def is_valid_grid(r, c):
    return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE

# ─── Diagonal lines of the real Bagh-Chaal board ─────────────────────────────
# These are the actual diagonal lines drawn on the board
DIAGONAL_LINES = [
    # Outer corner diagonals
    ((0,0),(2,2)), ((0,4),(2,2)), ((4,0),(2,2)), ((4,4),(2,2)),
    # Inner cross diagonals through centre
    ((0,0),(4,4)), ((0,4),(4,0)),
    # Mid diagonals
    ((0,2),(2,0)), ((0,2),(2,4)), ((4,2),(2,0)), ((4,2),(2,4)),
    ((2,0),(4,2)), ((2,4),(4,2)),   # these are repeats but harmless
]

# Deduplicate
DIAGONAL_LINES = list(set(tuple(sorted([a,b])) for a,b in DIAGONAL_LINES))

# ─── Button class ─────────────────────────────────────────────────────────────
class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self, surface):
        mx, my = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mx, my)
        color = BTN_HOVER if hovered else BTN_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        pygame.draw.rect(surface, HEADER_COLOR, self.rect, 2, border_radius=6)
        txt = font_btn.render(self.text, True, BTN_TEXT)
        surface.blit(txt, (self.rect.centerx - txt.get_width()//2,
                           self.rect.centery - txt.get_height()//2))

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and
                self.rect.collidepoint(event.pos))

# ─── Load or draw piece images ────────────────────────────────────────────────
def make_tiger_surface(size):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    r = size // 2
    pygame.draw.circle(surf, (200, 40, 40), (r, r), r-2)
    pygame.draw.circle(surf, (240, 80, 80), (r, r), r-6)
    # Stripes
    for i in range(3):
        x = r - 8 + i * 8
        pygame.draw.line(surf, (140, 20, 20), (x, r-12), (x+4, r+12), 2)
    # Eyes
    pygame.draw.circle(surf, (255, 220, 0), (r-7, r-5), 4)
    pygame.draw.circle(surf, (255, 220, 0), (r+7, r-5), 4)
    pygame.draw.circle(surf, (0, 0, 0), (r-7, r-5), 2)
    pygame.draw.circle(surf, (0, 0, 0), (r+7, r-5), 2)
    # Outline
    pygame.draw.circle(surf, (100, 10, 10), (r, r), r-2, 2)
    return surf

def make_goat_surface(size):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    r = size // 2
    pygame.draw.circle(surf, (40, 140, 40), (r, r), r-2)
    pygame.draw.circle(surf, (80, 180, 80), (r, r), r-6)
    # Horns
    pygame.draw.line(surf, (20, 90, 20), (r-6, r-r+6), (r-10, r-r), 3)
    pygame.draw.line(surf, (20, 90, 20), (r+6, r-r+6), (r+10, r-r), 3)
    # Eyes
    pygame.draw.circle(surf, (255, 255, 255), (r-6, r-4), 4)
    pygame.draw.circle(surf, (255, 255, 255), (r+6, r-4), 4)
    pygame.draw.circle(surf, (0, 0, 0), (r-6, r-4), 2)
    pygame.draw.circle(surf, (0, 0, 0), (r+6, r-4), 2)
    # Beard
    pygame.draw.line(surf, (20, 90, 20), (r, r+8), (r, r+14), 3)
    # Outline
    pygame.draw.circle(surf, (10, 80, 10), (r, r), r-2, 2)
    return surf

TIGER_SURF = make_tiger_surface(44)
GOAT_SURF  = make_goat_surface(40)

# ─── Draw board ───────────────────────────────────────────────────────────────
def draw_board():
    # Background
    SCREEN.fill(BG_COLOR)

    # Board background rectangle
    board_rect = pygame.Rect(MARGIN - 30, MARGIN - 30,
                             CELL*4 + 60, CELL*4 + 60)
    pygame.draw.rect(SCREEN, BOARD_COLOR, board_rect, border_radius=8)
    pygame.draw.rect(SCREEN, LINE_COLOR, board_rect, 3, border_radius=8)

    # Orthogonal grid lines
    for i in range(BOARD_SIZE):
        # Horizontal
        pygame.draw.line(SCREEN, LINE_COLOR,
                         grid_to_pixel(i, 0), grid_to_pixel(i, 4), 2)
        # Vertical
        pygame.draw.line(SCREEN, LINE_COLOR,
                         grid_to_pixel(0, i), grid_to_pixel(4, i), 2)

    # Diagonal lines (authentic Bagh-Chaal board pattern)
    for (r1,c1),(r2,c2) in DIAGONAL_LINES:
        pygame.draw.line(SCREEN, LINE_COLOR,
                         grid_to_pixel(r1, c1), grid_to_pixel(r2, c2), 2)

    # Intersection dots
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            x, y = grid_to_pixel(r, c)
            pygame.draw.circle(SCREEN, DOT_COLOR, (x, y), 4)

def draw_valid_moves(valid_moves):
    for r, c in valid_moves:
        x, y = grid_to_pixel(r, c)
        surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(surf, (100, 230, 100, 140), (15, 15), 13)
        SCREEN.blit(surf, (x - 15, y - 15))

def draw_pieces(game, selected):
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            piece = game.board[r][c]
            if piece is None:
                continue
            x, y = grid_to_pixel(r, c)

            if selected == (r, c):
                pygame.draw.circle(SCREEN, SELECT_COLOR, (x, y), 26, 4)

            if piece == "tiger":
                SCREEN.blit(TIGER_SURF, (x - 22, y - 22))
            elif piece == "goat":
                SCREEN.blit(GOAT_SURF, (x - 20, y - 20))

def draw_ui(game, mode, human_role, status_msg, back_btn, restart_btn):
    # Top header
    title_surf = font_large.render("BAGH-CHAAL  |  बाघ-चाल", True, HEADER_COLOR)
    SCREEN.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, 14))

    # Bottom panel
    panel_y = MARGIN + CELL * 4 + 50
    pygame.draw.rect(SCREEN, (55, 30, 15), (0, panel_y, WIDTH, HEIGHT - panel_y))
    pygame.draw.line(SCREEN, HEADER_COLOR, (0, panel_y), (WIDTH, panel_y), 2)

    # Status message
    status_surf = font_medium.render(status_msg, True, TEXT_COLOR)
    SCREEN.blit(status_surf, (WIDTH//2 - status_surf.get_width()//2, panel_y + 10))

    # Goats info
    placed = 20 - game.goats_to_place
    captured = game.goats_captured
    info1 = f"Goats placed: {placed}/20    Goats captured: {captured}/5"
    info_surf = font_small.render(info1, True, CAPTURE_COLOR)
    SCREEN.blit(info_surf, (WIDTH//2 - info_surf.get_width()//2, panel_y + 35))

    # Mode info
    mode_str = f"Mode: {'Two Player' if mode == 'two_player' else 'vs Computer'}   |   Role: {human_role}"
    mode_surf = font_small.render(mode_str, True, (160, 120, 70))
    SCREEN.blit(mode_surf, (WIDTH//2 - mode_surf.get_width()//2, panel_y + 56))

    # Legend
    pygame.draw.circle(SCREEN, (200, 40, 40), (28, panel_y + 14), 7)
    SCREEN.blit(font_small.render("Tiger", True, TEXT_COLOR), (40, panel_y + 8))
    pygame.draw.circle(SCREEN, (40, 140, 40), (95, panel_y + 14), 7)
    SCREEN.blit(font_small.render("Goat", True, TEXT_COLOR), (107, panel_y + 8))

    # Buttons
    back_btn.draw(SCREEN)
    restart_btn.draw(SCREEN)

def draw_winner(winner):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    SCREEN.blit(overlay, (0, 0))

    if winner == "tiger":
        msg1 = "🐯  TIGERS WIN!"
        msg2 = "5 goats have been captured!"
        color = (240, 80, 80)
    else:
        msg1 = "🐐  GOATS WIN!"
        msg2 = "All tigers are trapped!"
        color = (80, 200, 80)

    win_font = pygame.font.SysFont("Georgia", 36, bold=True)
    sub_font = pygame.font.SysFont("Georgia", 20)
    info_font = pygame.font.SysFont("Arial", 15)

    s1 = win_font.render(msg1, True, color)
    s2 = sub_font.render(msg2, True, TEXT_COLOR)
    s3 = info_font.render("Press R to Restart  |  Click Back for Menu  |  Q to Quit", True, (180, 150, 100))

    SCREEN.blit(s1, (WIDTH//2 - s1.get_width()//2, HEIGHT//2 - 70))
    SCREEN.blit(s2, (WIDTH//2 - s2.get_width()//2, HEIGHT//2 - 20))
    SCREEN.blit(s3, (WIDTH//2 - s3.get_width()//2, HEIGHT//2 + 30))


# ─── Go back to menu ──────────────────────────────────────────────────────────
def go_to_menu():
    pygame.quit()
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main_page.py")
    subprocess.Popen([sys.executable, script_path])
    sys.exit()


# ─── Main game loop ───────────────────────────────────────────────────────────
def run_game(mode, human_role):
    game = GameLogic()
    ai = AIPlayer(depth=3)

    selected = None
    valid_moves = []
    ai_wait_frames = 0

    human_role_lower = human_role.lower()
    computer_role = "tiger" if human_role_lower == "goat" else "goat"

    # Buttons in the bottom panel
    panel_y = MARGIN + CELL * 4 + 50
    back_btn    = Button(20,  panel_y + 82, 120, 34, "⬅  Back")
    restart_btn = Button(155, panel_y + 82, 130, 34, "↺  Restart")

    def get_status():
        if game.is_game_over():
            return ""
        turn = game.turn
        if mode == "two_player":
            base = "🐯 Tiger's turn" if turn == "tiger" else "🐐 Goat's turn"
            if turn == "goat" and game.goats_to_place > 0:
                base += f"  —  Place a goat ({game.goats_to_place} left)"
            return base
        else:
            if turn == human_role_lower:
                if turn == "goat" and game.goats_to_place > 0:
                    return f"Your turn 🐐  —  Click empty square to place goat ({game.goats_to_place} left)"
                return f"Your turn {'🐯' if turn == 'tiger' else '🐐'}  —  Click a piece to select"
            else:
                return "Computer is thinking..."

    clock = pygame.time.Clock()

    while True:
        clock.tick(30)
        status_msg = get_status()

        # Draw everything first
        draw_board()
        if valid_moves:
            draw_valid_moves(valid_moves)
        draw_pieces(game, selected)
        draw_ui(game, mode, human_role, status_msg, back_btn, restart_btn)
        if game.is_game_over():
            draw_winner(game.winner)
        pygame.display.flip()

        # AI turn — wait 18 frames (~0.6s) so "thinking..." message renders first
        if not game.is_game_over() and mode == "computer" and game.turn == computer_role:
            if ai_wait_frames < 18:
                ai_wait_frames += 1
            else:
                move = ai.get_best_move(game)
                if move:
                    from_pos, to_pos = move
                    if to_pos is None:
                        game.place_goat(*from_pos)
                    else:
                        game.move_piece(from_pos, to_pos)
                selected = None
                valid_moves = []
                ai_wait_frames = 0

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r:
                    run_game(mode, human_role)
                    return

            if back_btn.is_clicked(event):
                go_to_menu()

            if restart_btn.is_clicked(event):
                run_game(mode, human_role)
                return

            if event.type == pygame.MOUSEBUTTONDOWN and not game.is_game_over():
                px, py = event.pos
                r, c = pixel_to_grid(px, py)

                if not is_valid_grid(r, c):
                    continue

                is_human_turn = (mode == "two_player" or game.turn == human_role_lower)
                if not is_human_turn:
                    continue

                current_turn = game.turn

                # Goat placement phase
                if current_turn == "goat" and game.goats_to_place > 0:
                    if mode == "two_player" or human_role_lower == "goat":
                        game.place_goat(r, c)
                        selected = None
                        valid_moves = []

                # Movement phase
                else:
                    if selected:
                        if (r, c) in valid_moves:
                            game.move_piece(selected, (r, c))
                            selected = None
                            valid_moves = []
                        elif game.board[r][c] == current_turn:
                            selected = (r, c)
                            valid_moves = game.get_valid_moves(r, c)
                        else:
                            selected = None
                            valid_moves = []
                    else:
                        if game.board[r][c] == current_turn:
                            selected = (r, c)
                            valid_moves = game.get_valid_moves(r, c)


# ─── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Called from role_select.py: python pygame_game.py <mode> <player_role>
    if len(sys.argv) >= 3:
        mode = sys.argv[1]
        human_role = sys.argv[2]
    else:
        mode = "two_player"
        human_role = "Tiger"

    run_game(mode, human_role)