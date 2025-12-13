import tkinter as tk
from model import BankModel
from view import BankView
from controller import BankController

def main():
    root = tk.Tk()
    root.title("銀行帳戶系統")
    root.geometry("500x350")

    model = BankModel()
    view = BankView(root)
    controller = BankController(model, view)
    view.controller = controller

    view.show_login()
    root.mainloop()

if __name__ == "__main__":
    main()
