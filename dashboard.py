import os
import time
from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk

from auth import (
    BILL_DIR,
    IMAGES_DIR,
    connect_db,
    consume_session,
    ensure_db,
    extract_session_arg,
    launch_login,
)
from category import categoryClass
from employee import employeeClass
from product import productClass
from sales import salesClass
from supplier import supplierClass


class IMS:
    def __init__(self, root, current_user):
        self.root = root
        self.current_user = current_user
        self.open_windows = {}
        self.clock_job = None
        self.stats_job = None

        self.root.geometry("1350x700+90+60")
        self.root.title(f"Admin Dashboard | Inventory Management System ({current_user['name']})")
        self.root.resizable(False, False)
        self.root.config(bg="white")
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)

        # ------------- title --------------
        logo_path = os.path.join(IMAGES_DIR, "logo1.png")
        if os.path.exists(logo_path):
            self.icon_title = PhotoImage(file=logo_path)
            Label(
                self.root,
                text="IMS — Admin Dashboard",
                image=self.icon_title,
                compound=LEFT,
                font=("times new roman", 34, "bold"),
                bg="#010c48",
                fg="white",
                anchor="w",
                padx=20,
            ).place(x=0, y=0, relwidth=1, height=70)
        else:
            Label(
                self.root,
                text="IMS — Admin Dashboard",
                font=("times new roman", 34, "bold"),
                bg="#010c48",
                fg="white",
                anchor="w",
                padx=20,
            ).place(x=0, y=0, relwidth=1, height=70)

        # ------------ user badge & logout button -----------
        Label(
            self.root,
            text=f"Admin: {current_user['name']}",
            font=("times new roman", 13, "bold"),
            bg="#1a2c7c",
            fg="#e2e8f0",
            padx=12,
        ).place(x=895, y=15, height=40, width=235)

        Button(
            self.root,
            text="Logout",
            command=self.logout,
            font=("times new roman", 15, "bold"),
            bg="#ffeb3b",
            activebackground="#fdd835",
            cursor="hand2",
        ).place(x=1150, y=10, height=50, width=150)

        # ------------ clock -----------------
        self.lbl_clock = Label(
            self.root,
            text="Admin Control Panel\t\t Date: DD-MM-YYYY\t\t Time: HH:MM:SS",
            font=("times new roman", 14),
            bg="#4d636d",
            fg="white",
        )
        self.lbl_clock.place(x=0, y=70, relwidth=1, height=30)

        # ---------------- left menu ---------------
        left_menu = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        left_menu.place(x=0, y=102, width=210, height=562)

        menu_logo_path = os.path.join(IMAGES_DIR, "menu_im.png")
        if os.path.exists(menu_logo_path):
            img = Image.open(menu_logo_path).resize((180, 170))
            self.menu_logo = ImageTk.PhotoImage(img)
            Label(left_menu, image=self.menu_logo, bg="white").pack(side=TOP, fill=X, pady=4)

        Label(
            left_menu,
            text="Admin Menu",
            font=("times new roman", 19, "bold"),
            bg="#009688",
            fg="white",
        ).pack(side=TOP, fill=X)

        side_icon_path = os.path.join(IMAGES_DIR, "side.png")
        self.icon_side = PhotoImage(file=side_icon_path) if os.path.exists(side_icon_path) else None

        btn_kwargs = dict(
            compound=LEFT,
            padx=8,
            anchor="w",
            font=("times new roman", 18, "bold"),
            bg="white",
            activebackground="#e0f2f1",
            bd=2,
            cursor="hand2",
        )
        if self.icon_side is not None:
            btn_kwargs["image"] = self.icon_side

        Button(left_menu, text="Employees", command=self.employee, **btn_kwargs).pack(side=TOP, fill=X)
        Button(left_menu, text="Suppliers", command=self.supplier, **btn_kwargs).pack(side=TOP, fill=X)
        Button(left_menu, text="Categories", command=self.category, **btn_kwargs).pack(side=TOP, fill=X)
        Button(left_menu, text="Products", command=self.product, **btn_kwargs).pack(side=TOP, fill=X)
        Button(left_menu, text="Sales", command=self.sales, **btn_kwargs).pack(side=TOP, fill=X)
        Button(left_menu, text="Exit", command=self.exit_app, **btn_kwargs).pack(side=TOP, fill=X)

        # ----------- content ----------------
        self.lbl_employee = Label(
            self.root,
            text="Total Employees\n[ 0 ]",
            bd=5,
            relief=RIDGE,
            bg="#33bbf9",
            fg="white",
            font=("goudy old style", 20, "bold"),
        )
        self.lbl_employee.place(x=300, y=130, height=150, width=300)

        self.lbl_supplier = Label(
            self.root,
            text="Total Suppliers\n[ 0 ]",
            bd=5,
            relief=RIDGE,
            bg="#ff5722",
            fg="white",
            font=("goudy old style", 20, "bold"),
        )
        self.lbl_supplier.place(x=650, y=130, height=150, width=300)

        self.lbl_category = Label(
            self.root,
            text="Total Categories\n[ 0 ]",
            bd=5,
            relief=RIDGE,
            bg="#009688",
            fg="white",
            font=("goudy old style", 20, "bold"),
        )
        self.lbl_category.place(x=1000, y=130, height=150, width=300)

        self.lbl_product = Label(
            self.root,
            text="Total Products\n[ 0 ]",
            bd=5,
            relief=RIDGE,
            bg="#607d8b",
            fg="white",
            font=("goudy old style", 20, "bold"),
        )
        self.lbl_product.place(x=300, y=320, height=150, width=300)

        self.lbl_sales = Label(
            self.root,
            text="Total Sales\n[ 0 ]",
            bd=5,
            relief=RIDGE,
            bg="#ffc107",
            fg="white",
            font=("goudy old style", 20, "bold"),
        )
        self.lbl_sales.place(x=650, y=320, height=150, width=300)

        Label(
            self.root,
            text="Note: Customer billing is separated under the Employee Billing Portal.",
            font=("times new roman", 12, "italic"),
            bg="white",
            fg="#64748b",
            anchor="w",
        ).place(x=300, y=500)

        # ------------ footer -----------------
        Label(
            self.root,
            text="IMS — Inventory Management System (Admin Panel)",
            font=("times new roman", 12),
            bg="#4d636d",
            fg="white",
        ).pack(side=BOTTOM, fill=X)

        self.update_clock()
        self.update_stats()

    def _cancel_jobs(self):
        if self.clock_job is not None:
            self.root.after_cancel(self.clock_job)
            self.clock_job = None
        if self.stats_job is not None:
            self.root.after_cancel(self.stats_job)
            self.stats_job = None

    def _open_module(self, key, factory):
        existing = self.open_windows.get(key)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            existing.focus_force()
            return
        win = Toplevel(self.root)
        self.open_windows[key] = win

        def on_close():
            self.open_windows.pop(key, None)
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", on_close)
        factory(win)

    def logout(self):
        if not messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=self.root):
            return
        self._cancel_jobs()
        launch_login(default_role="Admin")
        self.root.destroy()

    def exit_app(self):
        if not messagebox.askyesno("Exit", "Are you sure you want to exit?", parent=self.root):
            return
        self._cancel_jobs()
        self.root.destroy()

    def employee(self):
        self._open_module(
            "employee",
            lambda win: employeeClass(win, current_user=self.current_user),
        )

    def supplier(self):
        self._open_module("supplier", supplierClass)

    def category(self):
        self._open_module("category", categoryClass)

    def product(self):
        self._open_module("product", productClass)

    def sales(self):
        self._open_module("sales", salesClass)

    def update_clock(self):
        if not self.root.winfo_exists():
            return
        time_ = time.strftime("%I:%M:%S %p")
        date_ = time.strftime("%d-%m-%Y")
        self.lbl_clock.config(
            text=f"Admin Control Panel  |  User: {self.current_user['name']} ({self.current_user['utype']})\t\t"
                 f"Date: {date_}\t\tTime: {time_}"
        )
        self.clock_job = self.root.after(1000, self.update_clock)

    def update_stats(self):
        if not self.root.winfo_exists():
            return
        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            product_cnt = cur.execute("SELECT COUNT(*) FROM product").fetchone()[0]
            category_cnt = cur.execute("SELECT COUNT(*) FROM category").fetchone()[0]
            employee_cnt = cur.execute("SELECT COUNT(*) FROM employee").fetchone()[0]
            supplier_cnt = cur.execute("SELECT COUNT(*) FROM supplier").fetchone()[0]

            os.makedirs(BILL_DIR, exist_ok=True)
            bill_cnt = sum(
                1 for f in os.listdir(BILL_DIR)
                if f.lower().endswith(".txt") and os.path.isfile(os.path.join(BILL_DIR, f))
            )

            self.lbl_product.config(text=f"Total Products\n[ {product_cnt} ]")
            self.lbl_category.config(text=f"Total Categories\n[ {category_cnt} ]")
            self.lbl_employee.config(text=f"Total Employees\n[ {employee_cnt} ]")
            self.lbl_supplier.config(text=f"Total Suppliers\n[ {supplier_cnt} ]")
            self.lbl_sales.config(text=f"Total Sales\n[ {bill_cnt} ]")
        except Exception as ex:
            print(f"Stats update error: {ex}")
        finally:
            if con is not None:
                con.close()
        self.stats_job = self.root.after(2000, self.update_stats)


if __name__ == "__main__":
    ensure_db()
    user = consume_session(extract_session_arg(), required_role="Admin")
    if user is None:
        launch_login(default_role="Admin")
    else:
        root = Tk()
        obj = IMS(root, current_user=user)
        root.mainloop()
