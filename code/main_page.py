"""
main_page.py — Single persistent window for all Bagh-Chaal menu screens.
The root window is created once by splash_screen.py and passed in here.
No window is ever destroyed and recreated — zero flicker.
"""

import tkinter as tk
import subprocess, sys, os

# ── Shared app state ──────────────────────────────────────────────────────────
state = {
    "user":       None,
    "difficulty": "medium",
    "depth":      3,
}

BG        = "#2C1810"
GOLD      = "#C8A951"
GOLD2     = "#E8C97A"
TXT       = "#F5DEB3"
BROWN     = "#8B4513"
BROWN_HOV = "#A0522D"
GREEN     = "#556B2F"
GREEN_HOV = "#6B8E23"
RED       = "#7A2020"
RED_HOV   = "#A02020"

_root   = None
_canvas = None
CW = CH = 0

# ── Window bootstrap ──────────────────────────────────────────────────────────
def _init_root(existing_root=None):
    """
    Called once. Either adopt the splash screen's root, or create a fresh one
    if main_page is launched directly (e.g. during development).
    """
    global _root, _canvas, CW, CH

    if existing_root is not None:
        _root = existing_root
    else:
        _root = tk.Tk()

    # Resize to menu dimensions
    tmp = tk.Tk(); tmp.withdraw()
    CW = max(500, min(620, int(tmp.winfo_screenwidth()  * 0.50)))
    CH = max(600, min(780, int(tmp.winfo_screenheight() * 0.88)))
    tmp.destroy()

    _root.geometry(f"{CW}x{CH}")
    _root.configure(bg=BG)
    _root.resizable(False, False)
    _root.title("Bagh-Chaal — Main Menu")

    # Replace splash canvas with our persistent canvas
    for w in _root.winfo_children():
        w.destroy()

    _canvas = tk.Canvas(_root, width=CW, height=CH, bg=BG, highlightthickness=0)
    _canvas.pack(fill="both", expand=True)

def _get_root():
    global _root, _canvas, CW, CH
    if _root is None:
        _init_root()
    return _root, _canvas

# ── Drawing helpers ───────────────────────────────────────────────────────────
def _clear(canvas):
    canvas.delete("all")
    for w in canvas.winfo_children():
        w.destroy()

def _border(canvas):
    canvas.create_rectangle(15, 15, CW-15, CH-15, outline=GOLD, width=3)
    canvas.create_rectangle(22, 22, CW-22, CH-22, outline="#8B6914", width=1)

def _title(canvas, y=None):
    y = y or int(CH * 0.10)
    cx = CW // 2
    canvas.create_text(cx, y,    text="BAGH-CHAAL",
                       font=("Georgia", max(24, CW//20), "bold"), fill=GOLD)
    canvas.create_text(cx, y+40, text="बाघ-चाल",
                       font=("Arial", max(13, CW//40)), fill=GOLD2)

def _btn(parent, text, cmd, width=22, bg=BROWN, hov=BROWN_HOV,
         fg=TXT, font_size=11, bold=False):
    return tk.Button(parent, text=text, command=cmd, width=width,
                     font=("Georgia", font_size, "bold") if bold else ("Georgia", font_size),
                     bg=bg, fg=fg, activebackground=hov, activeforeground=TXT,
                     relief="raised", bd=2, cursor="hand2")

# ═════════════════════════════════════════════════════════════════════════════
#  SCREEN 1 — Main Menu
# ═════════════════════════════════════════════════════════════════════════════
def show_main_menu():
    root, canvas = _get_root()
    root.title("Bagh-Chaal — Main Menu")
    _clear(canvas)
    _border(canvas)
    _title(canvas)

    cx = CW // 2
    fs = max(10, CW//52)

    frame = tk.Frame(canvas, bg=BG)
    canvas.create_window(cx, int(CH*0.57), window=frame)

    _btn(frame, "▶  Play as Guest", _play_guest,
         bold=True, bg=GREEN, hov=GREEN_HOV, font_size=fs).pack(pady=6)

    if state["user"]:
        user_frame = tk.Frame(frame, bg=BG)
        user_frame.pack(pady=6)
        tk.Label(user_frame, text=f"👤 {state['user']}",
                 font=("Georgia", fs, "bold"), bg=BG, fg="#5DBB63").pack(side="left", padx=6)
        _btn(user_frame, "Logout", _do_logout,
             width=10, bg=RED, hov=RED_HOV, font_size=fs-1).pack(side="left", padx=4)
    else:
        _btn(frame, "👤  Login / Register", show_login_register,
             font_size=fs).pack(pady=6)

    _btn(frame, "⚙  Settings",    _open_settings,    font_size=fs).pack(pady=6)
    _btn(frame, "❓  How to Play", _open_how_to_play, font_size=fs).pack(pady=6)
    _btn(frame, "🏆  Leaderboard", _open_leaderboard, font_size=fs).pack(pady=6)
    _btn(frame, "❌  Exit",        root.destroy,       font_size=fs).pack(pady=6)

def _play_guest():
    state["user"] = None
    show_mode_select()

def _do_logout():
    state["user"] = None
    show_main_menu()

# ═════════════════════════════════════════════════════════════════════════════
#  SCREEN 2 — Login / Register
# ═════════════════════════════════════════════════════════════════════════════
def show_login_register():
    from db_manager import setup_database, db_login, db_register
    setup_database()

    root, canvas = _get_root()
    root.title("Bagh-Chaal — Account")
    _clear(canvas)
    _border(canvas)

    cx = CW // 2
    canvas.create_text(cx, int(CH*0.08), text="👤  Account",
                       font=("Georgia", 24, "bold"), fill=GOLD)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab_frame = tk.Frame(canvas, bg=BG)
    canvas.create_window(cx, int(CH*0.17), window=tab_frame)
    login_tab    = tk.Button(tab_frame, text="  Login  ",
                              font=("Georgia", 12, "bold"), cursor="hand2",
                              bd=0, relief="flat", padx=10, pady=4)
    register_tab = tk.Button(tab_frame, text="  Register  ",
                              font=("Georgia", 12, "bold"), cursor="hand2",
                              bd=0, relief="flat", padx=10, pady=4)
    login_tab.pack(side="left", padx=4)
    register_tab.pack(side="left", padx=4)
    canvas.create_line(50, int(CH*0.21), CW-50, int(CH*0.21), fill="#8B6914", width=1)

    entry_s = {"font": ("Georgia", 12), "bg": "#3D1F0F", "fg": TXT,
               "insertbackground": TXT, "relief": "flat", "bd": 4, "width": 24}
    lbl_s   = {"font": ("Georgia", 12), "bg": BG, "fg": GOLD2}

    content = tk.Frame(canvas, bg=BG)
    canvas.create_window(cx, int(CH*0.52), window=content)

    msg_var = tk.StringVar()
    msg_lbl = tk.Label(canvas, textvariable=msg_var, wraplength=420,
                       font=("Arial", 10), bg=BG, fg="#E05555")
    canvas.create_window(cx, int(CH*0.78), window=msg_lbl)

    # ── Login form ────────────────────────────────────────────────────────────
    lf = tk.Frame(content, bg=BG)
    tk.Label(lf, text="Username", **lbl_s).grid(row=0, column=0, sticky="w", pady=10)
    lu = tk.Entry(lf, **entry_s); lu.grid(row=0, column=1, padx=10, pady=10)
    tk.Label(lf, text="Password", **lbl_s).grid(row=1, column=0, sticky="w", pady=10)
    lp = tk.Entry(lf, show="●", **entry_s); lp.grid(row=1, column=1, padx=10, pady=10)

    def do_login():
        u, p = lu.get().strip(), lp.get()
        if not u or not p:
            msg_var.set("Please fill in all fields."); msg_lbl.config(fg="#E05555"); return
        ok, msg = db_login(u, p)
        msg_var.set(msg); msg_lbl.config(fg="#5DBB63" if ok else "#E05555")
        if ok:
            state["user"] = u
            root.after(700, show_mode_select)

    tk.Button(lf, text="▶  Login & Play", command=do_login,
              font=("Georgia", 12), bg=GREEN, fg=TXT,
              activebackground=GREEN_HOV, relief="raised", bd=2,
              cursor="hand2", width=22).grid(row=2, column=0, columnspan=2, pady=16)

    # ── Register form ─────────────────────────────────────────────────────────
    rf = tk.Frame(content, bg=BG)
    tk.Label(rf, text="Username",         **lbl_s).grid(row=0, column=0, sticky="w", pady=8)
    ru = tk.Entry(rf, **entry_s); ru.grid(row=0, column=1, padx=10, pady=8)
    tk.Label(rf, text="Password",         **lbl_s).grid(row=1, column=0, sticky="w", pady=8)
    rp = tk.Entry(rf, show="●", **entry_s); rp.grid(row=1, column=1, padx=10, pady=8)
    tk.Label(rf, text="Confirm Password", **lbl_s).grid(row=2, column=0, sticky="w", pady=8)
    rc = tk.Entry(rf, show="●", **entry_s); rc.grid(row=2, column=1, padx=10, pady=8)
    tk.Label(rf, text="Password: 6+ chars, 1 uppercase, 1 number",
             font=("Arial", 9, "italic"), bg=BG, fg="#7A6040"
             ).grid(row=3, column=0, columnspan=2, pady=2)

    def do_register():
        import re
        u, p, c = ru.get().strip(), rp.get(), rc.get()
        if not u or not p or not c:
            msg_var.set("Please fill in all fields."); msg_lbl.config(fg="#E05555"); return
        if len(u) < 3 or not re.match(r'^[A-Za-z][A-Za-z0-9_]*$', u):
            msg_var.set("Username: 3+ chars, start with a letter, letters/numbers/_ only.")
            msg_lbl.config(fg="#E05555"); return
        if len(p) < 6 or not re.search(r'[A-Z]', p) or not re.search(r'[0-9]', p):
            msg_var.set("Password: 6+ chars, at least 1 uppercase and 1 number.")
            msg_lbl.config(fg="#E05555"); return
        if p != c:
            msg_var.set("Passwords do not match."); msg_lbl.config(fg="#E05555"); return
        ok, msg = db_register(u, p)
        msg_var.set(msg); msg_lbl.config(fg="#5DBB63" if ok else "#E05555")
        if ok:
            root.after(1200, lambda: switch_tab("login"))

    tk.Button(rf, text="✔  Create Account", command=do_register,
              font=("Georgia", 12), bg=GREEN, fg=TXT,
              activebackground=GREEN_HOV, relief="raised", bd=2,
              cursor="hand2", width=22).grid(row=4, column=0, columnspan=2, pady=12)

    def switch_tab(tab):
        msg_var.set("")
        if tab == "login":
            rf.pack_forget(); lf.pack()
            login_tab.config(bg=BROWN, fg=TXT)
            register_tab.config(bg="#4A2510", fg="#A07850")
        else:
            lf.pack_forget(); rf.pack()
            register_tab.config(bg=BROWN, fg=TXT)
            login_tab.config(bg="#4A2510", fg="#A07850")

    login_tab.config(command=lambda: switch_tab("login"))
    register_tab.config(command=lambda: switch_tab("register"))
    switch_tab("login")

    br = tk.Frame(canvas, bg=BG)
    canvas.create_window(cx, int(CH*0.90), window=br)
    _btn(br, "👥  Play as Guest", _play_guest,
         width=18, bg=GREEN, hov=GREEN_HOV).pack(side="left", padx=8)
    _btn(br, "⬅  Back", show_main_menu, width=10).pack(side="left", padx=8)

# ═════════════════════════════════════════════════════════════════════════════
#  SCREEN 3 — Mode Select
# ═════════════════════════════════════════════════════════════════════════════
def show_mode_select():
    root, canvas = _get_root()
    root.title("Bagh-Chaal — Select Mode")
    _clear(canvas)
    _border(canvas)
    _title(canvas)

    cx = CW // 2
    user_txt   = f"👤 {state['user']}" if state["user"] else "👥 Guest"
    user_color = "#5DBB63" if state["user"] else "#A07850"
    canvas.create_text(cx, int(CH*0.30), text=user_txt,
                       font=("Arial", 11, "italic"), fill=user_color)

    frame = tk.Frame(canvas, bg=BG)
    canvas.create_window(cx, int(CH*0.57), window=frame)

    bs = {"width": 24, "height": 2, "font": ("Georgia", 13),
          "bg": BROWN, "fg": TXT, "activebackground": BROWN_HOV,
          "activeforeground": TXT, "relief": "raised", "bd": 2, "cursor": "hand2"}

    tk.Button(frame, text="👥  Two Player Mode",
              command=lambda: show_role_select("two_player"), **bs).pack(pady=12)
    tk.Button(frame, text="🤖  vs Computer",
              command=lambda: show_role_select("computer"),   **bs).pack(pady=12)
    tk.Button(frame, text="⬅  Back",
              command=show_main_menu, **bs).pack(pady=12)

# ═════════════════════════════════════════════════════════════════════════════
#  SCREEN 4 — Role Select
# ═════════════════════════════════════════════════════════════════════════════
def show_role_select(mode):
    root, canvas = _get_root()
    root.title("Bagh-Chaal — Choose Role")
    _clear(canvas)
    _border(canvas)
    _title(canvas, int(CH*0.10))

    cx = CW // 2
    mode_txt = "Player 1 selects first" if mode == "two_player" else "You play against the Computer"
    canvas.create_text(cx, int(CH*0.30), text=mode_txt,
                       font=("Arial", 12, "italic"), fill=GOLD2)

    user_txt   = f"👤 {state['user']}" if state["user"] else "👥 Guest"
    user_color = "#5DBB63" if state["user"] else "#A07850"
    canvas.create_text(cx, int(CH*0.37), text=user_txt,
                       font=("Arial", 10, "italic"), fill=user_color)

    def launch(role):
        script   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pygame_game.py")
        user_arg = state["user"] or ""
        subprocess.Popen([sys.executable, script, mode, role,
                          user_arg, state["difficulty"], str(state["depth"])])

    frame = tk.Frame(canvas, bg=BG)
    canvas.create_window(cx, int(CH*0.62), window=frame)

    bs = {"width": 22, "height": 3, "font": ("Georgia", 14, "bold"),
          "fg": "white", "relief": "raised", "bd": 3, "cursor": "hand2"}
    tk.Button(frame, text="🐯  Bagh (Tiger)",
              command=lambda: launch("Tiger"),
              bg="#8B1A1A", activebackground="#A52A2A", **bs).pack(pady=14)
    tk.Button(frame, text="🐐  Bakhra (Goat)",
              command=lambda: launch("Goat"),
              bg="#2E5E1E", activebackground="#3A7A28", **bs).pack(pady=14)

    _btn(canvas, "⬅  Back", show_mode_select,
         width=12, font_size=11, bg="#5C3A1E", hov="#7A4E2D"
         ).place(x=cx - 70, y=int(CH*0.88))

# ═════════════════════════════════════════════════════════════════════════════
#  External Toplevel windows (float above main — no flicker)
# ═════════════════════════════════════════════════════════════════════════════
def _open_settings():
    import settings
    settings.open_settings(parent=_root)

def _open_how_to_play():
    import how_to_play
    how_to_play.open_how_to_play(parent=_root)

def _open_leaderboard():
    import leaderboard
    leaderboard.open_leaderboard(current_user=state["user"], parent=_root)

# ═════════════════════════════════════════════════════════════════════════════
#  Entry point
# ═════════════════════════════════════════════════════════════════════════════
def open_main_page(existing_root=None):
    """
    Called by splash_screen with its root so we never destroy/recreate.
    Can also be called standalone (existing_root=None) for dev/testing.
    """
    _init_root(existing_root)
    show_main_menu()
    if existing_root is None:
        _root.mainloop()

if __name__ == "__main__":
    open_main_page()