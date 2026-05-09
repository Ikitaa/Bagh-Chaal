import tkinter as tk


def open_how_to_play(parent=None):
    # Use Toplevel if a parent exists (no flicker), else standalone Tk
    if parent:
        root = tk.Toplevel(parent)
        root.grab_set()   # make it modal
    else:
        root = tk.Tk()

    root.title("Bagh-Chaal - How to Play")
    root.resizable(True, True)
    root.configure(bg="#2C1810")

    root.update_idletasks()
    SW = root.winfo_screenwidth()
    SH = root.winfo_screenheight()
    CW = min(680, int(SW * 0.80))
    CH = min(780, int(SH * 0.88))
    root.geometry(f"{CW}x{CH}")
    root.minsize(480, 560)

    TOP_H   = int(CH * 0.10)
    NAV_H   = int(CH * 0.08)
    DESC_H  = int(CH * 0.14)
    BOARD_H = CH - TOP_H - DESC_H - NAV_H

    TIGER_FILL  = "#C82828"; TIGER_LIGHT = "#F05050"; TIGER_DARK = "#8C1010"
    GOAT_FILL   = "#1E8C1E"; GOAT_LIGHT  = "#46B446"; GOAT_DARK  = "#0A5A0A"
    BOARD_CLR   = "#CDA864"; LINE_CLR    = "#503210"; DOT_CLR    = "#503210"
    SELECT_CLR  = "#FFD700"; VALID_CLR   = "#64E664"
    GOLD = "#C8A951"; CREAM = "#F5DEB3"; DIM = "#A07840"
    BG   = "#2C1810"; PANEL = "#1A0D06"

    CELL   = min(int((CW - 80) / 5), int((BOARD_H - 40) / 5))
    CELL   = max(40, CELL)
    BOARD_W_PX = CELL * 4
    BOARD_X    = (CW - BOARD_W_PX) // 2
    BOARD_Y    = TOP_H + (BOARD_H - BOARD_W_PX) // 2
    PR         = max(8, int(CELL * 0.18))

    root.grid_rowconfigure(1, weight=1)
    root.grid_columnconfigure(0, weight=1)

    top_frame = tk.Frame(root, bg=BG, height=TOP_H)
    top_frame.grid(row=0, column=0, sticky="ew")
    top_frame.grid_propagate(False)

    board_canvas = tk.Canvas(root, bg=BG, highlightthickness=0)
    board_canvas.grid(row=1, column=0, sticky="nsew")

    desc_frame = tk.Frame(root, bg=PANEL, height=DESC_H)
    desc_frame.grid(row=2, column=0, sticky="ew")
    desc_frame.grid_propagate(False)

    nav_frame = tk.Frame(root, bg=BG, height=NAV_H)
    nav_frame.grid(row=3, column=0, sticky="ew")
    nav_frame.grid_propagate(False)

    title_var = tk.StringVar(value="")
    step_var  = tk.StringVar(value="")

    tk.Label(top_frame, textvariable=title_var,
             font=("Georgia", max(13, CW//38), "bold"),
             bg=BG, fg=GOLD).place(relx=0.5, rely=0.35, anchor="center")
    tk.Label(top_frame, textvariable=step_var,
             font=("Georgia", max(9, CW//60)),
             bg=BG, fg=DIM).place(relx=0.96, rely=0.35, anchor="e")

    dot_canvas = tk.Canvas(top_frame, bg=BG, highlightthickness=0, height=14, width=CW)
    dot_canvas.place(relx=0.5, rely=0.80, anchor="center")

    tk.Frame(desc_frame, bg=GOLD, height=1).pack(fill="x")
    desc_label = tk.Label(
        desc_frame, text="", wraplength=CW-40,
        font=("Georgia", max(9, CW//56)),
        bg=PANEL, fg=CREAM, justify="center", padx=16, pady=6
    )
    desc_label.pack(expand=True, fill="both")
    tk.Frame(desc_frame, bg=GOLD, height=1).pack(fill="x")

    state = {"step": 0, "anim_id": None, "frame": 0}

    def go_back_menu():
        if state["anim_id"]:
            root.after_cancel(state["anim_id"])
        root.destroy()

    def next_step():
        if state["step"] < len(steps) - 1:
            state["step"] += 1
            load_step()

    def prev_step():
        if state["step"] > 0:
            state["step"] -= 1
            load_step()

    BF = ("Georgia", max(9, CW//58), "bold")
    nav_frame.grid_columnconfigure((0,1,2,3,4), weight=1)

    btn_menu = tk.Button(nav_frame, text="⬅  Close",   command=go_back_menu,
                         font=BF, bg="#5C3A1E", fg=CREAM,
                         activebackground="#7A4E2D", relief="raised", bd=2, cursor="hand2")
    btn_prev = tk.Button(nav_frame, text="◀  Prev",    command=prev_step,
                         font=BF, bg="#8B4513", fg=CREAM,
                         activebackground="#A0522D", relief="raised", bd=2, cursor="hand2")
    btn_next = tk.Button(nav_frame, text="Next  ▶",    command=next_step,
                         font=BF, bg="#8B4513", fg=CREAM,
                         activebackground="#A0522D", relief="raised", bd=2, cursor="hand2")

    btn_menu.grid(row=0, column=0, padx=10, pady=6, sticky="ew")
    btn_prev.grid(row=0, column=2, padx=10, pady=6, sticky="ew")
    btn_next.grid(row=0, column=4, padx=10, pady=6, sticky="ew")

    def gx(c): return BOARD_X + c * CELL
    def gy(r): return BOARD_Y + r * CELL

    DIAG = list(set(tuple(sorted([a,b])) for a,b in [
        ((0,0),(2,2)), ((0,4),(2,2)), ((4,0),(2,2)), ((4,4),(2,2)),
        ((0,0),(4,4)), ((0,4),(4,0)),
        ((0,2),(2,0)), ((0,2),(2,4)), ((4,2),(2,0)), ((4,2),(2,4)),
        ((2,0),(4,2)), ((2,4),(4,2)),
    ]))

    def draw_tiger(x, y, r=None, tag="piece"):
        r = r or PR
        board_canvas.create_oval(x-r, y-r, x+r, y+r, fill=TIGER_FILL, outline=TIGER_DARK, width=2, tags=tag)
        board_canvas.create_oval(x-int(r*.65), y-int(r*.65), x+int(r*.65), y+int(r*.65),
                                 fill=TIGER_LIGHT, outline="", tags=tag)
        er, eo = max(2, r//6), int(r*.32)
        for dx in [-eo, eo]:
            board_canvas.create_oval(x+dx-er, y-int(r*.2)-er, x+dx+er, y-int(r*.2)+er,
                                     fill="#FFD700", outline="", tags=tag)
            board_canvas.create_oval(x+dx-max(1,r//12), y-int(r*.2)-max(1,r//12),
                                     x+dx+max(1,r//12), y-int(r*.2)+max(1,r//12),
                                     fill="black", outline="", tags=tag)
        for i in range(3):
            sx = x - int(r*.30) + i*int(r*.30)
            board_canvas.create_line(sx, y-int(r*.55), sx+int(r*.12), y+int(r*.55),
                                     fill=TIGER_DARK, width=1, tags=tag)

    def draw_goat(x, y, r=None, tag="piece"):
        r = r or PR
        board_canvas.create_oval(x-r, y-r, x+r, y+r, fill=GOAT_FILL, outline=GOAT_DARK, width=2, tags=tag)
        board_canvas.create_oval(x-int(r*.65), y-int(r*.65), x+int(r*.65), y+int(r*.65),
                                 fill=GOAT_LIGHT, outline="", tags=tag)
        er, eo = max(2, r//6), int(r*.30)
        ho = int(r*.28)
        board_canvas.create_line(x-ho, y-int(r*.45), x-ho-int(r*.20), y-int(r*.80),
                                 fill=GOAT_DARK, width=2, tags=tag)
        board_canvas.create_line(x+ho, y-int(r*.45), x+ho+int(r*.20), y-int(r*.80),
                                 fill=GOAT_DARK, width=2, tags=tag)
        for dx in [-eo, eo]:
            board_canvas.create_oval(x+dx-er, y-int(r*.15)-er, x+dx+er, y-int(r*.15)+er,
                                     fill="white", outline="", tags=tag)
            board_canvas.create_oval(x+dx-max(1,r//12), y-int(r*.15)-max(1,r//12),
                                     x+dx+max(1,r//12), y-int(r*.15)+max(1,r//12),
                                     fill="black", outline="", tags=tag)
        board_canvas.create_line(x, y+int(r*.45), x, y+int(r*.75), fill=GOAT_DARK, width=2, tags=tag)

    def draw_board(tag="board"):
        pad = max(16, CELL // 4)
        board_canvas.create_rectangle(BOARD_X-pad, BOARD_Y-pad,
                                      BOARD_X+4*CELL+pad, BOARD_Y+4*CELL+pad,
                                      fill=BOARD_CLR, outline=LINE_CLR, width=2, tags=tag)
        for i in range(5):
            board_canvas.create_line(gx(i), gy(0), gx(i), gy(4), fill=LINE_CLR, width=2, tags=tag)
            board_canvas.create_line(gx(0), gy(i), gx(4), gy(i), fill=LINE_CLR, width=2, tags=tag)
        for (r1,c1),(r2,c2) in DIAG:
            board_canvas.create_line(gx(c1), gy(r1), gx(c2), gy(r2), fill=LINE_CLR, width=2, tags=tag)
        for r in range(5):
            for c in range(5):
                board_canvas.create_oval(gx(c)-3, gy(r)-3, gx(c)+3, gy(r)+3,
                                         fill=DOT_CLR, outline="", tags=tag)

    def step0_draw():
        draw_board()

    def step1_draw():
        draw_board()
        for r,c in [(0,0),(0,4),(4,0),(4,4)]:
            board_canvas.create_oval(gx(c)-PR-6, gy(r)-PR-6, gx(c)+PR+6, gy(r)+PR+6,
                                     outline=SELECT_CLR, width=3, tags="piece")
            draw_tiger(gx(c), gy(r))

    def step2_draw():
        draw_board()
        for r,c in [(0,0),(0,4),(4,0),(4,4)]:
            draw_tiger(gx(c), gy(r))
        for r,c in [(0,1),(0,2),(0,3),(1,1),(1,2),(2,1)]:
            draw_goat(gx(c), gy(r))
        f = state["frame"]
        if (f // 15) % 2 == 0:
            board_canvas.create_oval(gx(2)-PR-5, gy(2)-PR-5, gx(2)+PR+5, gy(2)+PR+5,
                                     outline=VALID_CLR, width=3, dash=(4,2), tags="piece")
            draw_goat(gx(2), gy(2))
        board_canvas.create_text(gx(2), gy(2)-PR-14, text="← place here",
                                 font=("Arial", max(8,PR-2), "italic"), fill=VALID_CLR, tags="piece")

    def step3_draw():
        draw_board()
        for r,c in [(0,0),(0,4),(4,0),(4,4)]:
            draw_tiger(gx(c), gy(r))
        f    = state["frame"] % 60
        frac = f / 59.0
        if (state["frame"] // 60) % 2 == 0:
            tx, ty = gx(0) + int(frac * CELL), gy(0)
        else:
            tx, ty = gx(1) - int(frac * CELL), gy(0)
        board_canvas.create_oval(gx(0)-PR-6, gy(0)-PR-6, gx(0)+PR+6, gy(0)+PR+6,
                                 outline=SELECT_CLR, width=3, tags="piece")
        for r2,c2 in [(0,1),(1,0),(1,1)]:
            board_canvas.create_oval(gx(c2)-PR//2, gy(r2)-PR//2, gx(c2)+PR//2, gy(r2)+PR//2,
                                     fill=VALID_CLR, outline="", tags="piece")
        draw_tiger(tx, ty)
        board_canvas.create_text(gx(0), gy(0)-PR-14, text="moving →",
                                 font=("Arial", max(8,PR-2), "italic"), fill=GOLD, tags="piece")

    def step4_draw():
        draw_board()
        f    = state["frame"] % 90
        frac = min(f / 44.0, 1.0)
        if f < 45:
            tx = gx(0) + int(frac * 2 * CELL)
            board_canvas.create_oval(gx(0)-PR-6, gy(2)-PR-6, gx(0)+PR+6, gy(2)+PR+6,
                                     outline=SELECT_CLR, width=3, tags="piece")
            if f > 10:
                draw_goat(gx(1), gy(2))
            draw_tiger(tx, gy(2))
            board_canvas.create_line(gx(0)+PR+4, gy(2), gx(2)-PR-4, gy(2),
                                     arrow="last", fill=SELECT_CLR, width=2, tags="piece")
            board_canvas.create_text(gx(1), gy(2)-PR-14, text="JUMP!",
                                     font=("Georgia", max(9,PR), "bold"), fill=SELECT_CLR, tags="piece")
        else:
            draw_tiger(gx(2), gy(2))
            board_canvas.create_line(gx(1)-PR//2, gy(2)-PR//2, gx(1)+PR//2, gy(2)+PR//2,
                                     fill="#FF4444", width=3, tags="piece")
            board_canvas.create_line(gx(1)+PR//2, gy(2)-PR//2, gx(1)-PR//2, gy(2)+PR//2,
                                     fill="#FF4444", width=3, tags="piece")
            board_canvas.create_text(gx(1), gy(2)+PR+14, text="captured!",
                                     font=("Arial", max(8,PR-2), "bold"), fill="#FF6666", tags="piece")

    def step5_draw():
        draw_board()
        draw_tiger(gx(0), gy(0))
        for r,c in [(0,1),(1,0),(1,1)]:
            draw_goat(gx(c), gy(r))
        f = state["frame"]
        if (f // 15) % 2 == 0:
            board_canvas.create_text(gx(0), gy(0)-PR-14, text="BLOCKED!",
                                     font=("Georgia", max(9,PR), "bold"), fill="#FF4444", tags="piece")
        for r2,c2 in [(0,4),(4,0),(4,4)]:
            draw_tiger(gx(c2), gy(r2))
            for nr,nc in [(max(0,r2-1),c2),(min(4,r2+1),c2),(r2,max(0,c2-1)),(r2,min(4,c2+1))]:
                if 0<=nr<5 and 0<=nc<5:
                    draw_goat(gx(nc), gy(nr))

    def step6_draw():
        draw_board()
        for r,c in [(0,0),(0,4),(4,0),(4,4)]:
            draw_tiger(gx(c), gy(r))
        captured = [(1,1),(1,2),(1,3),(2,1),(2,2)]
        for r,c in captured:
            s = max(6, PR//2)
            board_canvas.create_line(gx(c)-s, gy(r)-s, gx(c)+s, gy(r)+s,
                                     fill="#FF4444", width=3, tags="piece")
            board_canvas.create_line(gx(c)+s, gy(r)-s, gx(c)-s, gy(r)+s,
                                     fill="#FF4444", width=3, tags="piece")
        f = state["frame"]
        if (f // 20) % 2 == 0:
            board_canvas.create_text(gx(2), gy(2), text=f"{len(captured)}/20",
                                     font=("Georgia", max(12,PR+4), "bold"), fill=SELECT_CLR, tags="piece")

    def step7_draw():
        draw_board()
        for r,c in [(0,0),(0,4),(4,0),(4,4)]:
            draw_tiger(gx(c), gy(r))
        goats = [(0,1),(0,2),(0,3),(1,0),(1,1),(1,2),(1,3),(1,4),
                 (2,0),(2,1),(2,2),(2,3),(2,4),(3,0),(3,1),(3,2),
                 (3,3),(3,4),(4,1),(4,2)]
        for r,c in goats:
            draw_goat(gx(c), gy(r))
        sr,sc = 4,2
        board_canvas.create_oval(gx(sc)-PR-6, gy(sr)-PR-6, gx(sc)+PR+6, gy(sr)+PR+6,
                                 outline=SELECT_CLR, width=3, tags="piece")
        draw_goat(gx(sc), gy(sr))
        board_canvas.create_text(gx(sc), gy(sr)-PR-14, text="selected",
                                 font=("Arial", max(8,PR-2)), fill=SELECT_CLR, tags="piece")

    steps = [
        ("The Board",
         "Bagh-Chaal is played on a 5×5 grid. Lines connect all points — including special diagonal lines at certain intersections. Pieces can only move along these lines.",
         step0_draw, False),
        ("Tigers Start at Corners",
         "4 Tigers (red) begin at the 4 corners of the board. Tigers are the attacking side and move every single turn from the very start.",
         step1_draw, False),
        ("Placing Goats",
         "20 Goats (green) are placed one by one onto any empty point. Goats always go FIRST — place a goat, then the tiger moves. Repeat until all 20 are placed.",
         step2_draw, True),
        ("How Tigers Move",
         "Each turn a tiger moves to any adjacent empty point along a line. Green dots show valid moves. Tigers can move diagonally only where diagonal lines exist on the board.",
         step3_draw, True),
        ("Tigers Capture Goats",
         "A tiger captures a goat by JUMPING over it — the landing point must be empty. The goat is removed. Tigers must capture ALL 20 goats to win!",
         step4_draw, True),
        ("How Goats Win",
         "Goats win by blocking ALL 4 tigers so none of them can move anywhere. Cluster goats together to cut off every escape route.",
         step5_draw, True),
        ("How Tigers Win",
         "Tigers win by capturing all 20 goats. Tigers must stay spread out and mobile. A trapped tiger is very hard to rescue — so keep moving!",
         step6_draw, True),
        ("Movement Phase",
         "Once all 20 goats are placed, goats can MOVE along lines instead of placing new ones. Click a goat to select it (yellow ring), then click a valid spot to move.",
         step7_draw, False),
    ]

    def animate():
        state["frame"] += 1
        _, _, _, animated = steps[state["step"]]
        if animated:
            board_canvas.delete("piece")
            steps[state["step"]][2]()
        state["anim_id"] = root.after(40, animate)

    def load_step():
        if state["anim_id"]:
            root.after_cancel(state["anim_id"])
        state["frame"] = 0
        board_canvas.delete("board")
        board_canvas.delete("piece")

        idx = state["step"]
        title, desc, draw_fn, animated = steps[idx]

        title_var.set(title)
        step_var.set(f"Step {idx+1} / {len(steps)}")
        desc_label.config(text=desc)

        dot_canvas.delete("all")
        total = len(steps)
        dot_canvas.config(width=CW)
        for i in range(total):
            dx = CW//2 - (total-1)*12 + i*24
            col = GOLD if i == idx else "#5C3A1E"
            dot_canvas.create_oval(dx-6, 1, dx+6, 13, fill=col, outline="")

        btn_prev.config(state="normal" if idx > 0 else "disabled")
        btn_next.config(text="Next  ▶" if idx < len(steps)-1 else "Done  ✓")

        draw_fn()
        if animated:
            state["anim_id"] = root.after(40, animate)

    load_step()

    if not parent:
        root.mainloop()

if __name__ == "__main__":
    open_how_to_play()