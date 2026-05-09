import tkinter as tk


def open_settings(parent=None):
    if parent:
        root = tk.Toplevel(parent)
        root.grab_set()
    else:
        root = tk.Tk()

    root.title("Bagh-Chaal - Settings")
    root.geometry("500x480")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=480, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 465, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 458, outline="#8B6914", width=1)
    canvas.create_text(250, 50, text="⚙  Settings", font=("Georgia", 26, "bold"), fill="#C8A951")
    canvas.create_line(50, 72, 450, 72, fill="#8B6914", width=1)

    frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 230, window=frame)

    lbl_style = {"font": ("Georgia", 13), "bg": "#2C1810", "fg": "#F5DEB3", "anchor": "w", "width": 22}
    row_pad   = {"pady": 12}

    sound_var = tk.BooleanVar(value=True)
    tk.Label(frame, text="🔊  Sound Effects", **lbl_style).grid(row=0, column=0, **row_pad, sticky="w")
    tk.Checkbutton(frame, variable=sound_var, bg="#2C1810",
                   activebackground="#2C1810", selectcolor="#8B4513", cursor="hand2"
                   ).grid(row=0, column=1, **row_pad)

    music_var = tk.BooleanVar(value=True)
    tk.Label(frame, text="🎵  Background Music", **lbl_style).grid(row=1, column=0, **row_pad, sticky="w")
    tk.Checkbutton(frame, variable=music_var, bg="#2C1810",
                   activebackground="#2C1810", selectcolor="#8B4513", cursor="hand2"
                   ).grid(row=1, column=1, **row_pad)

    tk.Label(frame, text="🤖  AI Difficulty", **lbl_style).grid(row=2, column=0, **row_pad, sticky="w")
    diff_var  = tk.StringVar(value="Medium")
    diff_menu = tk.OptionMenu(frame, diff_var, "Easy", "Medium", "Hard")
    diff_menu.config(font=("Georgia", 11), bg="#8B4513", fg="#F5DEB3",
                     activebackground="#A0522D", relief="raised", bd=2, cursor="hand2", width=8)
    diff_menu["menu"].config(bg="#8B4513", fg="#F5DEB3", font=("Georgia", 11))
    diff_menu.grid(row=2, column=1, **row_pad)

    hints_var = tk.BooleanVar(value=True)
    tk.Label(frame, text="💡  Show Move Hints", **lbl_style).grid(row=3, column=0, **row_pad, sticky="w")
    tk.Checkbutton(frame, variable=hints_var, bg="#2C1810",
                   activebackground="#2C1810", selectcolor="#8B4513", cursor="hand2"
                   ).grid(row=3, column=1, **row_pad)

    # Just close the Toplevel — main menu stays alive underneath
    tk.Button(frame, text="✔  Save & Close", command=root.destroy,
              font=("Georgia", 12), bg="#556B2F", fg="#F5DEB3",
              activebackground="#6B8E23", activeforeground="#FFE4B5",
              relief="raised", bd=2, cursor="hand2", width=22).grid(
                  row=4, column=0, columnspan=2, pady=22)

    tk.Button(frame, text="⬅  Close", command=root.destroy,
              font=("Georgia", 12), bg="#8B4513", fg="#F5DEB3",
              activebackground="#A0522D", activeforeground="#FFE4B5",
              relief="raised", bd=2, cursor="hand2", width=22).grid(
                  row=5, column=0, columnspan=2, pady=2)

    if not parent:
        root.mainloop()

if __name__ == "__main__":
    open_settings()