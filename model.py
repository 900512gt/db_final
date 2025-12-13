# model.py
import sqlite3
from contextlib import contextmanager

class BankModel:
    def __init__(self, db_path="bank.db"):
        self.db_path = db_path

    @contextmanager
    def connect_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self):
        with self.connect_db() as db:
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

    def get_customer_id_by_login(self, phone, email):
        with self.connect_db() as db:
            cur = db.cursor()
            cur.execute("SELECT customer_id FROM customers WHERE phone=? AND email=?", (phone, email))
            row = cur.fetchone()
            return row["customer_id"] if row else None

    def customer_exists_by_phone_or_email(self, phone, email):
        with self.connect_db() as db:
            cur = db.cursor()
            cur.execute("SELECT 1 FROM customers WHERE phone=? OR email=?", (phone, email))
            return cur.fetchone() is not None

    def create_customer_and_default_account(self, name, phone, email):
        with self.connect_db() as db:
            cur = db.cursor()
            db.execute("BEGIN")
            cur.execute("INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
            customer_id = cur.lastrowid
            cur.execute(
                "INSERT INTO accounts (customer_id, balance, account_type, status) VALUES (?, ?, ?, ?)",
                (customer_id, 0, "saving", "active")
            )
            account_id = cur.lastrowid
            db.commit()
            return customer_id, account_id

    def get_accounts_by_customer(self, customer_id):
        with self.connect_db() as db:
            cur = db.cursor()
            cur.execute("SELECT account_id FROM accounts WHERE customer_id=?", (customer_id,))
            return [r["account_id"] for r in cur.fetchall()]

    def get_balance(self, account_id):
        with self.connect_db() as db:
            cur = db.cursor()
            cur.execute("SELECT balance FROM accounts WHERE account_id=?", (account_id,))
            row = cur.fetchone()
            if not row:
                raise Exception("帳戶不存在")
            return float(row["balance"])

    def deposit(self, account_id, amount, note="GUI存款"):
        with self.connect_db() as db:
            cur = db.cursor()
            db.execute("BEGIN IMMEDIATE")
            cur.execute("UPDATE accounts SET balance = balance + ? WHERE account_id=?", (amount, account_id))
            if cur.rowcount == 0:
                db.rollback()
                raise Exception("帳戶不存在")
            cur.execute(
                "INSERT INTO transactions (to_account, amount, tx_type, note) VALUES (?, ?, 'deposit', ?)",
                (account_id, amount, note)
            )
            db.commit()

    def transfer(self, from_acc, to_acc, amount, note="GUI轉帳"):
        with self.connect_db() as db:
            cur = db.cursor()
            db.execute("BEGIN IMMEDIATE")

            cur.execute("SELECT 1 FROM accounts WHERE account_id=?", (to_acc,))
            if not cur.fetchone():
                db.rollback()
                raise Exception("收款帳戶不存在")

            cur.execute("SELECT balance FROM accounts WHERE account_id=?", (from_acc,))
            row = cur.fetchone()
            if not row:
                db.rollback()
                raise Exception("轉出帳戶不存在")

            if float(row["balance"]) < amount:
                db.rollback()
                raise Exception("餘額不足")

            cur.execute("UPDATE accounts SET balance = balance - ? WHERE account_id=?", (amount, from_acc))
            cur.execute("UPDATE accounts SET balance = balance + ? WHERE account_id=?", (amount, to_acc))
            cur.execute(
                "INSERT INTO transactions (from_account, to_account, amount, tx_type, note) "
                "VALUES (?, ?, ?, 'transfer', ?)",
                (from_acc, to_acc, amount, note)
            )
            db.commit()

    def get_transactions_for_account(self, acc):
        with self.connect_db() as db:
            cur = db.cursor()
            cur.execute(
                "SELECT tx_id, from_account, to_account, amount, tx_type, tx_time, note "
                "FROM transactions WHERE from_account=? OR to_account=? ORDER BY tx_time DESC",
                (acc, acc)
            )
            return cur.fetchall()
    def withdraw(self, account_id, amount, note="GUI提款"):
        with self.connect_db() as db:
            cur = db.cursor()
            db.execute("BEGIN IMMEDIATE")

            # 確認帳戶存在 + 取得餘額
            cur.execute("SELECT balance FROM accounts WHERE account_id=?", (account_id,))
            row = cur.fetchone()
            if not row:
                db.rollback()
                raise Exception("帳戶不存在")

            if float(row["balance"]) < amount:
                db.rollback()
                raise Exception("餘額不足")

            # 扣款
            cur.execute("UPDATE accounts SET balance = balance - ? WHERE account_id=?", (amount, account_id))
            if cur.rowcount == 0:
                db.rollback()
                raise Exception("帳戶不存在")

            # 寫入交易紀錄（提款：from_account 有值、to_account NULL）
            cur.execute(
                "INSERT INTO transactions (from_account, amount, tx_type, note) VALUES (?, ?, 'withdraw', ?)",
                (account_id, amount, note)
            )

            db.commit()
