# controller.py
from tkinter import messagebox

class BankController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.view.controller = self

        self.current_user_id = None
        self.current_user_accounts = []

    def on_login(self, phone, email):
        phone = (phone or "").strip()
        email = (email or "").strip()

        if not phone or not email:
            messagebox.showerror("錯誤", "請輸入帳號與密碼")
            return

        messagebox.showinfo("提示", f"登入成功（暫時假資料）\nphone={phone}\nemail={email}")
        self.view.show_menu()

    def on_go_register(self):
        self.view.show_register()

    def on_logout(self):
        self.current_user_id = None
        self.current_user_accounts = []
        self.view.show_login()


