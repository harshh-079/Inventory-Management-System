import os
import sys
from tkinter import *
from tkinter import messagebox

from auth import (
    DEFAULT_ADMIN_EMAIL,
    DEFAULT_ADMIN_PASSWORD,
    IMAGES_DIR,
    authenticate,
    ensure_db,
    has_default_admin_credentials,
    launch_role_portal,
)


def parse_initial_role(argv=None):
    args = sys.argv[1:] if argv is None else argv
    for i, arg in enumerate(args):
        if arg == "--role" and i + 1 < len(args) and args[i + 1] in ("Admin", "Employee"):
            return args[i + 1]
    return "Admin"


class LoginSystem:
    def __init__(self, root, initial_role="Admin"):
        self.root = root
        self.root.geometry("480x535+510+140")
        self.root.title("Login | Inventory Management System")
        self.root.resizable(False, False)
        self.root.config(bg="#f4f6f9")

        ensure_db()
        self.show_default_admin_hint = has_default_admin_credentials()
        self.selected_role = StringVar(value=initial_role)

        # ------------- header --------------
        logo_path = os.path.join(IMAGES_DIR, "logo1.png")
        if os.path.exists(logo_path):
            self.icon_title = PhotoImage(file=logo_path)
            self.lbl_header = Label(
                self.root,
                text="  IMS Login Portal",
                image=self.icon_title,
                compound=LEFT,
                font=("times new roman", 26, "bold"),
                bg="#010c48",
                fg="white",
            )
        else:
            self.lbl_header = Label(
                self.root,
                text="IMS Login Portal",
                font=("times new roman", 26, "bold"),
                bg="#010c48",
                fg="white",
            )
        self.lbl_header.place(x=0, y=0, relwidth=1, height=78)

        # ------------- login card --------------
        login_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        login_frame.place(x=35, y=102, width=410, height=405)

        # ------------- role tabs (Admin / Employee) --------------
        tab_frame = Frame(login_frame, bg="#e2e8f0")
        tab_frame.place(x=25, y=18, width=356, height=42)

        self.btn_admin_tab = Button(
            tab_frame,
            text="Admin Login",
            command=lambda: self.select_role("Admin"),
            font=("times new roman", 13, "bold"),
            bd=0,
            cursor="hand2",
        )
        self.btn_admin_tab.place(x=2, y=2, width=175, height=38)

        self.btn_emp_tab = Button(
            tab_frame,
            text="Employee Login",
            command=lambda: self.select_role("Employee"),
            font=("times new roman", 13, "bold"),
            bd=0,
            cursor="hand2",
        )
        self.btn_emp_tab.place(x=179, y=2, width=175, height=38)

        self.lbl_role_title = Label(
            login_frame,
            text="Admin Panel",
            font=("goudy old style", 21, "bold"),
            bg="white",
            fg="#010c48",
        )
        self.lbl_role_title.place(x=0, y=72, relwidth=1)

        self.lbl_role_desc = Label(
            login_frame,
            text="Manage Employees, Suppliers, Categories, Products & Sales",
            font=("times new roman", 10),
            bg="white",
            fg="#64748b",
        )
        self.lbl_role_desc.place(x=0, y=108, relwidth=1)

        self.var_user = StringVar()
        self.var_pass = StringVar()
        self.var_show_pass = IntVar(value=0)

        Label(
            login_frame,
            text="Employee ID, Name, or Email",
            font=("goudy old style", 13, "bold"),
            bg="white",
            fg="#333333",
        ).place(x=28, y=140)
        self.txt_user = Entry(
            login_frame,
            textvariable=self.var_user,
            font=("times new roman", 14),
            bg="#f0f4f8",
        )
        self.txt_user.place(x=28, y=168, width=350, height=34)

        Label(
            login_frame,
            text="Password",
            font=("goudy old style", 13, "bold"),
            bg="white",
            fg="#333333",
        ).place(x=28, y=212)
        self.txt_pass = Entry(
            login_frame,
            textvariable=self.var_pass,
            show="*",
            font=("times new roman", 14),
            bg="#f0f4f8",
        )
        self.txt_pass.place(x=28, y=240, width=350, height=34)

        Checkbutton(
            login_frame,
            text="Show password",
            variable=self.var_show_pass,
            command=self.toggle_password,
            bg="white",
            activebackground="white",
            font=("times new roman", 11),
            cursor="hand2",
        ).place(x=25, y=282)

        self.btn_login = Button(
            login_frame,
            text="Login as Admin",
            command=self.login,
            font=("times new roman", 15, "bold"),
            bg="#010c48",
            fg="white",
            activebackground="#0d1b6e",
            activeforeground="white",
            cursor="hand2",
        )
        self.btn_login.place(x=28, y=318, width=350, height=40)

        self.lbl_hint = Label(
            login_frame,
            text="",
            font=("times new roman", 10),
            bg="white",
            fg="#64748b",
        )
        self.lbl_hint.place(x=0, y=368, relwidth=1)

        self.select_role(initial_role)
        self.txt_user.focus_set()
        self.root.bind("<Return>", lambda _event: self.login())

    def select_role(self, role):
        self.selected_role.set(role)
        if role == "Admin":
            self.lbl_header.config(bg="#010c48")
            self.btn_admin_tab.config(bg="#010c48", fg="white", activebackground="#010c48", activeforeground="white")
            self.btn_emp_tab.config(bg="#e2e8f0", fg="#334155", activebackground="#cbd5e1", activeforeground="#0f172a")
            self.lbl_role_title.config(text="Admin Sign In", fg="#010c48")
            self.lbl_role_desc.config(text="Manage Employees, Suppliers, Categories, Products & Sales")
            self.btn_login.config(text="Login as Admin", bg="#010c48", activebackground="#0d1b6e")
            if self.show_default_admin_hint:
                self.lbl_hint.config(
                    text=f"Default Admin: {DEFAULT_ADMIN_EMAIL}  /  {DEFAULT_ADMIN_PASSWORD}"
                )
            else:
                self.lbl_hint.config(text="Admin accounts open the Management Dashboard")
        else:
            self.lbl_header.config(bg="#00695c")
            self.btn_emp_tab.config(bg="#00695c", fg="white", activebackground="#00695c", activeforeground="white")
            self.btn_admin_tab.config(bg="#e2e8f0", fg="#334155", activebackground="#cbd5e1", activeforeground="#0f172a")
            self.lbl_role_title.config(text="Employee Sign In", fg="#00695c")
            self.lbl_role_desc.config(text="Customer Billing, Product Lookup & Receipt Printing")
            self.btn_login.config(text="Login as Employee", bg="#00695c", activebackground="#004d40")
            self.lbl_hint.config(text="Employee accounts open the Billing Portal")

    def toggle_password(self):
        self.txt_pass.config(show="" if self.var_show_pass.get() else "*")

    def login(self):
        identifier = self.var_user.get().strip()
        password = self.var_pass.get()
        role = self.selected_role.get()

        result = authenticate(identifier, password, expected_role=role)
        if not result["ok"]:
            messagebox.showerror("Login Failed", result["error"], parent=self.root)
            return

        user = result["user"]
        try:
            launch_role_portal(user)
        except Exception as ex:
            messagebox.showerror(
                "Error",
                f"Failed to launch {role} portal: {str(ex)}",
                parent=self.root,
            )
            return

        self.root.destroy()


if __name__ == "__main__":
    root = Tk()
    obj = LoginSystem(root, initial_role=parse_initial_role())
    root.mainloop()
