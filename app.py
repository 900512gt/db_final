import streamlit as st
from model import BankModel
from controller import BankController
from view import BankWebView

def init_session_state():
    # 頁面控制
    if "page" not in st.session_state:
        st.session_state.page = "login"
    # 登出確認
    if "confirm_logout" not in st.session_state:
        st.session_state.confirm_logout = False
    # 主選單選擇
    if "menu_radio" not in st.session_state:
        st.session_state.menu_radio = "查詢餘額"
    # 按鈕旗標
    if "deposit_clicked" not in st.session_state:
        st.session_state.deposit_clicked = False
    if "withdraw_clicked" not in st.session_state:
        st.session_state.withdraw_clicked = False
    if "transfer_clicked" not in st.session_state:
        st.session_state.transfer_clicked = False

    # 初始化 model/controller/view
    if "model" not in st.session_state:
        st.session_state.model = BankModel("bank.db")
        st.session_state.model.init_db()
    if "controller" not in st.session_state:
        st.session_state.controller = BankController(st.session_state.model, None)
    if "view" not in st.session_state:
        st.session_state.view = BankWebView(st.session_state.controller)
        st.session_state.controller.view = st.session_state.view

def main():
    st.set_page_config(page_title="銀行系統", page_icon="🏦", layout="wide")
    init_session_state()

    view = st.session_state.view
    controller = st.session_state.controller

    # 根據 page 顯示畫面
    if st.session_state.page == "login":
        view.show_login_form()
    elif st.session_state.page == "register":
        view.show_register_form()
    elif st.session_state.page == "menu":
        view.show_menu_interface()

if __name__ == "__main__":
    main()
