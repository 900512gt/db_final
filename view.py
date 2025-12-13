import tkinter as tk

class BankView:
    def __init__(self, root):
        self.root = root
        self.controller = None

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear()
        tk.Label(self.root, text="MVC Skeleton - Login").pack(pady=20)
