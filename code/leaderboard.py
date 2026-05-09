import tkinter as tk
from tkinter import font as tkfont
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db_manager import get_leaderboard, get_player_stats, get_player_history

def open_leaderboard(current_user=None, parent=None):
    # Toplevel if called from main menu (no flicker), standalone Tk otherwise
    if parent:
        root = tk.Toplevel(parent)
        root.grab_set()
    else:
        root = tk.Tk()

    root.title("Bagh-Chaal - Leaderboard")
    root.geometry("520x560")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=520, height=560, bg="#2C1810", highlightthickness=0)
    canvas.pack()
    canvas.create_rectangle(15, 15, 505, 545, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 498, 538, outline="#8B6914", width=1)
    canvas.create_text(260, 48, text="🏆  Leaderboard", font=("Georgia", 22, "bold"), fill="#C8A951")
    canvas.create_line(50, 68, 470, 68, fill="#8B6914", width=1)

    # ── Tab buttons ───────────────────────────────────────────────────────────
    tab_frame = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(260, 90, window=tab_frame)

    global_tab_btn = tk.Button(tab_frame, text="  Global Top 10  ", font=("Georgia", 11, "bold"),
                                cursor="hand2", bd=0, relief="flat", padx=8, pady=4)
    my_tab_btn     = tk.Button(tab_frame, text="  My Stats  ",      font=("Georgia", 11, "bold"),
                                cursor="hand2", bd=0, relief="flat", padx=8, pady=4)
    global_tab_btn.pack(side="left", padx=4)
    my_tab_btn.pack(side="left", padx=4)
    canvas.create_line(50, 110, 470, 110, fill="#8B6914", width=1)

    content = tk.Frame(canvas, bg="#2C1810")
    canvas.create_window(260, 310, window=content)

    # ── Global leaderboard frame ──────────────────────────────────────────────
    global_frame = tk.Frame(content, bg="#2C1810")

    hdr = {"font": ("Georgia", 11, "bold"), "bg": "#4A2510", "fg": "#C8A951", "padx": 8, "pady": 5}
    tk.Label(global_frame, text="#",        width=3,  **hdr).grid(row=0, column=0, padx=2, pady=2)
    tk.Label(global_frame, text="Player",   width=14, **hdr).grid(row=0, column=1, padx=2, pady=2)
    tk.Label(global_frame, text="Wins",     width=6,  **hdr).grid(row=0, column=2, padx=2, pady=2)
    tk.Label(global_frame, text="Losses",   width=6,  **hdr).grid(row=0, column=3, padx=2, pady=2)
    tk.Label(global_frame, text="Win Rate", width=8,  **hdr).grid(row=0, column=4, padx=2, pady=2)

    rows = get_leaderboard(10)
    if rows:
        for i, (uname, wins, losses, rate) in enumerate(rows):
            rank   = i + 1
            is_me  = (uname == current_user)
            bg_clr = "#3D1F0F" if i % 2 == 0 else "#2C1810"
            fg_clr = "#FFD700" if is_me else "#F5DEB3"
            medal  = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else str(rank)
            row_s  = {"font": ("Arial", 11), "bg": bg_clr, "fg": fg_clr, "padx": 8, "pady": 4}
            tk.Label(global_frame, text=medal,       width=3,  **row_s).grid(row=rank, column=0, padx=2, pady=1)
            tk.Label(global_frame, text=uname,       width=14, **row_s).grid(row=rank, column=1, padx=2, pady=1)
            tk.Label(global_frame, text=str(wins),   width=6,  **row_s).grid(row=rank, column=2, padx=2, pady=1)
            tk.Label(global_frame, text=str(losses), width=6,  **row_s).grid(row=rank, column=3, padx=2, pady=1)
            tk.Label(global_frame, text=f"{rate}%",  width=8,  **row_s).grid(row=rank, column=4, padx=2, pady=1)
    else:
        tk.Label(global_frame, text="No games played yet.",
                 font=("Georgia", 12), bg="#2C1810", fg="#A07850").grid(
                     row=1, column=0, columnspan=5, pady=30)

    # ── My stats frame ────────────────────────────────────────────────────────
    my_frame = tk.Frame(content, bg="#2C1810")

    if current_user:
        wins, losses, total = get_player_stats(current_user)
        rate = round((wins / total) * 100) if total > 0 else 0

        stat_style = {"font": ("Georgia", 12), "bg": "#2C1810", "fg": "#F5DEB3", "pady": 6}
        val_style  = {"font": ("Georgia", 13, "bold"), "bg": "#2C1810", "fg": "#C8A951", "pady": 6}

        tk.Label(my_frame, text=f"Player:  {current_user}",
                 font=("Georgia", 14, "bold"), bg="#2C1810", fg="#FFD700").grid(
                     row=0, column=0, columnspan=2, pady=12)

        tk.Label(my_frame, text="Total Games:", **stat_style).grid(row=1, column=0, sticky="w", padx=20)
        tk.Label(my_frame, text=str(total),     **val_style ).grid(row=1, column=1, sticky="w")
        tk.Label(my_frame, text="Wins:",         **stat_style).grid(row=2, column=0, sticky="w", padx=20)
        tk.Label(my_frame, text=str(wins),       **val_style ).grid(row=2, column=1, sticky="w")
        tk.Label(my_frame, text="Losses:",       **stat_style).grid(row=3, column=0, sticky="w", padx=20)
        tk.Label(my_frame, text=str(losses),     **val_style ).grid(row=3, column=1, sticky="w")
        tk.Label(my_frame, text="Win Rate:",     **stat_style).grid(row=4, column=0, sticky="w", padx=20)
        tk.Label(my_frame, text=f"{rate}%",      **val_style ).grid(row=4, column=1, sticky="w")

        bar_frame = tk.Frame(my_frame, bg="#2C1810")
        bar_frame.grid(row=5, column=0, columnspan=2, pady=14)
        tk.Label(bar_frame, text="Win / Loss ratio:", font=("Georgia", 11),
                 bg="#2C1810", fg="#E8C97A").pack()
        bar_bg = tk.Canvas(bar_frame, width=300, height=22, bg="#3D1F0F",
                           highlightthickness=1, highlightbackground="#8B6914")
        bar_bg.pack(pady=4)
        if total > 0:
            win_w = int((wins / total) * 300)
            if win_w > 0:
                bar_bg.create_rectangle(0, 0, win_w, 22, fill="#556B2F", outline="")
            bar_bg.create_text(150, 11, text=f"{wins}W  /  {losses}L",
                               font=("Arial", 10, "bold"), fill="#F5DEB3")

        tk.Label(my_frame, text="Recent Games:", font=("Georgia", 11, "bold"),
                 bg="#2C1810", fg="#C8A951").grid(row=6, column=0, columnspan=2, pady=(10,4))
        history = get_player_history(current_user, 5)
        if history:
            for j, (res, role, mode, caps, played_at) in enumerate(history):
                clr  = "#5DBB63" if res == "win" else "#E05555"
                date = played_at.strftime("%b %d") if played_at else ""
                line = f"{'WIN' if res=='win' else 'LOSS'}  •  {role.capitalize()}  •  {'vs CPU' if mode=='computer' else '2P'}  •  Caps:{caps}  •  {date}"
                tk.Label(my_frame, text=line, font=("Arial", 10),
                         bg="#2C1810", fg=clr).grid(row=7+j, column=0, columnspan=2, pady=1)
        else:
            tk.Label(my_frame, text="No games recorded yet.",
                     font=("Arial", 11), bg="#2C1810", fg="#A07850").grid(
                         row=7, column=0, columnspan=2, pady=8)
    else:
        tk.Label(my_frame, text="Please log in to see your stats.",
                 font=("Georgia", 12), bg="#2C1810", fg="#A07850").grid(
                     row=0, column=0, pady=40)

    # ── Tab switching ─────────────────────────────────────────────────────────
    def switch_tab(tab):
        if tab == "global":
            my_frame.pack_forget()
            global_frame.pack()
            global_tab_btn.config(bg="#8B4513", fg="#F5DEB3")
            my_tab_btn.config(bg="#4A2510", fg="#A07850")
        else:
            global_frame.pack_forget()
            my_frame.pack()
            my_tab_btn.config(bg="#8B4513", fg="#F5DEB3")
            global_tab_btn.config(bg="#4A2510", fg="#A07850")

    global_tab_btn.config(command=lambda: switch_tab("global"))
    my_tab_btn.config(command=lambda: switch_tab("my"))
    switch_tab("global")

    # ── Close button (just closes the Toplevel, main menu stays alive) ────────
    tk.Button(canvas, text="✕  Close", command=root.destroy,
              font=("Georgia", 11), bg="#8B4513", fg="#F5DEB3",
              activebackground="#A0522D", relief="raised", bd=2,
              cursor="hand2", width=20).place(x=165, y=516)

    if not parent:
        root.mainloop()

if __name__ == "__main__":
    open_leaderboard()