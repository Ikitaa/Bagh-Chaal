import pygame
import sys
import os
import subprocess
import numpy as np
from game_logic import GameLogic
from ai_logic import AIPlayer
import sys as _sys
import os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    from db_manager import save_game_result
    import login_register as _lr
except ImportError:
    save_game_result = None
    _lr = None

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init(44100, -16, 2, 512)

# ─── Auto-fit window to screen ───────────────────────────────────────────────
_info        = pygame.display.Info()
BOARD_SIZE   = 5
PANEL_HEIGHT = 180                                   # fixed panel height
# Window must fit within screen minus taskbar(~48px) + title bar(~32px)
_max_total   = _info.current_h - 82
_board_px    = min(int(_info.current_w * 0.88), _max_total - PANEL_HEIGHT)
_board_px    = max(400, _board_px)
WIDTH        = _board_px
HEIGHT       = _board_px + PANEL_HEIGHT
CELL         = (_board_px - _board_px // 5) // (BOARD_SIZE - 1)
MARGIN       = (WIDTH - CELL * (BOARD_SIZE - 1)) // 2
_usable      = _board_px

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
PAUSE_BG      = (20, 10, 5, 210)
PAUSE_BOX     = (60, 35, 15)
PAUSE_BORDER  = (200, 165, 80)
CONTINUE_CLR  = (30, 110, 50)
CONTINUE_HOV  = (40, 150, 70)
RESTART_CLR   = (110, 80, 20)
RESTART_HOV   = (150, 110, 30)
EXIT_CLR      = (130, 30, 30)
EXIT_HOV      = (170, 50, 50)

# ─── Fonts ───────────────────────────────────────────────────────────────────
_fs         = max(12, WIDTH // 34)
font_large  = pygame.font.SysFont("Georgia", int(_fs * 1.4), bold=True)
font_medium = pygame.font.SysFont("Georgia", int(_fs * 1.0))
font_small  = pygame.font.SysFont("Arial",   int(_fs * 1.0))
font_btn    = pygame.font.SysFont("Georgia", int(_fs * 0.9),  bold=True)
font_pause  = pygame.font.SysFont("Georgia", int(_fs * 1.8),  bold=True)
font_pbtn   = pygame.font.SysFont("Georgia", int(_fs * 1.0),  bold=True)

# ─── Sound ───────────────────────────────────────────────────────────────────
SAMPLE_RATE = 44100

def to_stereo(wave):
    return np.column_stack((wave, wave))

def make_sound(freq, duration, shape="sine", volume=0.4, fade=True):
    frames = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, frames, endpoint=False)
    if shape == "sine":
        wave = np.sin(2 * np.pi * freq * t)
    elif shape == "square":
        wave = np.sign(np.sin(2 * np.pi * freq * t))
    elif shape == "tri":
        wave = 2 * np.abs(2 * (t * freq - np.floor(t * freq + 0.5))) - 1
    else:
        wave = np.sin(2 * np.pi * freq * t)
    if fade:
        fl = min(int(SAMPLE_RATE * 0.05), frames)
        wave[:fl]  *= np.linspace(0, 1, fl)
        wave[-fl:] *= np.linspace(1, 0, fl)
    return pygame.sndarray.make_sound(to_stereo((wave * volume * 32767).astype(np.int16)))

def make_chord(freqs, duration, volume=0.3):
    frames = int(SAMPLE_RATE * duration)
    t      = np.linspace(0, duration, frames, endpoint=False)
    wave   = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    fl     = min(int(SAMPLE_RATE * 0.08), frames)
    wave[:fl]  *= np.linspace(0, 1, fl)
    wave[-fl:] *= np.linspace(1, 0, fl)
    return pygame.sndarray.make_sound(to_stereo((wave * volume * 32767).astype(np.int16)))

def make_fanfare(notes, vol=0.4):
    frames = int(SAMPLE_RATE * 0.9)
    t      = np.linspace(0, 0.9, frames, endpoint=False)
    wave   = np.zeros(frames)
    seg    = frames // len(notes)
    for i, freq in enumerate(notes):
        s, e   = i * seg, (i + 1) * seg
        chunk  = np.sin(2 * np.pi * freq * t[s:e])
        fl     = min(int(SAMPLE_RATE * 0.02), e - s)
        chunk[-fl:] *= np.linspace(1, 0, fl)
        wave[s:e]   += chunk
    return pygame.sndarray.make_sound(to_stereo((wave / 2 * vol * 32767).astype(np.int16)))

SND_PLACE   = make_sound(440, 0.08, shape="sine",   volume=0.35)
SND_MOVE    = make_sound(330, 0.07, shape="tri",    volume=0.30)
SND_SELECT  = make_sound(550, 0.05, shape="sine",   volume=0.20)
SND_CAPTURE = make_chord([180, 220, 260], 0.25,     volume=0.50)
SND_INVALID = make_sound(150, 0.10, shape="square", volume=0.20)
SND_PAUSE   = make_sound(300, 0.06, shape="sine",   volume=0.15)
SND_WIN     = make_fanfare([261, 329, 392, 523])
SND_LOSE    = make_fanfare([392, 329, 261, 196])

_win_sound_played = False

def play(sound):
    try: sound.play()
    except: pass

# ─── Piece drawing ────────────────────────────────────────────────────────────
PIECE_R = max(6, int(CELL * 0.18))

def make_tiger_surface():
    size = PIECE_R * 2 + 4
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx = cy = size // 2
    pygame.draw.circle(surf, (200, 40,  40),  (cx, cy), PIECE_R)
    pygame.draw.circle(surf, (240, 90,  90),  (cx, cy), int(PIECE_R * 0.70))
    for dx in [-int(PIECE_R*0.30), 0, int(PIECE_R*0.30)]:
        pygame.draw.line(surf, (140, 15, 15),
                         (cx+dx, cy - int(PIECE_R*0.55)),
                         (cx+dx + int(PIECE_R*0.15), cy + int(PIECE_R*0.55)), 2)
    eo = int(PIECE_R * 0.32)
    pygame.draw.circle(surf, (255, 220, 0), (cx - eo, cy - int(PIECE_R*0.20)), max(2, PIECE_R//6))
    pygame.draw.circle(surf, (255, 220, 0), (cx + eo, cy - int(PIECE_R*0.20)), max(2, PIECE_R//6))
    pygame.draw.circle(surf, (0, 0, 0),     (cx - eo, cy - int(PIECE_R*0.20)), max(1, PIECE_R//12))
    pygame.draw.circle(surf, (0, 0, 0),     (cx + eo, cy - int(PIECE_R*0.20)), max(1, PIECE_R//12))
    pygame.draw.circle(surf, (100, 10, 10), (cx, cy), PIECE_R, 2)
    return surf

def make_goat_surface():
    size = PIECE_R * 2 + 4
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx = cy = size // 2
    pygame.draw.circle(surf, (30,  130, 30),  (cx, cy), PIECE_R)
    pygame.draw.circle(surf, (70,  180, 70),  (cx, cy), int(PIECE_R * 0.70))
    ho = int(PIECE_R * 0.28)
    pygame.draw.line(surf, (15, 80, 15),
                     (cx - ho, cy - int(PIECE_R*0.45)),
                     (cx - ho - int(PIECE_R*0.20), cy - int(PIECE_R*0.80)), 2)
    pygame.draw.line(surf, (15, 80, 15),
                     (cx + ho, cy - int(PIECE_R*0.45)),
                     (cx + ho + int(PIECE_R*0.20), cy - int(PIECE_R*0.80)), 2)
    eo = int(PIECE_R * 0.30)
    pygame.draw.circle(surf, (255, 255, 255), (cx - eo, cy - int(PIECE_R*0.15)), max(2, PIECE_R//6))
    pygame.draw.circle(surf, (255, 255, 255), (cx + eo, cy - int(PIECE_R*0.15)), max(2, PIECE_R//6))
    pygame.draw.circle(surf, (0,   0,   0),   (cx - eo, cy - int(PIECE_R*0.15)), max(1, PIECE_R//12))
    pygame.draw.circle(surf, (0,   0,   0),   (cx + eo, cy - int(PIECE_R*0.15)), max(1, PIECE_R//12))
    pygame.draw.line(surf, (15, 80, 15),
                     (cx, cy + int(PIECE_R*0.45)),
                     (cx, cy + int(PIECE_R*0.75)), 2)
    pygame.draw.circle(surf, (10, 80, 10), (cx, cy), PIECE_R, 2)
    return surf

TIGER_SURF = make_tiger_surface()
GOAT_SURF  = make_goat_surface()

# ─── Helpers ─────────────────────────────────────────────────────────────────
def grid_to_pixel(r, c):
    return MARGIN + c * CELL, MARGIN + r * CELL

def pixel_to_grid(px, py):
    return round((py - MARGIN) / CELL), round((px - MARGIN) / CELL)

def is_valid_grid(r, c):
    return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE

# ─── Board diagonal lines ─────────────────────────────────────────────────────
DIAGONAL_LINES = list(set(tuple(sorted([a,b])) for a,b in [
    ((0,0),(2,2)), ((0,4),(2,2)), ((4,0),(2,2)), ((4,4),(2,2)),
    ((0,0),(4,4)), ((0,4),(4,0)),
    ((0,2),(2,0)), ((0,2),(2,4)), ((4,2),(2,0)), ((4,2),(2,4)),
    ((2,0),(4,2)), ((2,4),(4,2)),
]))

# ─── Button ───────────────────────────────────────────────────────────────────
class Button:
    def __init__(self, x, y, w, h, text, bg=None, hover=None):
        self.rect  = pygame.Rect(x, y, w, h)
        self.text  = text
        self.bg    = bg    or BTN_COLOR
        self.hover = hover or BTN_HOVER

    def draw(self, surface, font=None):
        f = font or font_btn
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(surface, self.hover if hovered else self.bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, PAUSE_BORDER, self.rect, 2, border_radius=8)
        txt = f.render(self.text, True, BTN_TEXT)
        surface.blit(txt, (self.rect.centerx - txt.get_width()//2,
                           self.rect.centery - txt.get_height()//2))

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos)


# ─── Menu popup (Continue / Restart / Exit) ───────────────────────────────────
def draw_menu_popup(cont_btn, prst_btn, exit_btn):
    """
    Draws a centred popup with three action buttons.
    The semi-transparent overlay dims the whole screen.
    """
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(PAUSE_BG)
    SCREEN.blit(overlay, (0, 0))

    bw = max(320, int(WIDTH * 0.46))
    bh = max(290, int(HEIGHT * 0.37))
    bx = WIDTH  // 2 - bw // 2
    by = HEIGHT // 2 - bh // 2

    pygame.draw.rect(SCREEN, PAUSE_BOX,    (bx, by, bw, bh), border_radius=16)
    pygame.draw.rect(SCREEN, PAUSE_BORDER, (bx, by, bw, bh), 3,  border_radius=16)

    title = font_pause.render("☰  MENU", True, HEADER_COLOR)
    SCREEN.blit(title, (WIDTH//2 - title.get_width()//2, by + int(bh * 0.07)))
    pygame.draw.line(SCREEN, PAUSE_BORDER,
                     (bx + 20, by + int(bh * 0.27)),
                     (bx + bw - 20, by + int(bh * 0.27)), 1)

    cont_btn.draw(SCREEN, font_pbtn)
    prst_btn.draw(SCREEN, font_pbtn)
    exit_btn.draw(SCREEN, font_pbtn)


# ─── Draw functions ───────────────────────────────────────────────────────────
def draw_board():
    SCREEN.fill(BG_COLOR)
    pad = int(CELL * 0.40)
    board_rect = pygame.Rect(MARGIN - pad, MARGIN - pad,
                             CELL * 4 + pad * 2, CELL * 4 + pad * 2)
    pygame.draw.rect(SCREEN, BOARD_COLOR, board_rect, border_radius=10)
    pygame.draw.rect(SCREEN, LINE_COLOR,  board_rect, 3,  border_radius=10)
    for i in range(BOARD_SIZE):
        pygame.draw.line(SCREEN, LINE_COLOR, grid_to_pixel(i,0), grid_to_pixel(i,4), 2)
        pygame.draw.line(SCREEN, LINE_COLOR, grid_to_pixel(0,i), grid_to_pixel(4,i), 2)
    for (r1,c1),(r2,c2) in DIAGONAL_LINES:
        pygame.draw.line(SCREEN, LINE_COLOR, grid_to_pixel(r1,c1), grid_to_pixel(r2,c2), 2)
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            x, y = grid_to_pixel(r, c)
            pygame.draw.circle(SCREEN, DOT_COLOR, (x, y), max(3, CELL//25))

def draw_valid_moves(valid_moves):
    for r, c in valid_moves:
        x, y = grid_to_pixel(r, c)
        rad  = max(8, int(CELL * 0.22))
        surf = pygame.Surface((rad*2, rad*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (100, 230, 100, 150), (rad, rad), rad)
        SCREEN.blit(surf, (x - rad, y - rad))

def draw_pieces(game, selected):
    half = TIGER_SURF.get_width() // 2
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            piece = game.board[r][c]
            if piece is None: continue
            x, y = grid_to_pixel(r, c)
            if selected == (r, c):
                pygame.draw.circle(SCREEN, SELECT_COLOR, (x, y), PIECE_R + 6, 3)
            if piece == "tiger":
                SCREEN.blit(TIGER_SURF, (x - half, y - half))
            elif piece == "goat":
                gh = GOAT_SURF.get_width() // 2
                SCREEN.blit(GOAT_SURF, (x - gh, y - gh))

def draw_ui(game, mode, human_role, status_msg, menu_btn, restart_btn):
    panel_y = MARGIN + CELL * 4 + int(CELL * 0.45)
    pygame.draw.rect(SCREEN, (55, 30, 15), (0, panel_y, WIDTH, HEIGHT - panel_y))
    pygame.draw.line(SCREEN, HEADER_COLOR, (0, panel_y), (WIDTH, panel_y), 2)

    status_surf = font_medium.render(status_msg, True, TEXT_COLOR)
    SCREEN.blit(status_surf, (WIDTH//2 - status_surf.get_width()//2, panel_y + 10))

    placed = 20 - game.goats_to_place
    info   = f"Goats placed: {placed}/20     Goats captured: {game.goats_captured}/5"
    SCREEN.blit(font_medium.render(info, True, CAPTURE_COLOR),
                (WIDTH//2 - font_medium.size(info)[0]//2, panel_y + 44))

    mode_str = f"Mode: {'Two Player' if mode == 'two_player' else 'vs Computer'}   |   Role: {human_role}"
    SCREEN.blit(font_medium.render(mode_str, True, (180, 140, 80)),
                (WIDTH//2 - font_medium.size(mode_str)[0]//2, panel_y + 74))

    dot_r = max(6, WIDTH // 90)
    lx, ly = dot_r + 8, panel_y + 14
    pygame.draw.circle(SCREEN, (200, 40, 40), (lx, ly), dot_r)
    SCREEN.blit(font_medium.render("Bagh (Tiger)", True, TEXT_COLOR), (lx + dot_r + 6, ly - dot_r))
    pygame.draw.circle(SCREEN, (40, 140, 40),  (lx, ly + dot_r * 3), dot_r)
    SCREEN.blit(font_medium.render("Bakhra (Goat)", True, TEXT_COLOR),(lx + dot_r + 6, ly + dot_r * 2))



    menu_btn.draw(SCREEN)
    restart_btn.draw(SCREEN)

def draw_winner(winner):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 165))
    SCREEN.blit(overlay, (0, 0))
    if winner == "tiger":
        msg1, msg2, color = "TIGERS WIN!", "5 goats have been captured!", (240, 80, 80)
    else:
        msg1, msg2, color = "GOATS WIN!", "All tigers are trapped!", (80, 200, 80)
    wf = pygame.font.SysFont("Georgia", max(28, WIDTH//18), bold=True)
    sf = pygame.font.SysFont("Georgia", max(16, WIDTH//34))
    hf = pygame.font.SysFont("Arial",   max(13, WIDTH//46))
    s1 = wf.render(msg1, True, color)
    s2 = sf.render(msg2, True, TEXT_COLOR)
    s3 = hf.render("R = Restart   |   Menu button = Options   |   Q = Quit", True, (180,150,100))
    SCREEN.blit(s1, (WIDTH//2 - s1.get_width()//2, HEIGHT//2 - 80))
    SCREEN.blit(s2, (WIDTH//2 - s2.get_width()//2, HEIGHT//2 - 30))
    SCREEN.blit(s3, (WIDTH//2 - s3.get_width()//2, HEIGHT//2 + 20))

# ─── Go to main menu ──────────────────────────────────────────────────────────
def go_to_menu():
    pygame.quit()
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main_page.py")
    subprocess.Popen([sys.executable, script_path])
    sys.exit()

# ─── Main game loop ───────────────────────────────────────────────────────────
def run_game(mode, human_role, current_user=None):
    global _win_sound_played
    _win_sound_played = False

    game = GameLogic()
    ai   = AIPlayer(depth=3)

    selected       = None
    valid_moves    = []
    ai_wait_frames = 0
    menu_open      = False          # ← replaces `paused`

    human_role_lower = human_role.lower()
    computer_role    = "tiger" if human_role_lower == "goat" else "goat"

    # ── Bottom bar buttons ────────────────────────────────────────────────────
    panel_y  = MARGIN + CELL * 4 + int(CELL * 0.45)
    _bh      = max(32, int(PANEL_HEIGHT * 0.22))
    _bw      = max(120, int(WIDTH * 0.18))
    # Anchor to bottom of window — always visible regardless of panel size
    _by      = HEIGHT - _bh - 12

    # "☰ Menu" button — opens the popup
    menu_btn    = Button(int(WIDTH*0.03),         _by, _bw,     _bh, "☰  Menu")
    restart_btn = Button(int(WIDTH*0.03)+_bw+12,  _by, _bw+20, _bh, "↺  Restart")

    # ── Popup buttons (Continue / Restart / Exit) ─────────────────────────────
    _pbw     = max(240, int(WIDTH * 0.38))
    _pbh     = max(44,  int(HEIGHT * 0.060))
    _pbx     = WIDTH  // 2 - _pbw // 2
    _box_h   = max(290, int(HEIGHT * 0.37))
    _box_top = HEIGHT // 2 - _box_h // 2
    _spacing = _pbh + max(10, int(_box_h * 0.07))
    _btn_top = _box_top + int(_box_h * 0.30)

    cont_btn = Button(_pbx, _btn_top,                _pbw, _pbh, "▶   Continue",     CONTINUE_CLR, CONTINUE_HOV)
    prst_btn = Button(_pbx, _btn_top + _spacing,     _pbw, _pbh, "↺   Restart Game", RESTART_CLR,  RESTART_HOV)
    exit_btn = Button(_pbx, _btn_top + _spacing * 2, _pbw, _pbh, "✕   Exit to Menu", EXIT_CLR,     EXIT_HOV)

    def get_status():
        if game.is_game_over(): return ""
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
            return "Computer is thinking..."

    clock = pygame.time.Clock()

    while True:
        clock.tick(30)

        draw_board()
        if valid_moves and not menu_open:
            draw_valid_moves(valid_moves)
        draw_pieces(game, selected if not menu_open else None)
        draw_ui(game, mode, human_role, get_status(), menu_btn, restart_btn)

        if game.is_game_over():
            draw_winner(game.winner)
            if not _win_sound_played:
                _win_sound_played = True
                if mode == "two_player":
                    play(SND_WIN)
                else:
                    play(SND_WIN if game.winner == human_role_lower else SND_LOSE)
                # ── Save result to database ───────────────────────────────
                try:
                    if current_user and save_game_result:
                        if mode == "two_player":
                            result = "win" if game.winner == "tiger" else "loss"
                            save_game_result(current_user, result, human_role_lower, mode, game.goats_captured)
                        else:
                            result = "win" if game.winner == human_role_lower else "loss"
                            save_game_result(current_user, result, human_role_lower, mode, game.goats_captured)
                        print(f"[DB] Saved: {current_user} {result} as {human_role_lower}")
                except Exception as _e:
                    print(f"[Save Error] {_e}")

        # Draw menu popup on top of everything
        if menu_open:
            draw_menu_popup(cont_btn, prst_btn, exit_btn)

        pygame.display.flip()

        # ── AI turn ───────────────────────────────────────────────────────────
        if not menu_open and not game.is_game_over() and mode == "computer" and game.turn == computer_role:
            if ai_wait_frames < 18:
                ai_wait_frames += 1
            else:
                cap_before = game.goats_captured
                move = ai.get_best_move(game)
                if move:
                    from_pos, to_pos = move
                    if to_pos is None:
                        game.place_goat(*from_pos)
                        play(SND_PLACE)
                    else:
                        game.move_piece(from_pos, to_pos)
                        play(SND_CAPTURE if game.goats_captured > cap_before else SND_MOVE)
                selected = None
                valid_moves = []
                ai_wait_frames = 0

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit(); sys.exit()
                if event.key == pygame.K_r and not menu_open:
                    run_game(mode, human_role, current_user); return
                if event.key == pygame.K_ESCAPE:
                    menu_open = not menu_open
                    play(SND_PAUSE)

            # ── Menu popup interactions ───────────────────────────────────────
            if menu_open:
                if cont_btn.is_clicked(event):
                    menu_open = False
                    play(SND_PAUSE)
                elif prst_btn.is_clicked(event):
                    run_game(mode, human_role, current_user); return
                elif exit_btn.is_clicked(event):
                    go_to_menu()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Click outside the popup box closes it
                    _bw2 = max(320, int(WIDTH * 0.46))
                    _bh2 = max(290, int(HEIGHT * 0.37))
                    if not pygame.Rect(WIDTH//2 - _bw2//2, HEIGHT//2 - _bh2//2,
                                       _bw2, _bh2).collidepoint(event.pos):
                        menu_open = False
                continue  # skip board clicks while popup is open

            # ── Bottom bar ────────────────────────────────────────────────────
            if menu_btn.is_clicked(event):
                menu_open = True
                play(SND_PAUSE)
                selected = None; valid_moves = []
                continue

            if restart_btn.is_clicked(event):
                run_game(mode, human_role, current_user); return

            # ── Board clicks ──────────────────────────────────────────────────
            if event.type == pygame.MOUSEBUTTONDOWN and not game.is_game_over():
                px, py = event.pos
                r, c   = pixel_to_grid(px, py)
                if not is_valid_grid(r, c): continue

                is_human_turn = (mode == "two_player" or game.turn == human_role_lower)
                if not is_human_turn: continue

                current_turn = game.turn

                if current_turn == "goat" and game.goats_to_place > 0:
                    if mode == "two_player" or human_role_lower == "goat":
                        placed = game.place_goat(r, c)
                        play(SND_PLACE if placed else SND_INVALID)
                        selected = None; valid_moves = []
                else:
                    if selected:
                        if (r, c) in valid_moves:
                            cap_before = game.goats_captured
                            game.move_piece(selected, (r, c))
                            play(SND_CAPTURE if game.goats_captured > cap_before else SND_MOVE)
                            selected = None; valid_moves = []
                        elif game.board[r][c] == current_turn:
                            play(SND_SELECT)
                            selected = (r, c)
                            valid_moves = game.get_valid_moves(r, c)
                        else:
                            play(SND_INVALID)
                            selected = None; valid_moves = []
                    else:
                        if game.board[r][c] == current_turn:
                            play(SND_SELECT)
                            selected = (r, c)
                            valid_moves = game.get_valid_moves(r, c)
                        else:
                            play(SND_INVALID)

# ─── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) >= 3:
        mode, human_role = sys.argv[1], sys.argv[2]
        current_user = sys.argv[3] if len(sys.argv) >= 4 and sys.argv[3] else None
    else:
        mode, human_role, current_user = "two_player", "Tiger", None
    run_game(mode, human_role, current_user)