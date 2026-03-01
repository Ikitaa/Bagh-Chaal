import tkinter as tk
from tkinter import messagebox

def open_main_page():
    root = tk.Tk()
    root.title("Bagh-Chaal - Main Menu")
    root.geometry("500x480")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=480, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 465, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 458, outline="#8B6914", width=1)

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
        import mode_select
        mode_select.open_mode_select()

    def settings():
        messagebox.showinfo("Settings", "Settings page coming soon!")

    def help_page():
        messagebox.showinfo(
            "How to Play Bagh-Chaal",
            "BAGH-CHAAL (Tiger & Goat)\n\n"
            "🐯 TIGERS (4 pieces):\n"
            "• Start at the 4 corners\n"
            "• Try to capture goats by jumping over them\n"
            "• Tigers WIN if they capture 5 goats\n\n"
            "🐐 GOATS (20 pieces):\n"
            "• Placed one by one each turn\n"
            "• Try to surround all tigers so they can't move\n"
            "• Goats WIN if all tigers are blocked\n\n"
            "TURNS:\n"
            "• Goats go first (placement phase)\n"
            "• After all 20 goats placed, goats can move\n"
            "• Tigers can move every turn"
        )

    def login_register():
        root.destroy()
        import login_register
        login_register.open_login_register()

    frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 280, window=frame)

    tk.Button(frame, text="▶  Play Game", command=play_game, **btn_style).pack(pady=7)
    tk.Button(frame, text="⚙  Settings", command=settings, **btn_style).pack(pady=7)
    tk.Button(frame, text="❓  How to Play", command=help_page, **btn_style).pack(pady=7)
    tk.Button(frame, text="👤  Login / Register", command=login_register, **btn_style).pack(pady=7)
    tk.Button(frame, text="❌  Exit", command=root.destroy, **btn_style).pack(pady=7)

    root.mainloop()