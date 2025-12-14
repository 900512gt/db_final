import streamlit as st

class BankController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        if self.view is not None:
            self.view.controller = self
        self.current_user_id = None
        self.current_user_accounts = []

    # ===== 導頁 =====
    def show_login_form(self):
        self.current_user_id = None
        self.current_user_accounts = []
        st.session_state.page = "login"
        st.rerun()

    def show_register_form(self):
        st.session_state.page = "register"
        st.rerun()

    def show_menu_interface(self):
        st.session_state.page = "menu"
        st.session_state.reset_menu = True   # ★ 不直接動 menu_radio
        st.rerun()

    # ===== 登入 =====
    def login(self, phone, email):
        phone = (phone or "").strip()
        email = (email or "").strip()

        if not phone or not email:
            self.view.show_error("請輸入帳號與密碼")
            return

        customer_id = self.model.get_customer_id_by_login(phone, email)
        if not customer_id:
            self.view.show_error("帳號不存在，請先註冊")
            return

        self.current_user_id = customer_id
        self.current_user_accounts = self.model.get_accounts_by_customer(customer_id)

        st.session_state.page = "menu"
        st.session_state.confirm_logout = False
        st.session_state.reset_menu = True   # ★
        st.rerun()

    # ===== 登出 =====
    def logout(self):
        self.current_user_id = None
        self.current_user_accounts = []

        st.session_state.page = "login"
        st.session_state.confirm_logout = False
        st.session_state.reset_menu = True   # ★
        st.rerun()

    # ===== 註冊 =====
    def submit_registration(self, name, phone, email):
        name = (name or "").strip()
        phone = (phone or "").strip()
        email = (email or "").strip()

        if not name or not phone or not email:
            self.view.show_error("請完整輸入所有欄位")
            return

        if self.model.customer_exists_by_phone_or_email(phone, email):
            self.view.show_error("此電話或電子郵件已註冊")
            return

        customer_id, account_id = self.model.create_customer_and_default_account(
            name, phone, email
        )

        self.current_user_id = customer_id
        self.current_user_accounts = [account_id]

        self.view.show_info(f"註冊成功，您的帳戶編號為 {account_id}")

        st.session_state.page = "menu"
        st.session_state.confirm_logout = False
        st.session_state.reset_menu = True   # ★
        st.rerun()

    # ===== 帳戶操作 =====
    def show_balance(self):
        balances = [(acc, self.model.get_balance(acc)) for acc in self.current_user_accounts]
        self.view.show_balance(balances)

    # ===== 存款 =====
    def show_deposit(self):
        self.view.show_deposit(self.current_user_accounts[0])

    def deposit(self, amt_str):
        amt_str = (amt_str or "").strip()

        if not amt_str.replace(".", "", 1).isdigit() or float(amt_str) <= 0:
            self.view.show_error("請輸入正確金額")
            return

        self.model.deposit(
            self.current_user_accounts[0],
            float(amt_str),
            note="Web存款"
        )

        self.view.show_info("存款成功")
        st.session_state.reset_menu = True   # ★
        st.rerun()

    # ===== 提款 =====
    def show_withdraw(self):
        self.view.show_withdraw(self.current_user_accounts[0])

    def withdraw(self, amt_str):
        amt_str = (amt_str or "").strip()

        if not amt_str.replace(".", "", 1).isdigit() or float(amt_str) <= 0:
            self.view.show_error("請輸入正確金額")
            return

        try:
            self.model.withdraw(
                self.current_user_accounts[0],
                float(amt_str),
                note="Web提款"
            )
            self.view.show_info("提款成功")
            st.session_state.reset_menu = True   # ★
            st.rerun()
        except Exception as e:
            self.view.show_error(str(e))

    # ===== 轉帳 =====
    def show_transfer(self):
        self.view.show_transfer(self.current_user_accounts[0])

    def transfer(self, to_acc_str, amt_str):
        to_acc_str = (to_acc_str or "").strip()
        amt_str = (amt_str or "").strip()

        if (
            not to_acc_str.isdigit()
            or not amt_str.replace(".", "", 1).isdigit()
            or float(amt_str) <= 0
        ):
            self.view.show_error("請輸入正確資料")
            return

        try:
            self.model.transfer(
                self.current_user_accounts[0],
                int(to_acc_str),
                float(amt_str),
                note="Web轉帳"
            )
            self.view.show_info("轉帳成功")
            st.session_state.reset_menu = True   # ★
            st.rerun()
        except Exception as e:
            self.view.show_error(str(e))

    # ===== 交易紀錄 =====
    def show_query(self):
        lines = []
        for acc in self.current_user_accounts:
            for r in self.model.get_transactions_for_account(acc):
                tx_type = r["tx_type"]
                from_acc = r["from_account"]
                to_acc = r["to_account"]
                amount = r["amount"]

                if tx_type == "deposit" and to_acc == acc:
                    lines.append(f"帳戶 {acc} 存款 {amount} 元")
                elif tx_type == "withdraw" and from_acc == acc:
                    lines.append(f"帳戶 {acc} 提款 {amount} 元")
                elif tx_type == "transfer":
                    if from_acc == acc:
                        lines.append(f"帳戶 {acc} 轉出 {amount} 元 給帳戶 {to_acc}")
                    elif to_acc == acc:
                        lines.append(f"帳戶 {acc} 收到來自帳戶 {from_acc} 的轉帳 {amount} 元")

        self.view.show_query(lines)
