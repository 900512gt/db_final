# class BankController:
#     def __init__(self, model, view):
#         self.model = model
#         self.view = view
#         self.view.controller = self
#         self.current_user_id = None
#         self.current_user_accounts = []

#     def show_login_form(self):
#         self.current_user_id = None
#         self.current_user_accounts = []
#         self.view.show_login_form()

#     def show_register_form(self):
#         self.view.show_register_form()

#     def login(self, phone, email):
#         phone = (phone or "").strip()
#         email = (email or "").strip()
#         if not phone or not email:
#             self.view.show_error("錯誤", "請輸入帳號與密碼")
#             return

#         customer_id = self.model.get_customer_id_by_login(phone, email)
#         if not customer_id:
#             self.view.show_error("錯誤", "帳號不存在，請先註冊")
#             return

#         self.current_user_id = customer_id
#         self.current_user_accounts = self.model.get_accounts_by_customer(customer_id)
#         self.view.show_menu_interface()

#     def submit_registration(self, name, phone, email):
#         name = (name or "").strip()
#         phone = (phone or "").strip()
class BankController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.view.controller = self
        self.current_user_id = None
        self.current_user_accounts = []

    def show_login_form(self):
        self.current_user_id = None
        self.current_user_accounts = []
        self.view.show_login_form()

    def show_register_form(self):
        self.view.show_register_form()

    def login(self, phone, email):
        phone = (phone or "").strip()
        email = (email or "").strip()
        if not phone or not email:
            self.view.show_error("錯誤", "請輸入帳號與密碼")
            return

        customer_id = self.model.get_customer_id_by_login(phone, email)
        if not customer_id:
            self.view.show_error("錯誤", "帳號不存在，請先註冊")
            return

        self.current_user_id = customer_id
        self.current_user_accounts = self.model.get_accounts_by_customer(customer_id)
        self.view.show_menu_interface()

    def submit_registration(self, name, phone, email):
        name = (name or "").strip()
        phone = (phone or "").strip()
        email = (email or "").strip()
        if not name or not phone or not email:
            self.view.show_error("錯誤", "請完整輸入所有欄位")
            return

        if self.model.customer_exists_by_phone_or_email(phone, email):
            self.view.show_error("錯誤", "此電話或電子郵件已註冊")
            return

        customer_id, account_id = self.model.create_customer_and_default_account(name, phone, email)
        self.current_user_id = customer_id
        self.current_user_accounts = [account_id]
        self.view.show_info("註冊成功", f"歡迎 {name}，您的帳戶編號為 {account_id}")
        self.view.show_menu_interface()

    def show_menu_interface(self):
        self.view.show_menu_interface()

    def show_balance(self):
        balances = []
        for acc in self.current_user_accounts:
            balances.append((acc, self.model.get_balance(acc)))
        self.view.show_balance(balances)

    def show_deposit(self):
        self.view.show_deposit(self.current_user_accounts[0])

    def deposit(self, amt_str):
        amt_str = (amt_str or "").strip()
        if not amt_str.replace(".", "", 1).isdigit():
            self.view.show_error("錯誤", "請輸入正確金額")
            return
        amount = float(amt_str)
        if amount <= 0:
            self.view.show_error("錯誤", "金額必須大於 0")
            return

        self.model.deposit(self.current_user_accounts[0], amount, note="GUI存款")
        self.view.show_info("成功", "存款成功")
        self.view.show_menu_interface()

    def show_transfer(self):
        self.view.show_transfer(self.current_user_accounts[0])

    def transfer(self, to_acc_str, amt_str):
        to_acc_str = (to_acc_str or "").strip()
        amt_str = (amt_str or "").strip()
        if not to_acc_str.isdigit() or not amt_str.replace(".", "", 1).isdigit():
            self.view.show_error("錯誤", "請輸入正確資料")
            return
        amount = float(amt_str)
        if amount <= 0:
            self.view.show_error("錯誤", "金額必須大於 0")
            return

        self.model.transfer(self.current_user_accounts[0], int(to_acc_str), amount, note="GUI轉帳")
        self.view.show_info("成功", "轉帳成功")
        self.view.show_menu_interface()

    def show_query(self):
        lines = []
        for acc in self.current_user_accounts:
            rows = self.model.get_transactions_for_account(acc)
            for r in rows:
                tx_type = r["tx_type"]
                from_acc = r["from_account"]
                to_acc = r["to_account"]
                amount = r["amount"]
                if tx_type == "deposit" and to_acc == acc:
                    lines.append(f"帳戶 {acc} 存款 {amount} 元")
                elif tx_type == "transfer":
                    if from_acc == acc:
                        lines.append(f"帳戶 {acc} 轉出 {amount} 元 給帳戶 {to_acc}")
                    elif to_acc == acc:
                        lines.append(f"帳戶 {acc} 收到來自帳戶 {from_acc} 的轉帳 {amount} 元")
        self.view.show_query(lines)
    def show_withdraw(self):
        self.view.show_withdraw(self.current_user_accounts[0])

    def withdraw(self, amt_str):
        amt_str = (amt_str or "").strip()
        if not amt_str.replace(".", "", 1).isdigit():
            self.view.show_error("錯誤", "請輸入正確金額")
            return

        amount = float(amt_str)
        if amount <= 0:
            self.view.show_error("錯誤", "金額必須大於 0")
            return

        try:
            self.model.withdraw(self.current_user_accounts[0], amount, note="GUI提款")
            self.view.show_info("成功", "提款成功")
            self.view.show_menu_interface()
        except Exception as e:
            # 這裡就會顯示「餘額不足」
            self.view.show_error("錯誤", str(e))



