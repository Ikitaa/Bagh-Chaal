import tkinter as tk

def open_how_to_play():
    root = tk.Tk()
    root.title("Bagh-Chaal - How to Play")
    root.geometry("500x540")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=540, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 525, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 518, outline="#8B6914", width=1)

    canvas.create_text(250, 50, text="❓  How to Play", font=("Georgia", 24, "bold"), fill="#C8A951")
    canvas.create_line(50, 72, 450, 72, fill="#8B6914", width=1)

    # Scrollable text
    text_frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 290, window=text_frame)

    scrollbar = tk.Scrollbar(text_frame)
    scrollbar.pack(side="right", fill="y")

    text = tk.Text(text_frame, width=50, height=21,
                   font=("Georgia", 11),
                   bg="#3D1F0F", fg="#F5DEB3",
                   relief="flat", bd=0,
                   wrap="word", cursor="arrow",
                   padx=14, pady=10,
                   yscrollcommand=scrollbar.set)
    text.pack(side="left")
    scrollbar.config(command=text.yview)
    scrollbar.config(bg="#8B4513", troughcolor="#2C1810", activebackground="#A0522D")

    rules = (
        "🐯  TIGERS  (4 pieces)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "• Tigers start at the 4 corners of the board.\n"
        "• Each turn a tiger moves to an adjacent point along any line.\n"
        "• A tiger can CAPTURE a goat by jumping over it to the empty point beyond.\n"
        "• Tigers WIN if they capture 5 goats.\n\n"
        "🐐  GOATS  (20 pieces)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "• Goats are placed one by one onto any empty point during the placement phase.\n"
        "• Once all 20 goats are placed, goats can move to adjacent empty points.\n"
        "• Goats CANNOT jump or capture.\n"
        "• Goats WIN if all 4 tigers are completely blocked and cannot move.\n\n"
        "🎮  TURNS\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "• Goats always go first.\n"
        "• Players alternate turns — one goat action, then one tiger action.\n"
        "• During placement, click an empty square to place a goat.\n"
        "• After placement, click a piece to select it, then click a green highlighted square to move.\n\n"
        "💡  TIPS\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "• As goats, cluster together to block tiger paths.\n"
        "• As tigers, stay spread out to avoid being surrounded.\n"
        "• Green circles show valid moves when a piece is selected.\n"
        "• Diagonals only exist at certain points — check the board carefully!"
    )

    text.insert("1.0", rules)
    text.config(state="disabled")

    def go_back():
        root.destroy()
        import main_page
        main_page.open_main_page()

    tk.Button(canvas, text="⬅  Back to Menu", command=go_back,
              font=("Georgia", 12), bg="#8B4513", fg="#F5DEB3",
              activebackground="#A0522D", activeforeground="#FFE4B5",
              relief="raised", bd=2, cursor="hand2", width=20).place(x=155, y=496)

    root.mainloop()