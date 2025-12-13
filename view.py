# view.py
import tkinter as tk
from tkinter import messagebox

class BankView:
    def __init__(self, root):
        self.root = root
        self.controller = None

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear()
        tk.Label(self.root, text="登入").pack(pady=10)

        tk.Label(self.root, text="電話(帳號)").pack()
        phone_entry = tk.Entry(self.root)
        phone_entry.pack()

        tk.Label(self.root, text="電子郵件(密碼)").pack()
        email_entry = tk.Entry(self.root)
        email_entry.pack()

        tk.Button(
            self.root,
            text="登入",
            command=lambda: self.controller.on_login(phone_entry.get(), email_entry.get())
        ).pack(pady=5)

        tk.Button(
            self.root,
            text="註冊新帳戶",
            command=self.controller.on_go_register
        ).pack()

    def show_menu(self):
        self.clear()
        tk.Label(self.root, text="主選單（MVC骨架）").pack(pady=10)

        tk.Button(self.root, text="登出", command=self.controller.on_logout).pack(fill="x", pady=5)

    def show_register(self):
        self.clear()
        tk.Label(self.root, text="註冊（MVC骨架）").pack(pady=10)
        tk.Button(self.root, text="返回登入", command=self.show_login).pack(fill="x")

