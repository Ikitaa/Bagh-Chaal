import tkinter as tk
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def open_mode_select(current_user=None):
    root = tk.Tk()
    root.title("Select Game Mode")
    root.geometry("500x380")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=380, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 365, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 358, outline="#8B6914", width=1)

    canvas.create_text(250, 60, text="Select Game Mode", font=("Georgia", 24, "bold"), fill="#C8A951")

    # Show logged-in user if available
    if current_user:
        canvas.create_text(250, 95, text=f"Logged in as: {current_user}",
                           font=("Arial", 11, "italic"), fill="#5DBB63")

    btn_style = {
        "width": 24,
        "height": 2,
        "font": ("Georgia", 13),
        "bg": "#8B4513",
        "fg": "#F5DEB3",
        "activebackground": "#A0522D",
        "activeforeground": "#FFE4B5",
        "relief": "raised",
        "bd": 2,
        "cursor": "hand2"
    }

    def two_player_mode():
        root.destroy()
        import role_select
        role_select.open_role_select(mode="two_player", current_user=current_user)

    def computer_mode():
        root.destroy()
        import role_select
        role_select.open_role_select(mode="computer", current_user=current_user)

    def go_back():
        root.destroy()
        import main_page
        main_page.open_main_page()

    frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 230, window=frame)

    tk.Button(frame, text="👥  Two Player Mode", command=two_player_mode, **btn_style).pack(pady=12)
    tk.Button(frame, text="🤖  vs Computer",     command=computer_mode,   **btn_style).pack(pady=12)
    tk.Button(frame, text="⬅  Back",             command=go_back,         **btn_style).pack(pady=12)

    root.mainloop()