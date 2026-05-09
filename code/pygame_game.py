import pygame
import sys
import os
import subprocess
import numpy as np
from game_logic import GameLogic
from ai_logic import AIPlayer
from backtracking import find_tiger_win, find_goat_block, find_best_capture

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init(44100, -16, 2, 512)

# ─── Auto-fit window — leave room for Windows taskbar ────────────────────────
_info     = pygame.display.Info()
_scr_w    = _info.current_w
_scr_h    = _info.current_h
_taskbar  = 50

BOARD_SIZE   = 5
WIDTH        = min(700, int(_scr_w * 0.72))
HEIGHT       = min(_scr_h - _taskbar, int((_scr_h - _taskbar) * 0.92))
PANEL_HEIGHT = max(160, int(HEIGHT * 0.22))   # taller panel — more room for buttons
BOARD_PX     = HEIGHT - PANEL_HEIGHT
CELL         = (BOARD_PX - int(BOARD_PX * 0.28)) // (BOARD_SIZE - 1)
MARGIN       = (WIDTH - CELL * (BOARD_SIZE - 1)) // 2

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
HINT_FROM     = (0, 180, 255)
HINT_TO       = (255, 140, 0)

# ─── Fonts ───────────────────────────────────────────────────────────────────
_fs         = max(10, WIDTH // 42)
font_large  = pygame.font.SysFont("Georgia", int(_fs * 1.3), bold=True)
font_medium = pygame.font.SysFont("Georgia", int(_fs * 0.95))
font_small  = pygame.font.SysFont("Arial",   int(_fs * 0.80))
font_btn    = pygame.font.SysFont("Georgia", int(_fs * 0.85), bold=True)
font_pause  = pygame.font.SysFont("Georgia", int(_fs * 1.6),  bold=True)
font_pbtn   = pygame.font.SysFont("Georgia", int(_fs * 0.95), bold=True)

# ─── Sound ───────────────────────────────────────────────────────────────────
SAMPLE_RATE = 44100

def to_stereo(wave):
    return np.column_stack((wave, wave))

def make_sound(freq, duration, shape="sine", volume=0.4, fade=True):
    frames = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, frames, endpoint=False)
    if shape == "sine":     wave = np.sin(2 * np.pi * freq * t)
    elif shape == "square": wave = np.sign(np.sin(2 * np.pi * freq * t))
    elif shape == "tri":    wave = 2 * np.abs(2 * (t * freq - np.floor(t * freq + 0.5))) - 1
    else:                   wave = np.sin(2 * np.pi * freq * t)
    if fade:
        fl = min(int(SAMPLE_RATE * 0.05), frames)
        wave[:fl]  *= np.linspace(0, 1, fl)
        wave[-fl:] *= np.linspace(1, 0, fl)
    return pygame.sndarray.make_sound(to_stereo((wave * volume * 32767).astype(np.int16)))

def make_chord(freqs, duration, volume=0.3):
    frames = int(SAMPLE_RATE * duration)
    t    = np.linspace(0, duration, frames, endpoint=False)
    wave = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    fl   = min(int(SAMPLE_RATE * 0.08), frames)
    wave[:fl]  *= np.linspace(0, 1, fl)
    wave[-fl:] *= np.linspace(1, 0, fl)
    return pygame.sndarray.make_sound(to_stereo((wave * volume * 32767).astype(np.int16)))

def make_fanfare(notes, vol=0.4):
    frames = int(SAMPLE_RATE * 0.9)
    t    = np.linspace(0, 0.9, frames, endpoint=False)
    wave = np.zeros(frames)
    seg  = frames // len(notes)
    for i, freq in enumerate(notes):
        s, e  = i * seg, (i + 1) * seg
        chunk = np.sin(2 * np.pi * freq * t[s:e])
        fl    = min(int(SAMPLE_RATE * 0.02), e - s)
        chunk[-fl:] *= np.linspace(1, 0, fl)
        wave[s:e]   += chunk
    return pygame.sndarray.make_sound(to_stereo((wave / 2 * vol * 32767).astype(np.int16)))

SND_PLACE   = make_sound(440, 0.08, shape="sine",   volume=0.35)
SND_MOVE    = make_sound(330, 0.07, shape="tri",    volume=0.30)
SND_SELECT  = make_sound(550, 0.05, shape="sine",   volume=0.20)
SND_CAPTURE = make_chord([180, 220, 260], 0.25,     volume=0.50)
SND_INVALID = make_sound(150, 0.10, shape="square", volume=0.20)
SND_PAUSE   = make_sound(300, 0.06, shape="sine",   volume=0.15)
SND_HINT    = make_sound(480, 0.10, shape="sine",   volume=0.25)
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
    for ex in [cx - eo, cx + eo]:
        pygame.draw.circle(surf, (255, 220, 0), (ex, cy - int(PIECE_R*0.20)), max(2, PIECE_R//6))
        pygame.draw.circle(surf, (0, 0, 0),     (ex, cy - int(PIECE_R*0.20)), max(1, PIECE_R//12))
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
                     (cx-ho, cy-int(PIECE_R*0.45)),
                     (cx-ho-int(PIECE_R*0.20), cy-int(PIECE_R*0.80)), 2)
    pygame.draw.line(surf, (15, 80, 15),
                     (cx+ho, cy-int(PIECE_R*0.45)),
                     (cx+ho+int(PIECE_R*0.20), cy-int(PIECE_R*0.80)), 2)
    eo = int(PIECE_R * 0.30)
    for ex in [cx - eo, cx + eo]:
        pygame.draw.circle(surf, (255, 255, 255), (ex, cy - int(PIECE_R*0.15)), max(2, PIECE_R//6))
        pygame.draw.circle(surf, (0,   0,   0),   (ex, cy - int(PIECE_R*0.15)), max(1, PIECE_R//12))
    pygame.draw.line(surf, (15, 80, 15),
                     (cx, cy+int(PIECE_R*0.45)),
                     (cx, cy+int(PIECE_R*0.75)), 2)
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
        pygame.draw.rect(surface, self.hover if hovered else self.bg,
                         self.rect, border_radius=8)
        pygame.draw.rect(surface, PAUSE_BORDER, self.rect, 2, border_radius=8)
        txt = f.render(self.text, True, BTN_TEXT)
        surface.blit(txt, (self.rect.centerx - txt.get_width()//2,
                           self.rect.centery - txt.get_height()//2))

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos)

# ─── Pause menu ───────────────────────────────────────────────────────────────
def draw_pause_menu(cont_btn, prst_btn, exit_btn):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(PAUSE_BG)
    SCREEN.blit(overlay, (0, 0))

    bw = min(320, int(WIDTH * 0.52))
    bh = min(280, int(HEIGHT * 0.48))
    bx = WIDTH  // 2 - bw // 2
    by = HEIGHT // 2 - bh // 2

    pygame.draw.rect(SCREEN, PAUSE_BOX,    (bx, by, bw, bh), border_radius=14)
    pygame.draw.rect(SCREEN, PAUSE_BORDER, (bx, by, bw, bh), 3, border_radius=14)

    title = font_pause.render("PAUSED", True, HEADER_COLOR)
    SCREEN.blit(title, (WIDTH//2 - title.get_width()//2, by + int(bh * 0.06)))

    pygame.draw.line(SCREEN, PAUSE_BORDER,
                     (bx + 20, by + int(bh * 0.30)),
                     (bx + bw - 20, by + int(bh * 0.30)), 1)

    cont_btn.draw(SCREEN, font_pbtn)
    prst_btn.draw(SCREEN, font_pbtn)
    exit_btn.draw(SCREEN, font_pbtn)

# ─── Draw board ───────────────────────────────────────────────────────────────
def draw_board():
    SCREEN.fill(BG_COLOR)
    pad = int(CELL * 0.35)
    board_rect = pygame.Rect(MARGIN-pad, MARGIN-pad, CELL*4+pad*2, CELL*4+pad*2)
    pygame.draw.rect(SCREEN, BOARD_COLOR, board_rect, border_radius=10)
    pygame.draw.rect(SCREEN, LINE_COLOR,  board_rect, 3, border_radius=10)
    for i in range(BOARD_SIZE):
        pygame.draw.line(SCREEN, LINE_COLOR, grid_to_pixel(i,0), grid_to_pixel(i,4), 2)
        pygame.draw.line(SCREEN, LINE_COLOR, grid_to_pixel(0,i), grid_to_pixel(4,i), 2)
    for (r1,c1),(r2,c2) in DIAGONAL_LINES:
        pygame.draw.line(SCREEN, LINE_COLOR, grid_to_pixel(r1,c1), grid_to_pixel(r2,c2), 2)
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            x, y = grid_to_pixel(r, c)
            pygame.draw.circle(SCREEN, DOT_COLOR, (x, y), max(3, CELL//25))

# ─── Draw valid moves ─────────────────────────────────────────────────────────
def draw_valid_moves(valid_moves):
    for r, c in valid_moves:
        x, y = grid_to_pixel(r, c)
        rad  = max(8, int(CELL * 0.20))
        surf = pygame.Surface((rad*2, rad*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (100, 230, 100, 150), (rad, rad), rad)
        SCREEN.blit(surf, (x-rad, y-rad))

# ─── Draw hint ────────────────────────────────────────────────────────────────
def draw_hint(hint_from, hint_to):
    """Blue ring = piece to move. Orange ring = where to move it."""
    if hint_from:
        x, y = grid_to_pixel(*hint_from)
        pygame.draw.circle(SCREEN, HINT_FROM,       (x, y), PIECE_R + 10, 3)
        pygame.draw.circle(SCREEN, (180, 230, 255), (x, y), PIECE_R + 6,  1)
        lbl = font_small.render("Move this", True, HINT_FROM)
        SCREEN.blit(lbl, (x - lbl.get_width()//2, y - PIECE_R - 24))

    if hint_to:
        x, y = grid_to_pixel(*hint_to)
        pygame.draw.circle(SCREEN, HINT_TO,         (x, y), PIECE_R + 10, 3)
        pygame.draw.circle(SCREEN, (255, 200, 100), (x, y), PIECE_R + 6,  1)
        lbl = font_small.render("Go here", True, HINT_TO)
        SCREEN.blit(lbl, (x - lbl.get_width()//2, y - PIECE_R - 24))
    elif hint_from and hint_to is None:
        # Placement hint — only destination shown as orange dot
        pass

# ─── Draw pieces ─────────────────────────────────────────────────────────────
def draw_pieces(game, selected):
    half = TIGER_SURF.get_width() // 2
    gh   = GOAT_SURF.get_width()  // 2
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            piece = game.board[r][c]
            if piece is None: continue
            x, y = grid_to_pixel(r, c)
            if selected == (r, c):
                pygame.draw.circle(SCREEN, SELECT_COLOR, (x, y), PIECE_R + 6, 3)
            if piece == "tiger":
                SCREEN.blit(TIGER_SURF, (x-half, y-half))
            elif piece == "goat":
                SCREEN.blit(GOAT_SURF,  (x-gh,   y-gh))

# ─── Draw UI panel ────────────────────────────────────────────────────────────
def draw_ui(game, mode, human_role, status_msg, menu_btn, restart_btn, hint_btn, diff_label="Medium 🟡", current_user=None):
    title_surf = font_large.render("BAGH-CHAAL  |  बाघ-चाल", True, HEADER_COLOR)
    SCREEN.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, 8))

    panel_y = MARGIN + CELL * 4 + int(CELL * 0.38)
    pygame.draw.rect(SCREEN, (55, 30, 15), (0, panel_y, WIDTH, HEIGHT - panel_y))
    pygame.draw.line(SCREEN, HEADER_COLOR, (0, panel_y), (WIDTH, panel_y), 2)

    py  = panel_y + 8
    gap = max(18, int(PANEL_HEIGHT * 0.16))

    # Status
    status_surf = font_medium.render(status_msg, True, TEXT_COLOR)
    SCREEN.blit(status_surf, (WIDTH//2 - status_surf.get_width()//2, py))
    py += gap

    # Info
    placed = 20 - game.goats_to_place
    info   = f"Goats placed: {placed}/20     Captured: {game.goats_captured}/5"
    SCREEN.blit(font_small.render(info, True, CAPTURE_COLOR),
                (WIDTH//2 - font_small.size(info)[0]//2, py))
    py += gap

    # Mode + Difficulty + User
    mode_str = f"Mode: {'Two Player' if mode == 'two_player' else 'vs Computer'}   |   Role: {human_role}   |   {diff_label}"
    SCREEN.blit(font_small.render(mode_str, True, (160,120,70)),
                (WIDTH//2 - font_small.size(mode_str)[0]//2, py))
    py += gap // 2

    # User badge top-right corner
    user_text = f"👤 {current_user}" if current_user else "👥 Guest"
    user_color = (93, 187, 99) if current_user else (160, 120, 80)
    SCREEN.blit(font_small.render(user_text, True, user_color),
                (WIDTH - font_small.size(user_text)[0] - 12, 8))

    # Legend
    lx, ly = 14, panel_y + 8
    pygame.draw.circle(SCREEN, (200, 40, 40), (lx+6, ly+6),  6)
    SCREEN.blit(font_small.render("Bagh",   True, TEXT_COLOR), (lx+16, ly))
    pygame.draw.circle(SCREEN, (40, 140, 40), (lx+6, ly+22), 6)
    SCREEN.blit(font_small.render("Bakhra", True, TEXT_COLOR), (lx+16, ly+16))

    # Keyboard hint
    hint_txt = font_small.render("ESC=pause  R=restart  Q=quit", True, (120, 90, 50))
    SCREEN.blit(hint_txt, (WIDTH - hint_txt.get_width() - 10, panel_y + 8))

    menu_btn.draw(SCREEN)
    restart_btn.draw(SCREEN)
    hint_btn.draw(SCREEN)

# ─── Draw winner overlay ──────────────────────────────────────────────────────
def draw_winner(winner):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 165))
    SCREEN.blit(overlay, (0, 0))
    if winner == "tiger":
        msg1, msg2, color = "TIGERS WIN!", "5 goats have been captured!", (240, 80, 80)
    else:
        msg1, msg2, color = "GOATS WIN!", "All tigers are trapped!", (80, 200, 80)
    wf = pygame.font.SysFont("Georgia", max(26, WIDTH//20), bold=True)
    sf = pygame.font.SysFont("Georgia", max(14, WIDTH//36))
    hf = pygame.font.SysFont("Arial",   max(11, WIDTH//50))
    s1 = wf.render(msg1, True, color)
    s2 = sf.render(msg2, True, TEXT_COLOR)
    s3 = hf.render("R = Restart   |   Back = Menu   |   Q = Quit", True, (180,150,100))
    SCREEN.blit(s1, (WIDTH//2 - s1.get_width()//2, HEIGHT//2 - 70))
    SCREEN.blit(s2, (WIDTH//2 - s2.get_width()//2, HEIGHT//2 - 25))
    SCREEN.blit(s3, (WIDTH//2 - s3.get_width()//2, HEIGHT//2 + 18))

# ─── Go to main menu ─────────────────────────────────────────────────────────
def go_to_menu():
    pygame.quit()
    code_dir = os.path.dirname(os.path.abspath(__file__))
    subprocess.Popen([sys.executable, "-c",
        f"import sys; sys.path.insert(0, r'{code_dir}'); "
        f"import main_page; main_page.open_main_page()"])
    sys.exit()

# ─── Main game loop ───────────────────────────────────────────────────────────
def run_game(mode, human_role, current_user=None, difficulty="medium", ai_depth=3):
    global _win_sound_played
    _win_sound_played = False

    game = GameLogic()
    ai   = AIPlayer(depth=ai_depth)

    # ── Difficulty label ──────────────────────────────────────────────────────
    DIFF_LABELS = {"easy": "Easy 🟢", "medium": "Medium 🟡", "hard": "Hard 🔴"}
    diff_label  = DIFF_LABELS.get(difficulty, "Medium 🟡")

    selected       = None
    valid_moves    = []
    ai_wait_frames = 0
    paused         = False
    hint_from      = None
    hint_to        = None
    hint_frames    = 0

    human_role_lower = human_role.lower()
    computer_role    = "tiger" if human_role_lower == "goat" else "goat"

    # ── Bottom bar buttons ────────────────────────────────────────────────────
    _bh  = max(30, int(PANEL_HEIGHT * 0.20))
    _bw  = max(90,  int(WIDTH * 0.15))
    _by  = HEIGHT - _bh - 14   # 14px from bottom edge — always visible
    menu_btn    = Button(10,              _by, _bw,    _bh, "⬅  Back")
    restart_btn = Button(10+_bw+8,        _by, _bw+10, _bh, "↺  Restart")
    hint_btn    = Button(10+_bw*2+28,     _by, _bw,    _bh, "💡 Hint",
                         (20, 80, 120), (30, 110, 170))

    # ── Pause popup buttons ───────────────────────────────────────────────────
    _pbw      = min(260, int(WIDTH * 0.46))
    _pbh      = max(34,  int(HEIGHT * 0.072))
    _pbx      = WIDTH // 2 - _pbw // 2
    _bxw      = min(320, int(WIDTH * 0.52))
    _bxh      = min(280, int(HEIGHT * 0.48))
    _bxy      = HEIGHT // 2 - _bxh // 2
    _btn_start = _bxy + int(_bxh * 0.34)
    _btn_gap   = int(_bxh * 0.22)

    cont_btn = Button(_pbx, _btn_start,              _pbw, _pbh, "▶   Continue",     CONTINUE_CLR, CONTINUE_HOV)
    prst_btn = Button(_pbx, _btn_start + _btn_gap,   _pbw, _pbh, "↺   Restart Game", RESTART_CLR,  RESTART_HOV)
    exit_btn = Button(_pbx, _btn_start + _btn_gap*2, _pbw, _pbh, "✕   Exit to Menu", EXIT_CLR,     EXIT_HOV)

    def get_status():
        if game.is_game_over(): return ""
        turn = game.turn
        if mode == "two_player":
            base = "Tiger's turn" if turn == "tiger" else "Goat's turn"
            if turn == "goat" and game.goats_to_place > 0:
                base += f"  —  Place a goat ({game.goats_to_place} left)"
            return base
        else:
            if turn == human_role_lower:
                if turn == "goat" and game.goats_to_place > 0:
                    return f"Your turn — Click empty square to place goat ({game.goats_to_place} left)"
                return "Your turn — Click a piece to select"
            return "Computer is thinking..."

    clock = pygame.time.Clock()

    while True:
        clock.tick(30)

        draw_board()
        if valid_moves and not paused:
            draw_valid_moves(valid_moves)
        draw_pieces(game, selected if not paused else None)

        # Draw hint (auto-clear after 3 seconds = 90 frames)
        if hint_from and not paused:
            draw_hint(hint_from, hint_to)
            hint_frames += 1
            if hint_frames > 90:
                hint_from = hint_to = None
                hint_frames = 0

        draw_ui(game, mode, human_role, get_status(), menu_btn, restart_btn, hint_btn, diff_label=diff_label, current_user=current_user)

        if game.is_game_over():
            draw_winner(game.winner)
            if not _win_sound_played:
                _win_sound_played = True
                if mode == "two_player":
                    play(SND_WIN)
                else:
                    play(SND_WIN if game.winner == human_role_lower else SND_LOSE)

        if paused:
            draw_pause_menu(cont_btn, prst_btn, exit_btn)

        pygame.display.flip()

        # ── AI turn ──────────────────────────────────────────────────────────
        if not paused and not game.is_game_over() and mode == "computer" and game.turn == computer_role:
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

        # ── Events ───────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit(); sys.exit()
                if event.key == pygame.K_r and not paused:
                    run_game(mode, human_role); return
                if event.key == pygame.K_ESCAPE:
                    paused = not paused
                    play(SND_PAUSE)
                if event.key == pygame.K_h and not paused:
                    hint_btn.is_clicked(pygame.event.Event(
                        pygame.MOUSEBUTTONDOWN, pos=hint_btn.rect.center, button=1))

            # ── Pause menu ───────────────────────────────────────────────────
            if paused:
                if cont_btn.is_clicked(event):
                    paused = False
                    play(SND_PAUSE)
                if prst_btn.is_clicked(event):
                    run_game(mode, human_role); return
                if exit_btn.is_clicked(event):
                    go_to_menu()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    box_rect = pygame.Rect(WIDTH//2 - _bxw//2, HEIGHT//2 - _bxh//2, _bxw, _bxh)
                    if not box_rect.collidepoint(event.pos):
                        paused = False
                continue

            # ── Back button ──────────────────────────────────────────────────
            if menu_btn.is_clicked(event):
                paused = True
                play(SND_PAUSE)
                selected = None; valid_moves = []
                continue

            # ── Restart button ───────────────────────────────────────────────
            if restart_btn.is_clicked(event):
                run_game(mode, human_role); return

            # ── Hint button ──────────────────────────────────────────────────
            if hint_btn.is_clicked(event) and not game.is_game_over():
                hint_from = hint_to = None
                hint_frames = 0
                move = None
                turn = game.turn

                if turn == "tiger":
                    move = find_best_capture(game)
                    if not move:
                        move = find_tiger_win(game, depth=3)
                    if not move:
                        moves = game.get_all_valid_moves_for("tiger")
                        if moves: move = moves[0]
                else:
                    move = find_goat_block(game, depth=3)
                    if not move and game.goats_to_place > 0:
                        for r, c in [(2,2),(1,2),(2,1),(2,3),(3,2),(0,2),(2,0),(2,4),(4,2)]:
                            if game.board[r][c] is None:
                                move = ((r,c), None); break
                    if not move:
                        moves = game.get_all_valid_moves_for("goat")
                        if moves: move = moves[0]

                if move:
                    hint_from, hint_to = move[0], move[1]
                play(SND_HINT)
                continue

            # ── Board clicks ─────────────────────────────────────────────────
            if event.type == pygame.MOUSEBUTTONDOWN and not game.is_game_over():
                px, py_pos = event.pos
                r, c = pixel_to_grid(px, py_pos)
                if not is_valid_grid(r, c): continue

                is_human_turn = (mode == "two_player" or game.turn == human_role_lower)
                if not is_human_turn: continue

                current_turn = game.turn

                if current_turn == "goat" and game.goats_to_place > 0:
                    if mode == "two_player" or human_role_lower == "goat":
                        placed = game.place_goat(r, c)
                        play(SND_PLACE if placed else SND_INVALID)
                        selected = None; valid_moves = []
                        hint_from = hint_to = None
                else:
                    if selected:
                        if (r, c) in valid_moves:
                            cap_before = game.goats_captured
                            game.move_piece(selected, (r, c))
                            play(SND_CAPTURE if game.goats_captured > cap_before else SND_MOVE)
                            selected = None; valid_moves = []
                            hint_from = hint_to = None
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
    else:
        mode, human_role = "two_player", "Tiger"

    # argv[3] = username (empty string = guest)
    # argv[4] = difficulty key: easy | medium | hard
    # argv[5] = ai_depth (int)
    current_user_arg  = sys.argv[3] if len(sys.argv) >= 4 else ""
    difficulty_arg    = sys.argv[4] if len(sys.argv) >= 5 else "medium"
    ai_depth_arg      = int(sys.argv[5]) if len(sys.argv) >= 6 else 3

    run_game(mode, human_role, current_user=current_user_arg or None,
             difficulty=difficulty_arg, ai_depth=ai_depth_arg)