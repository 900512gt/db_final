import tkinter as tk
from tkinter import messagebox

class BankView:
    def __init__(self, root):
        self.root = root
        self.controller = None

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_error(self, title, msg):
        messagebox.showerror(title, msg)

    def show_info(self, title, msg):
        messagebox.showinfo(title, msg)

    def show_login_form(self):
        self.clear_window()
        tk.Label(self.root, text="請輸入電話(帳號)與電子郵件(密碼)").pack(pady=10)

        entry_login_acc = tk.Entry(self.root)
        entry_login_acc.pack()

        entry_login_pwd = tk.Entry(self.root)
        entry_login_pwd.pack()

        tk.Button(
            self.root, text="登入",
            command=lambda: self.controller.login(entry_login_acc.get(), entry_login_pwd.get())
        ).pack(pady=5)

        tk.Button(
            self.root, text="註冊新帳戶",
            command=self.controller.show_register_form
        ).pack()

    def show_register_form(self):
        self.clear_window()
        tk.Label(self.root, text="註冊新使用者").pack(pady=10)

        tk.Label(self.root, text="姓名").pack()
        entry_name = tk.Entry(self.root)
        entry_name.pack()

        tk.Label(self.root, text="電話").pack()
        entry_phone = tk.Entry(self.root)
        entry_phone.pack()

        tk.Label(self.root, text="電子郵件").pack()
        entry_email = tk.Entry(self.root)
        entry_email.pack()

        tk.Button(
            self.root, text="提交註冊",
            command=lambda: self.controller.submit_registration(
                entry_name.get(), entry_phone.get(), entry_email.get()
            )
        ).pack(pady=10)

        tk.Button(
            self.root, text="返回登入頁",
            command=self.controller.show_login_form
        ).pack()

    def show_menu_interface(self):
        self.clear_window()
        tk.Label(self.root, text="請選擇功能").pack(pady=10)
        tk.Button(self.root, text="查詢帳戶餘額", command=self.controller.show_balance).pack(fill='x')
        tk.Button(self.root, text="存款", command=self.controller.show_deposit).pack(fill='x')
        tk.Button(self.root, text="轉帳", command=self.controller.show_transfer).pack(fill='x')
        tk.Button(self.root, text="提款", command=self.controller.show_withdraw).pack(fill='x')
        tk.Button(self.root, text="查詢交易紀錄", command=self.controller.show_query).pack(fill='x')
        tk.Button(self.root,text="登出",fg="red",command=self.controller.logout).pack(fill='x', pady=10)
        
    def show_balance(self, balances):
        self.clear_window()
        tk.Label(self.root, text="帳戶餘額查詢").pack()
        for acc, bal in balances:
            tk.Label(self.root, text=f"帳戶 {acc} 餘額：{bal} 元").pack()
        tk.Button(self.root, text="返回選單", command=self.controller.show_menu_interface).pack(pady=10)

    def show_deposit(self, account_id):
        self.clear_window()
        tk.Label(self.root, text=f"存款 - 帳戶: {account_id}").pack()
        entry_deposit_amt = tk.Entry(self.root)
        entry_deposit_amt.pack()
        tk.Button(self.root, text="確認存款", command=lambda: self.controller.deposit(entry_deposit_amt.get())).pack()
        tk.Button(self.root, text="返回選單", command=self.controller.show_menu_interface).pack(pady=10)

    def show_transfer(self, from_account_id):
        self.clear_window()
        tk.Label(self.root, text=f"轉帳 - 從帳戶 {from_account_id} 轉出").pack()

        tk.Label(self.root, text="收款帳戶編號").pack()
        entry_to = tk.Entry(self.root)
        entry_to.pack()

        tk.Label(self.root, text="金額").pack()
        entry_amt = tk.Entry(self.root)
        entry_amt.pack()

        tk.Button(self.root, text="確認轉帳", command=lambda: self.controller.transfer(entry_to.get(), entry_amt.get())).pack()
        tk.Button(self.root, text="返回選單", command=self.controller.show_menu_interface).pack(pady=10)

    def show_query(self, lines):
        self.clear_window()
        tk.Label(self.root, text="交易紀錄查詢結果：").pack()
        text_result = tk.Text(self.root, height=15, width=70)
        text_result.pack()
        for line in lines:
            text_result.insert(tk.END, line + "\n")
        tk.Button(self.root, text="返回選單", command=self.controller.show_menu_interface).pack(pady=10)

    def show_withdraw(self, account_id):
        self.clear_window()
        tk.Label(self.root, text=f"提款 - 帳戶: {account_id}").pack()

        entry_withdraw_amt = tk.Entry(self.root)
        entry_withdraw_amt.pack()

        tk.Button(
            self.root, text="確認提款",
            command=lambda: self.controller.withdraw(entry_withdraw_amt.get())
        ).pack()

        tk.Button(
            self.root, text="返回選單",
            command=self.controller.show_menu_interface
    ).pack(pady=10)
