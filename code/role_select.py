import tkinter as tk
import subprocess
import sys
import os


def open_role_select(mode, current_user=None, difficulty="medium", ai_depth=3):
    root = tk.Tk()
    root.title("Choose Your Role")
    root.geometry("500x420")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=420, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 405, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 398, outline="#8B6914", width=1)

    canvas.create_text(250, 55, text="Choose Your Role",
                       font=("Georgia", 24, "bold"), fill="#C8A951")

    if mode == "two_player":
        canvas.create_text(250, 90, text="Player 1 selects first",
                           font=("Arial", 12, "italic"), fill="#E8C97A")
    else:
        canvas.create_text(250, 90, text="You play against the Computer",
                           font=("Arial", 12, "italic"), fill="#E8C97A")

    if current_user:
        canvas.create_text(250, 115, text=f"👤 {current_user}",
                           font=("Arial", 10, "italic"), fill="#5DBB63")
    else:
        canvas.create_text(250, 115, text="👥 Guest",
                           font=("Arial", 10, "italic"), fill="#A07850")

    DIFF_LABELS = {"easy": "Easy 🟢", "medium": "Medium 🟡", "hard": "Hard 🔴"}
    canvas.create_text(250, 136, text=f"Difficulty: {DIFF_LABELS.get(difficulty, 'Medium 🟡')}",
                       font=("Arial", 10, "bold"), fill="#C8A951")

    btn_style = {
        "width": 22, "height": 3,
        "font": ("Georgia", 14, "bold"),
        "fg": "white", "relief": "raised", "bd": 3, "cursor": "hand2"
    }

    def select_role(player_role):
        root.destroy()
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pygame_game.py")
        user_arg = current_user if current_user else ""
        subprocess.Popen([sys.executable, script_path, mode, player_role,
                          user_arg, difficulty, str(ai_depth)])

    frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 265, window=frame)

    tk.Button(frame, text="🐯  Bagh (Tiger)",
              command=lambda: select_role("Tiger"),
              bg="#8B1A1A", activebackground="#A52A2A",
              **btn_style).pack(pady=14)

    tk.Button(frame, text="🐐  Bakhra (Goat)",
              command=lambda: select_role("Goat"),
              bg="#2E5E1E", activebackground="#3A7A28",
              **btn_style).pack(pady=14)

    def go_back():
        root.destroy()
        import mode_select
        mode_select.open_mode_select(current_user=current_user,
                                     difficulty=difficulty, ai_depth=ai_depth)

    tk.Button(canvas, text="⬅  Back", command=go_back,
              width=12, font=("Georgia", 11),
              bg="#5C3A1E", fg="#F5DEB3",
              activebackground="#7A4E2D",
              relief="raised", bd=2, cursor="hand2"
    ).place(x=190, y=378)

    root.mainloop()