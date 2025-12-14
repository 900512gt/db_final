import streamlit as st

# ===== View =====
class BankWebView:
    def __init__(self, controller):
        self.controller = controller

    # ===== 訊息 =====
    def show_error(self, msg):
        st.error(msg)

    def show_info(self, msg):
        st.success(msg)

    # ===== 登入 =====
    def show_login_form(self):
        st.markdown("<h1 style='text-align:center; color:#4B79A1;'>🏦 銀行帳戶系統</h1>", unsafe_allow_html=True)
        st.write("---")
        with st.form("login_form"):
            phone = st.text_input("電話（帳號）", max_chars=20)
            email = st.text_input("電子郵件（密碼）", type="password")
            submitted = st.form_submit_button("登入")
            if submitted:
                self.controller.login(phone, email)

        if st.button("註冊新帳戶"):
            st.session_state.page = "register"
            st.rerun()

    # ===== 註冊 =====
    def show_register_form(self):
        st.markdown("<h2 style='text-align:center; color:#4B79A1;'>📝 註冊新使用者</h2>", unsafe_allow_html=True)
        st.write("---")
        with st.form("register_form"):
            name = st.text_input("姓名")
            phone = st.text_input("電話")
            email = st.text_input("電子郵件")
            submitted = st.form_submit_button("提交註冊")
            if submitted:
                self.controller.submit_registration(name, phone, email)

        if st.button("返回登入頁"):
            st.session_state.page = "login"
            st.rerun()

    # ===== 主選單 =====
    def show_menu_interface(self):

        # --- 初始化 state ---
        if "confirm_logout" not in st.session_state:
            st.session_state.confirm_logout = False

        # ★ 關鍵：在 radio 出現前處理 reset
        if st.session_state.get("reset_menu", False):
            st.session_state.menu_radio = "查詢餘額"
            st.session_state.reset_menu = False

        if "menu_radio" not in st.session_state:
            st.session_state.menu_radio = "查詢餘額"

        st.sidebar.markdown("## 🏦 銀行系統")
        st.sidebar.markdown(
            f"### 👤 帳戶：{self.controller.current_user_accounts[0]}"
        )

        menu = st.sidebar.radio(
            "功能選單",
            ["查詢餘額", "存款", "提款", "轉帳", "交易紀錄", "登出"],
            key="menu_radio"
        )

        # --- 登出確認 ---
        if menu == "登出":
            st.session_state.confirm_logout = True

        if st.session_state.confirm_logout:
            self.show_logout_confirm()
            return

        # --- 功能頁 ---
        if menu == "查詢餘額":
            self.controller.show_balance()
        elif menu == "存款":
            self.controller.show_deposit()
        elif menu == "提款":
            self.controller.show_withdraw()
        elif menu == "轉帳":
            self.controller.show_transfer()
        elif menu == "交易紀錄":
            self.controller.show_query()

    # ===== 登出確認 =====
    def show_logout_confirm(self):
        st.warning("⚠️ 是否確定要登出？")
        col1, col2 = st.columns(2)

        with col1:
            if st.button("✅ 確認登出"):
                self.controller.logout()
                st.session_state.confirm_logout = False
                st.rerun()

        with col2:
            if st.button("❌ 取消"):
                st.session_state.confirm_logout = False
                # ★ 不碰 menu_radio
                st.session_state.reset_menu = True
                st.rerun()

    # ===== 餘額 =====
    def show_balance(self, balances):
        st.markdown("<h2 style='color:#4B79A1;'>💰 帳戶餘額</h2>", unsafe_allow_html=True)
        for acc, bal in balances:
            st.info(f"帳戶 {acc}：{bal} 元")

    # ===== 存款 =====
    def show_deposit(self, account_id):
        st.markdown(f"<h2 style='color:#4B79A1;'>➕ 存款 - 帳戶 {account_id}</h2>", unsafe_allow_html=True)
        amt = st.text_input("存款金額")
        if st.button("確認存款"):
            self.controller.deposit(amt)

    # ===== 提款 =====
    def show_withdraw(self, account_id):
        st.markdown(f"<h2 style='color:#4B79A1;'>➖ 提款 - 帳戶 {account_id}</h2>", unsafe_allow_html=True)
        amt = st.text_input("提款金額")
        if st.button("確認提款"):
            self.controller.withdraw(amt)

    # ===== 轉帳 =====
    def show_transfer(self, from_account_id):
        st.markdown(f"<h2 style='color:#4B79A1;'>🔄 轉帳 - 從帳戶 {from_account_id}</h2>", unsafe_allow_html=True)
        to_acc = st.text_input("收款帳戶編號")
        amt = st.text_input("轉帳金額")
        if st.button("確認轉帳"):
            self.controller.transfer(to_acc, amt)

    # ===== 交易紀錄 =====
    def show_query(self, lines):
        st.markdown("<h2 style='color:#4B79A1;'>📜 交易紀錄</h2>", unsafe_allow_html=True)
        if not lines:
            st.info("目前沒有交易紀錄")
        else:
            for line in lines:
                st.text(line)
