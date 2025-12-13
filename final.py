import tkinter as tk
from tkinter import messagebox
import sqlite3

DB_PATH = "bank.db"
current_user_id = None
current_user_accounts = []

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    db = connect_db()
    cur = db.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL UNIQUE
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        account_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        balance REAL NOT NULL DEFAULT 0,
        account_type TEXT NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_account INTEGER,
        to_account INTEGER,
        amount REAL NOT NULL,
        tx_type TEXT NOT NULL,
        tx_time TEXT NOT NULL DEFAULT (datetime('now')),
        note TEXT,
        FOREIGN KEY(from_account) REFERENCES accounts(account_id),
        FOREIGN KEY(to_account) REFERENCES accounts(account_id)
    );
    """)
    db.commit()
    db.close()

def show_login_form():
    clear_window()
    tk.Label(root, text="請輸入電話(帳號)與電子郵件(密碼)").pack(pady=10)
    global entry_login_acc, entry_login_pwd
    entry_login_acc = tk.Entry(root); entry_login_acc.pack()
    entry_login_pwd = tk.Entry(root); entry_login_pwd.pack()
    tk.Button(root, text="登入", command=login).pack(pady=5)
    tk.Button(root, text="註冊新帳戶", command=show_register_form).pack()

def login():
    global current_user_id, current_user_accounts
    account = entry_login_acc.get().strip()
    password = entry_login_pwd.get().strip()

    if not account or not password:
        messagebox.showerror("錯誤", "請輸入帳號與密碼")
        return

    db = connect_db()
    cursor = db.cursor()
    cursor.execute("SELECT customer_id FROM customers WHERE phone = ? AND email = ?", (account, password))
    user = cursor.fetchone()
    if not user:
        messagebox.showerror("錯誤", "帳號不存在，請先註冊")
        db.close()
        return

    current_user_id = user[0]
    cursor.execute("SELECT account_id FROM accounts WHERE customer_id = ?", (current_user_id,))
    accounts = cursor.fetchall()
    current_user_accounts = [row[0] for row in accounts]
    db.close()
    show_menu_interface()

def show_register_form():
    clear_window()
    tk.Label(root, text="註冊新使用者").pack(pady=10)
    global entry_name, entry_phone, entry_email
    tk.Label(root, text="姓名").pack()
    entry_name = tk.Entry(root); entry_name.pack()
    tk.Label(root, text="電話").pack()
    entry_phone = tk.Entry(root); entry_phone.pack()
    tk.Label(root, text="電子郵件").pack()
    entry_email = tk.Entry(root); entry_email.pack()
    tk.Button(root, text="提交註冊", command=submit_registration).pack(pady=10)
    tk.Button(root, text="返回登入頁", command=show_login_form).pack()

def submit_registration():
    global current_user_id, current_user_accounts
    name = entry_name.get().strip()
    phone = entry_phone.get().strip()
    email = entry_email.get().strip()

    if not name or not phone or not email:
        messagebox.showerror("錯誤", "請完整輸入所有欄位")
        return

    db = connect_db()
    cursor = db.cursor()

    cursor.execute("SELECT customer_id FROM customers WHERE phone = ? OR email = ?", (phone, email))
    if cursor.fetchone():
        messagebox.showerror("錯誤", "此電話或電子郵件已註冊")
        db.close()
        return

    try:
        db.execute("BEGIN")
        cursor.execute("INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
        current_user_id = cursor.lastrowid

        cursor.execute("INSERT INTO accounts (customer_id, balance, account_type, status) VALUES (?, ?, ?, ?)",
                       (current_user_id, 0, 'saving', 'active'))
        db.commit()

        cursor.execute("SELECT account_id FROM accounts WHERE customer_id = ?", (current_user_id,))
        accounts = cursor.fetchall()
        current_user_accounts = [row[0] for row in accounts]

        messagebox.showinfo("註冊成功", f"歡迎 {name}，您的帳戶編號為 {current_user_accounts[0]}")
        show_menu_interface()
    except Exception as e:
        db.rollback()
        messagebox.showerror("錯誤", str(e))
    finally:
        db.close()

def show_menu_interface():
    clear_window()
    tk.Label(root, text="請選擇功能").pack(pady=10)
    tk.Button(root, text="查詢帳戶餘額", command=show_balance).pack(fill='x')
    tk.Button(root, text="存款", command=show_deposit).pack(fill='x')
    tk.Button(root, text="轉帳", command=show_transfer).pack(fill='x')
    tk.Button(root, text="查詢交易紀錄", command=show_query).pack(fill='x')

def show_balance():
    clear_window()
    tk.Label(root, text="帳戶餘額查詢").pack()
    db = connect_db()
    cursor = db.cursor()
    for acc in current_user_accounts:
        cursor.execute("SELECT balance FROM accounts WHERE account_id = ?", (acc,))
        row = cursor.fetchone()
        balance = row[0] if row else 0
        tk.Label(root, text=f"帳戶 {acc} 餘額：{balance} 元").pack()
    db.close()
    tk.Button(root, text="返回選單", command=show_menu_interface).pack(pady=10)

def show_deposit():
    clear_window()
    tk.Label(root, text=f"存款 - 帳戶: {current_user_accounts[0]}").pack()
    global entry_deposit_amt
    entry_deposit_amt = tk.Entry(root)
    entry_deposit_amt.pack()
    tk.Button(root, text="確認存款", command=deposit).pack()
    tk.Button(root, text="返回選單", command=show_menu_interface).pack(pady=10)

def deposit():
    acc = current_user_accounts[0]
    amt = entry_deposit_amt.get().strip()
    if not amt.replace('.', '', 1).isdigit():
        messagebox.showerror("錯誤", "請輸入正確金額")
        return
    amt_val = float(amt)
    if amt_val <= 0:
        messagebox.showerror("錯誤", "金額必須大於 0")
        return

    db = connect_db()
    cursor = db.cursor()
    try:
        db.execute("BEGIN IMMEDIATE")
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE account_id = ?", (amt_val, acc))
        cursor.execute("INSERT INTO transactions (to_account, amount, tx_type, note) VALUES (?, ?, 'deposit', 'GUI存款')",
                       (acc, amt_val))
        db.commit()
        messagebox.showinfo("成功", "存款成功")
        show_menu_interface()
    except Exception as e:
        db.rollback()
        messagebox.showerror("錯誤", str(e))
    finally:
        db.close()

def show_transfer():
    clear_window()
    tk.Label(root, text=f"轉帳 - 從帳戶 {current_user_accounts[0]} 轉出").pack()
    global entry_to, entry_amt
    tk.Label(root, text="收款帳戶編號").pack()
    entry_to = tk.Entry(root); entry_to.pack()
    tk.Label(root, text="金額").pack()
    entry_amt = tk.Entry(root); entry_amt.pack()
    tk.Button(root, text="確認轉帳", command=transfer).pack()
    tk.Button(root, text="返回選單", command=show_menu_interface).pack(pady=10)

def transfer():
    from_acc = current_user_accounts[0]
    to_acc = entry_to.get().strip()
    amt = entry_amt.get().strip()

    if not to_acc.isdigit() or not amt.replace('.', '', 1).isdigit():
        messagebox.showerror("錯誤", "請輸入正確資料")
        return

    amt_val = float(amt)
    if amt_val <= 0:
        messagebox.showerror("錯誤", "金額必須大於 0")
        return

    db = connect_db()
    cursor = db.cursor()
    try:
        db.execute("BEGIN IMMEDIATE")

        # 檢查轉入帳戶存在
        cursor.execute("SELECT 1 FROM accounts WHERE account_id = ?", (int(to_acc),))
        if not cursor.fetchone():
            raise Exception("收款帳戶不存在")

        cursor.execute("SELECT balance FROM accounts WHERE account_id = ?", (from_acc,))
        balance = cursor.fetchone()
        if not balance or balance[0] < amt_val:
            raise Exception("餘額不足")

        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE account_id = ?", (amt_val, from_acc))
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE account_id = ?", (amt_val, int(to_acc)))
        cursor.execute(
            "INSERT INTO transactions (from_account, to_account, amount, tx_type, note) VALUES (?, ?, ?, 'transfer', 'GUI轉帳')",
            (from_acc, int(to_acc), amt_val)
        )
        db.commit()
        messagebox.showinfo("成功", "轉帳成功")
        show_menu_interface()
    except Exception as e:
        db.rollback()
        messagebox.showerror("錯誤", str(e))
    finally:
        db.close()

def show_query():
    clear_window()
    tk.Label(root, text="交易紀錄查詢結果：").pack()
    global text_result
    text_result = tk.Text(root, height=15, width=70)
    text_result.pack()

    db = connect_db()
    cursor = db.cursor()
    for acc in current_user_accounts:
        cursor.execute("SELECT tx_id, from_account, to_account, amount, tx_type, tx_time, note "
                       "FROM transactions WHERE from_account = ? OR to_account = ? ORDER BY tx_time DESC", (acc, acc))
        rows = cursor.fetchall()
        for tx_id, from_acc, to_acc, amount, tx_type, tx_time, note in rows:
            if tx_type == 'deposit' and to_acc == acc:
                text_result.insert(tk.END, f"[{tx_time}] 帳戶 {acc} 存款 {amount} 元\n")
            elif tx_type == 'transfer':
                if from_acc == acc:
                    text_result.insert(tk.END, f"[{tx_time}] 帳戶 {acc} 轉出 {amount} 元 給帳戶 {to_acc}\n")
                elif to_acc == acc:
                    text_result.insert(tk.END, f"[{tx_time}] 帳戶 {acc} 收到來自帳戶 {from_acc} 的轉帳 {amount} 元\n")
    db.close()
    tk.Button(root, text="返回選單", command=show_menu_interface).pack(pady=10)

def clear_window():
    for widget in root.winfo_children():
        widget.destroy()

# 啟動畫面
root = tk.Tk()
root.title("銀行帳戶系統")
root.geometry("500x350")

init_db()
show_login_form()
root.mainloop()

