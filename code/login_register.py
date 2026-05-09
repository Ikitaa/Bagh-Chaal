import tkinter as tk
import re
from db_manager import setup_database, db_login, db_register

current_user = None

# ── Validation helpers ────────────────────────────────────────────────────────
def validate_username(username):
    """
    Rules:
      - 3–20 characters
      - Letters, numbers, underscores only
      - Cannot start with a number
    """
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(username) > 20:
        return False, "Username cannot exceed 20 characters."
    if not re.match(r'^[A-Za-z][A-Za-z0-9_]*$', username):
        return False, "Username must start with a letter and contain only letters, numbers, or underscores."
    return True, ""

def validate_password(password):
    """
    Rules:
      - 6–64 characters
      - At least one uppercase letter
      - At least one digit
    """
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if len(password) > 64:
        return False, "Password cannot exceed 64 characters."
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one digit."
    return True, ""

# ── Main screen ───────────────────────────────────────────────────────────────
def open_login_register(pre_difficulty="medium", pre_depth=3):
    global current_user
    setup_database()

    root = tk.Tk()
    root.title("Bagh-Chaal - Login / Register")
    root.geometry("500x580")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    entry_style = {
        "font": ("Georgia", 12), "bg": "#3D1F0F", "fg": "#F5DEB3",
        "insertbackground": "#F5DEB3", "relief": "flat", "bd": 4, "width": 24
    }
    lbl_style = {"font": ("Georgia", 12), "bg": "#2C1810", "fg": "#E8C97A"}

    canvas = tk.Canvas(root, width=500, height=580, bg="#2C1810", highlightthickness=0)
    canvas.pack()
    canvas.create_rectangle(15, 15, 485, 565, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 558, outline="#8B6914", width=1)
    canvas.create_text(250, 50, text="👤  Account",
                       font=("Georgia", 24, "bold"), fill="#C8A951")

    # ── Already logged in ─────────────────────────────────────────────────────
    if current_user:
        canvas.create_text(250, 130, text="Logged in as:",
                           font=("Georgia", 12, "italic"), fill="#A0A0A0")
        canvas.create_text(250, 162, text=current_user,
                           font=("Georgia", 18, "bold"), fill="#5DBB63")

        def do_logout():
            global current_user
            current_user = None
            root.destroy()
            open_login_register(pre_difficulty=pre_difficulty, pre_depth=pre_depth)

        def go_to_mode():
            root.destroy()
            import mode_select
            mode_select.open_mode_select(current_user=current_user,
                                         difficulty=pre_difficulty,
                                         ai_depth=pre_depth)

        def go_back():
            root.destroy()
            import main_page
            main_page.open_main_page()

        tk.Button(canvas, text=f"▶  Continue as {current_user}",
                  command=go_to_mode,
                  font=("Georgia", 12, "bold"), bg="#556B2F", fg="#F5DEB3",
                  activebackground="#6B8E23", relief="raised", bd=2,
                  cursor="hand2", width=26).place(x=90, y=220)

        tk.Button(canvas, text="🚪  Logout",
                  command=do_logout,
                  font=("Georgia", 12), bg="#7A2020", fg="#F5DEB3",
                  activebackground="#A02020", relief="raised", bd=2,
                  cursor="hand2", width=26).place(x=90, y=280)

        tk.Button(canvas, text="⬅  Back",
                  command=go_back,
                  font=("Georgia", 11), bg="#8B4513", fg="#F5DEB3",
                  activebackground="#A0522D", relief="raised", bd=2,
                  cursor="hand2", width=26).place(x=90, y=340)

        root.mainloop()
        return

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab_frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 90, window=tab_frame)
    login_tab_btn    = tk.Button(tab_frame, text="  Login  ",
                                  font=("Georgia", 12, "bold"),
                                  cursor="hand2", bd=0, relief="flat", padx=10, pady=4)
    register_tab_btn = tk.Button(tab_frame, text="  Register  ",
                                  font=("Georgia", 12, "bold"),
                                  cursor="hand2", bd=0, relief="flat", padx=10, pady=4)
    login_tab_btn.pack(side="left", padx=4)
    register_tab_btn.pack(side="left", padx=4)
    canvas.create_line(50, 108, 450, 108, fill="#8B6914", width=1)

    content = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 310, window=content)

    # Shared message label
    msg_var = tk.StringVar()
    msg_lbl = tk.Label(canvas, textvariable=msg_var,
                       font=("Arial", 10), bg="#2C1810", fg="#E05555",
                       wraplength=420, justify="center")
    canvas.create_window(250, 490, window=msg_lbl)

    def set_msg(text, ok=False):
        msg_var.set(text)
        msg_lbl.config(fg="#5DBB63" if ok else "#E05555")

    # ── Login form ────────────────────────────────────────────────────────────
    login_frame = tk.Frame(content, bg="#2C1810")

    tk.Label(login_frame, text="Username", **lbl_style).grid(row=0, column=0, sticky="w", pady=10)
    login_user = tk.Entry(login_frame, **entry_style)
    login_user.grid(row=0, column=1, padx=10, pady=10)

    tk.Label(login_frame, text="Password", **lbl_style).grid(row=1, column=0, sticky="w", pady=10)
    login_pass = tk.Entry(login_frame, show="●", **entry_style)
    login_pass.grid(row=1, column=1, padx=10, pady=10)

    def do_login():
        global current_user
        u = login_user.get().strip()
        p = login_pass.get()           # don't strip — passwords may have spaces

        if not u or not p:
            set_msg("Please fill in all fields."); return

        # Basic format check before hitting DB
        ok_u, err_u = validate_username(u)
        if not ok_u:
            set_msg(err_u); return

        ok, msg = db_login(u, p)
        set_msg(msg, ok)
        if ok:
            current_user = u
            root.after(700, lambda: go_to_mode(u))

    def go_to_mode(username):
        root.destroy()
        import mode_select
        mode_select.open_mode_select(current_user=username,
                                     difficulty=pre_difficulty,
                                     ai_depth=pre_depth)

    tk.Button(login_frame, text="▶  Login & Play", command=do_login,
              font=("Georgia", 12), bg="#556B2F", fg="#F5DEB3",
              activebackground="#6B8E23", relief="raised", bd=2,
              cursor="hand2", width=22).grid(row=2, column=0, columnspan=2, pady=16)

    # ── Register form ─────────────────────────────────────────────────────────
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

    # Password strength hint
    strength_var = tk.StringVar(value="")
    strength_lbl = tk.Label(reg_frame, textvariable=strength_var,
                             font=("Arial", 9, "italic"), bg="#2C1810", fg="#A0A0A0")
    strength_lbl.grid(row=3, column=1, sticky="w", padx=10)

    def on_password_key(*_):
        p = reg_pass.get()
        if len(p) == 0:
            strength_var.set(""); return
        score = sum([
            len(p) >= 6,
            bool(re.search(r'[A-Z]', p)),
            bool(re.search(r'[0-9]', p)),
            bool(re.search(r'[^A-Za-z0-9]', p)),
            len(p) >= 12,
        ])
        labels = ["", "Weak 🔴", "Weak 🔴", "Fair 🟡", "Good 🟢", "Strong 💪"]
        strength_var.set(f"Strength: {labels[score]}")

    reg_pass.bind("<KeyRelease>", on_password_key)

    def do_register():
        u = reg_user.get().strip()
        p = reg_pass.get()
        c = reg_confirm.get()

        if not u or not p or not c:
            set_msg("Please fill in all fields."); return

        ok_u, err_u = validate_username(u)
        if not ok_u:
            set_msg(err_u); return

        ok_p, err_p = validate_password(p)
        if not ok_p:
            set_msg(err_p); return

        if p != c:
            set_msg("Passwords do not match."); return

        ok, msg = db_register(u, p)
        set_msg(msg, ok)
        if ok:
            root.after(1200, lambda: switch_tab("login"))

    tk.Button(reg_frame, text="✔  Create Account", command=do_register,
              font=("Georgia", 12), bg="#556B2F", fg="#F5DEB3",
              activebackground="#6B8E23", relief="raised", bd=2,
              cursor="hand2", width=22).grid(row=4, column=0, columnspan=2, pady=12)

    # Password rules hint
    tk.Label(reg_frame,
             text="Password: 6+ chars, 1 uppercase, 1 number",
             font=("Arial", 9, "italic"), bg="#2C1810", fg="#7A6040"
             ).grid(row=5, column=0, columnspan=2, pady=2)

    # ── Tab switching ─────────────────────────────────────────────────────────
    def switch_tab(tab):
        msg_var.set("")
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

    # ── Bottom buttons ────────────────────────────────────────────────────────
    def go_back():
        root.destroy()
        import main_page
        main_page.open_main_page()

    def play_as_guest():
        root.destroy()
        import mode_select
        mode_select.open_mode_select(current_user=None,
                                     difficulty=pre_difficulty,
                                     ai_depth=pre_depth)

    btn_row = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(250, 535, window=btn_row)

    tk.Button(btn_row, text="👥  Play as Guest", command=play_as_guest,
              font=("Georgia", 11), bg="#556B2F", fg="#F5DEB3",
              activebackground="#6B8E23", relief="raised", bd=2,
              cursor="hand2", width=18).pack(side="left", padx=8)

    tk.Button(btn_row, text="⬅  Back", command=go_back,
              font=("Georgia", 11), bg="#8B4513", fg="#F5DEB3",
              activebackground="#A0522D", relief="raised", bd=2,
              cursor="hand2", width=10).pack(side="left", padx=8)

    root.mainloop()

if __name__ == "__main__":
    open_login_register()