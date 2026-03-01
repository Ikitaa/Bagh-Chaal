import tkinter as tk

def open_main_page():
    root.destroy()
    import main_page
    main_page.open_main_page()

root = tk.Tk()
root.title("Bagh-Chaal")
root.geometry("500x350")
root.configure(bg="#2C1810")
root.resizable(False, False)

# Canvas for decorative border
canvas = tk.Canvas(root, width=500, height=350, bg="#2C1810", highlightthickness=0)
canvas.pack()

# Decorative border
canvas.create_rectangle(15, 15, 485, 335, outline="#C8A951", width=3)
canvas.create_rectangle(22, 22, 478, 328, outline="#8B6914", width=1)

# Title
canvas.create_text(250, 120, text="BAGH-CHAAL", font=("Georgia", 38, "bold"), fill="#C8A951")
canvas.create_text(250, 165, text="बाघ-चाल", font=("Arial", 18), fill="#E8C97A")
canvas.create_text(250, 205, text="Traditional Nepali Board Game", font=("Arial", 13, "italic"), fill="#A07840")
canvas.create_text(250, 255, text="🐯  vs  🐐", font=("Arial", 22), fill="#C8A951")
canvas.create_text(250, 305, text="Loading...", font=("Arial", 10), fill="#8B6914")

root.after(3000, open_main_page)
root.mainloop()