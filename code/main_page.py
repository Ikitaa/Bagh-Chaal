import tkinter as tk
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def open_main_page():
    root = tk.Tk()
    root.title("Bagh-Chaal - Main Menu")
    root.geometry("500x540")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=540, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 525, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 518, outline="#8B6914", width=1)

    canvas.create_text(250, 55, text="BAGH-CHAAL", font=("Georgia", 30, "bold"), fill="#C8A951")
    canvas.create_text(250, 88, text="बाघ-चाल", font=("Arial", 14), fill="#E8C97A")

    btn_style = {
        "width": 22,
        "font": ("Georgia", 12),
        "bg": "#8B4513",
        "fg": "#F5DEB3",
        "activebackground": "#A0522D",
        "activeforeground": "#FFE4B5",
        "relief": "raised",
        "bd": 2,
        "cursor": "hand2"
    }

    def play_game():
        root.destroy()
        import login_register as _lr
        import mode_select
        mode_select.open_mode_select(current_user=getattr(_lr, "current_user", None))

    def open_settings():
        root.destroy()
        import settings
        settings.open_settings()

    def open_how_to_play():
        root.destroy()
        import how_to_play
        how_to_play.open_how_to_play()

    def login_register():
        root.destroy()
        import login_register
        login_register.open_login_register()

    def open_leaderboard():
        root.destroy()
        import login_register as _lr
        import leaderboard
        leaderboard.open_leaderboard(current_user=getattr(_lr, "current_user", None))

    frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 310, window=frame)

    tk.Button(frame, text="▶  Play Game",        command=play_game,        **btn_style).pack(pady=7)
    tk.Button(frame, text="⚙  Settings",          command=open_settings,    **btn_style).pack(pady=7)
    tk.Button(frame, text="❓  How to Play",       command=open_how_to_play, **btn_style).pack(pady=7)
    tk.Button(frame, text="👤  Login / Register", command=login_register,   **btn_style).pack(pady=7)
    tk.Button(frame, text="🏆  Leaderboard",        command=open_leaderboard, **btn_style).pack(pady=7)
    tk.Button(frame, text="❌  Exit",              command=root.destroy,     **btn_style).pack(pady=7)

    root.mainloop()