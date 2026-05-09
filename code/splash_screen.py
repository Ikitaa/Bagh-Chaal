import tkinter as tk


def run_splash():
    """
    Creates the ONE persistent root window.
    After 3 seconds, hands it to main_page — no destroy, no flicker.
    """
    root = tk.Tk()
    root.title("Bagh-Chaal")
    root.geometry("500x350")
    root.configure(bg="#2C1810")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=500, height=350, bg="#2C1810", highlightthickness=0)
    canvas.pack()

    canvas.create_rectangle(15, 15, 485, 335, outline="#C8A951", width=3)
    canvas.create_rectangle(22, 22, 478, 328, outline="#8B6914", width=1)

    canvas.create_text(250, 120, text="BAGH-CHAAL",
                       font=("Georgia", 38, "bold"), fill="#C8A951")
    canvas.create_text(250, 165, text="बाघ-चाल",
                       font=("Arial", 18), fill="#E8C97A")
    canvas.create_text(250, 205, text="Traditional Nepali Board Game",
                       font=("Arial", 13, "italic"), fill="#A07840")
    canvas.create_text(250, 255, text="🐯  vs  🐐",
                       font=("Arial", 22), fill="#C8A951")
    canvas.create_text(250, 305, text="Loading...",
                       font=("Arial", 10), fill="#8B6914")

    def go_to_main():
        # Don't destroy — pass root straight into main_page
        import main_page
        main_page.open_main_page(existing_root=root)

    root.after(3000, go_to_main)
    root.mainloop()

# Support both direct run and module import
if __name__ == "__main__":
    run_splash()

# Legacy: if something calls open_main_page at module level
root = None