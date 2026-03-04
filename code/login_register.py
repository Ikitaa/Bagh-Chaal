import tkinter as tk
from db_manager import setup_database, db_login, db_register

# Global logged-in user (accessible from other modules)
current_user = None

def open_login_register():
    global current_user
    setup_database()

    root = tk.Tk()
    root.title("Bagh-Chaal - Login / Register")
    root.geometry("500x520")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    entry_style = {
        "font": ("Georgia", 12), "bg": "#3D1F0F", "fg": "#F5DEB3",
        "insertbackground": "#F5DEB3", "relief": "flat", "bd": 4, "width": 24
    }
    lbl_style = {"font": ("Georgia", 12), "bg": "#2C1810", "fg": "#E8C97A"}

    canvas = tk.Canvas(root, width=500, height=520, bg="#2C1810", highlightthickness=0)
    canvas.pack()
    canvas.create_rectangle(15, 15, 485, 505, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 498, outline="#8B6914", width=1)
    canvas.create_text(250, 50, text="👤  Account", font=("Georgia", 24, "bold"), fill="#C8A951")

    tab_frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 90, window=tab_frame)
    login_tab_btn    = tk.Button(tab_frame, text="  Login  ",    font=("Georgia", 12, "bold"),
                                  cursor="hand2", bd=0, relief="flat", padx=10, pady=4)
    register_tab_btn = tk.Button(tab_frame, text="  Register  ", font=("Georgia", 12, "bold"),
                                  cursor="hand2", bd=0, relief="flat", padx=10, pady=4)
    login_tab_btn.pack(side="left", padx=4)
    register_tab_btn.pack(side="left", padx=4)
    canvas.create_line(50, 108, 450, 108, fill="#8B6914", width=1)

    content = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 300, window=content)

    # ── Login frame ───────────────────────────────────────────────────────────
    login_frame = tk.Frame(content, bg="#2C1810")
    tk.Label(login_frame, text="Username", **lbl_style).grid(row=0, column=0, sticky="w", pady=10)
    login_user = tk.Entry(login_frame, **entry_style)
    login_user.grid(row=0, column=1, padx=10, pady=10)

    tk.Label(login_frame, text="Password", **lbl_style).grid(row=1, column=0, sticky="w", pady=10)
    login_pass = tk.Entry(login_frame, show="●", **entry_style)
    login_pass.grid(row=1, column=1, padx=10, pady=10)

    login_msg = tk.Label(login_frame, text="", font=("Arial", 10), bg="#2C1810", fg="#E05555")
    login_msg.grid(row=2, column=0, columnspan=2, pady=4)

    def do_login():
        global current_user
        u = login_user.get().strip()
        p = login_pass.get().strip()
        if not u or not p:
            login_msg.config(text="Please fill in all fields.", fg="#E05555")
            return
        ok, msg = db_login(u, p)
        login_msg.config(text=msg, fg="#5DBB63" if ok else "#E05555")
        if ok:
            current_user = u
            root.after(1000, go_back)

    tk.Button(login_frame, text="▶  Login", command=do_login,
              font=("Georgia", 12), bg="#556B2F", fg="#F5DEB3",
              activebackground="#6B8E23", relief="raised", bd=2,
              cursor="hand2", width=22).grid(row=3, column=0, columnspan=2, pady=16)

    # ── Register frame ────────────────────────────────────────────────────────
    reg_frame = tk.Frame(content, bg="#2C1810")
    tk.Label(reg_frame, text="Username",         **lbl_style).grid(row=0, column=0, sticky="w", pady=8)
    reg_user = tk.Entry(reg_frame, **entry_style)
    reg_user.grid(row=0, column=1, padx=10, pady=8)

    tk.Label(reg_frame, text="Password",         **lbl_style).grid(row=1, column=0, sticky="w", pady=8)
    reg_pass = tk.Entry(reg_frame, show="●", **entry_style)
    reg_pass.grid(row=1, column=1, padx=10, pady=8)

    tk.Label(reg_frame, text="Confirm Password", **lbl_style).grid(row=2, column=0, sticky="w", pady=8)
    reg_confirm = tk.Entry(reg_frame, show="●", **entry_style)
    reg_confirm.grid(row=2, column=1, padx=10, pady=8)

    reg_msg = tk.Label(reg_frame, text="", font=("Arial", 10), bg="#2C1810", fg="#E05555")
    reg_msg.grid(row=3, column=0, columnspan=2, pady=4)

    def do_register():
        u = reg_user.get().strip()
        p = reg_pass.get().strip()
        c = reg_confirm.get().strip()
        if not u or not p or not c:
            reg_msg.config(text="Please fill in all fields.", fg="#E05555")
            return
        if len(u) < 3:
            reg_msg.config(text="Username must be at least 3 characters.", fg="#E05555")
            return
        if len(p) < 4:
            reg_msg.config(text="Password must be at least 4 characters.", fg="#E05555")
            return
        if p != c:
            reg_msg.config(text="Passwords do not match.", fg="#E05555")
            return
        ok, msg = db_register(u, p)
        reg_msg.config(text=msg, fg="#5DBB63" if ok else "#E05555")
        if ok:
            root.after(1200, lambda: switch_tab("login"))

    tk.Button(reg_frame, text="✔  Create Account", command=do_register,
              font=("Georgia", 12), bg="#556B2F", fg="#F5DEB3",
              activebackground="#6B8E23", relief="raised", bd=2,
              cursor="hand2", width=22).grid(row=4, column=0, columnspan=2, pady=16)

    def switch_tab(tab):
        if tab == "login":
            reg_frame.pack_forget()
            login_frame.pack()
            login_tab_btn.config(bg="#8B4513", fg="#F5DEB3")
            register_tab_btn.config(bg="#4A2510", fg="#A07850")
        else:
            login_frame.pack_forget()
            reg_frame.pack()
            register_tab_btn.config(bg="#8B4513", fg="#F5DEB3")
            login_tab_btn.config(bg="#4A2510", fg="#A07850")

    login_tab_btn.config(command=lambda: switch_tab("login"))
    register_tab_btn.config(command=lambda: switch_tab("register"))
    switch_tab("login")

    def go_back():
        root.destroy()
        import main_page
        main_page.open_main_page()

    tk.Button(canvas, text="⬅  Back to Menu", command=go_back,
              font=("Georgia", 11), bg="#8B4513", fg="#F5DEB3",
              activebackground="#A0522D", relief="raised", bd=2,
              cursor="hand2", width=20).place(x=155, y=470)

    root.mainloop()

if __name__ == "__main__":
    open_login_register()