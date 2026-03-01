import tkinter as tk
from tkinter import messagebox

def open_login_register():
    root = tk.Tk()
    root.title("Login / Register")
    root.geometry("500x400")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=400, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 385, outline="#C8A951", width=3)
    canvas.create_text(250, 60, text="Login / Register", font=("Georgia", 24, "bold"), fill="#C8A951")
    canvas.create_text(250, 200, text="Coming Soon!", font=("Georgia", 18, "italic"), fill="#E8C97A")

    def go_back():
        root.destroy()
        import main_page
        main_page.open_main_page()

    tk.Button(
        root,
        text="⬅  Back to Menu",
        command=go_back,
        width=20,
        font=("Georgia", 12),
        bg="#8B4513",
        fg="#F5DEB3",
        activebackground="#A0522D",
        relief="raised",
        bd=2,
        cursor="hand2"
    ).place(x=160, y=310)

    root.mainloop()