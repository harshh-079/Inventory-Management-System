import ast
import operator
import os
import tempfile
import time
from tkinter import *
from tkinter import ttk, messagebox

from auth import (
    BILL_DIR,
    IMAGES_DIR,
    connect_db,
    consume_session,
    ensure_db,
    extract_session_arg,
    launch_login,
)

_SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_SAFE_UNARY = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_eval_arithmetic(expr):
    node = ast.parse(expr, mode="eval").body

    def _eval(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _SAFE_OPS:
            return _SAFE_OPS[type(n.op)](_eval(n.left), _eval(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _SAFE_UNARY:
            return _SAFE_UNARY[type(n.op)](_eval(n.operand))
        raise ValueError("Unsupported expression")

    return _eval(node)


class billClass:
    def __init__(self, root, current_user):
        self.root = root
        self.current_user = current_user
        self.root.geometry("1350x700+90+60")
        self.root.title(f"Employee Billing | Inventory Management System ({current_user['name']})")
        self.root.resizable(False, False)
        self.root.config(bg="white")
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)

        self.cart_list = []
        self.chk_print = 0
        self.bill_amnt = 0.0
        self.discount = 0.0
        self.net_pay = 0.0
        self.invoice = None
        self.clock_job = None

        # ------------- title --------------
        logo_path = os.path.join(IMAGES_DIR, "logo1.png")
        if os.path.exists(logo_path):
            self.icon_title = PhotoImage(file=logo_path)
            Label(
                self.root,
                text="IMS — Employee Billing",
                image=self.icon_title,
                compound=LEFT,
                font=("times new roman", 34, "bold"),
                bg="#00695c",
                fg="white",
                anchor="w",
                padx=20,
            ).place(x=0, y=0, relwidth=1, height=70)
        else:
            Label(
                self.root,
                text="IMS — Employee Billing",
                font=("times new roman", 34, "bold"),
                bg="#00695c",
                fg="white",
                anchor="w",
                padx=20,
            ).place(x=0, y=0, relwidth=1, height=70)

        # ------------ user badge & logout/exit buttons -----------
        Label(
            self.root,
            text=f"Employee: {current_user['name']}",
            font=("times new roman", 13, "bold"),
            bg="#004d40",
            fg="#e0f2f1",
            padx=12,
        ).place(x=790, y=15, height=40, width=230)

        Button(
            self.root,
            text="Logout",
            command=self.logout,
            font=("times new roman", 15, "bold"),
            bg="#ffeb3b",
            activebackground="#fdd835",
            cursor="hand2",
        ).place(x=1040, y=10, height=50, width=140)

        Button(
            self.root,
            text="Exit",
            command=self.exit_app,
            font=("times new roman", 15, "bold"),
            bg="#ef5350",
            fg="white",
            activebackground="#e53935",
            activeforeground="white",
            cursor="hand2",
        ).place(x=1195, y=10, height=50, width=130)

        # ------------ clock -----------------
        self.lbl_clock = Label(
            self.root,
            text="Employee Billing Portal\t\t Date: DD-MM-YYYY\t\t Time: HH:MM:SS",
            font=("times new roman", 14),
            bg="#4d636d",
            fg="white",
        )
        self.lbl_clock.place(x=0, y=70, relwidth=1, height=30)

        # ------------ footer -----------------
        Label(
            self.root,
            text="IMS — Inventory Management System (Employee Billing Portal)",
            font=("times new roman", 10),
            bg="#4d636d",
            fg="white",
        ).pack(side=BOTTOM, fill=X)

        # -------------- product frame -----------------
        product_frame1 = Frame(self.root, bd=4, relief=RIDGE, bg="white")
        product_frame1.place(x=6, y=110, width=410, height=555)

        Label(
            product_frame1,
            text="All Active Products",
            font=("goudy old style", 20, "bold"),
            bg="#262626",
            fg="white",
        ).pack(side=TOP, fill=X)

        self.var_search = StringVar()

        product_frame2 = Frame(product_frame1, bd=2, relief=RIDGE, bg="white")
        product_frame2.place(x=2, y=42, width=398, height=90)

        Label(
            product_frame2,
            text="Search Product | By Name",
            font=("times new roman", 14, "bold"),
            bg="white",
            fg="green",
        ).place(x=4, y=6)

        Label(
            product_frame2,
            text="Product Name",
            font=("times new roman", 14, "bold"),
            bg="white",
        ).place(x=4, y=45)
        Entry(
            product_frame2,
            textvariable=self.var_search,
            font=("times new roman", 14),
            bg="lightyellow",
        ).place(x=130, y=46, width=148, height=25)
        Button(
            product_frame2,
            text="Search",
            command=self.search,
            font=("goudy old style", 14),
            bg="#2196f3",
            fg="white",
            cursor="hand2",
        ).place(x=286, y=44, width=102, height=28)
        Button(
            product_frame2,
            text="Show All",
            command=self.show,
            font=("goudy old style", 14),
            bg="#083531",
            fg="white",
            cursor="hand2",
        ).place(x=286, y=8, width=102, height=28)

        product_frame3 = Frame(product_frame1, bd=3, relief=RIDGE)
        product_frame3.place(x=2, y=138, width=398, height=380)

        scrolly = Scrollbar(product_frame3, orient=VERTICAL)
        scrollx = Scrollbar(product_frame3, orient=HORIZONTAL)

        self.product_Table = ttk.Treeview(
            product_frame3,
            columns=("pid", "name", "price", "qty", "status"),
            yscrollcommand=scrolly.set,
            xscrollcommand=scrollx.set,
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.product_Table.xview)
        scrolly.config(command=self.product_Table.yview)
        self.product_Table.heading("pid", text="P ID")
        self.product_Table.heading("name", text="Name")
        self.product_Table.heading("price", text="Price")
        self.product_Table.heading("qty", text="Qty")
        self.product_Table.heading("status", text="Status")
        self.product_Table["show"] = "headings"
        self.product_Table.column("pid", width=45)
        self.product_Table.column("name", width=130)
        self.product_Table.column("price", width=80)
        self.product_Table.column("qty", width=50)
        self.product_Table.column("status", width=70)
        self.product_Table.pack(fill=BOTH, expand=1)
        self.product_Table.bind("<ButtonRelease-1>", self.get_data)

        Label(
            product_frame1,
            text="Note: Enter 0 Quantity on an existing cart item to remove it",
            font=("goudy old style", 11),
            anchor="w",
            bg="white",
            fg="red",
        ).pack(side=BOTTOM, fill=X, padx=2, pady=2)

        # -------------- customer frame ---------------
        self.var_cname = StringVar()
        self.var_contact = StringVar()

        customer_frame = Frame(self.root, bd=4, relief=RIDGE, bg="white")
        customer_frame.place(x=420, y=110, width=526, height=70)

        Label(customer_frame, text="Customer Details", font=("goudy old style", 15), bg="lightgray").pack(
            side=TOP, fill=X
        )

        Label(customer_frame, text="Name", font=("times new roman", 14), bg="white").place(x=6, y=34)
        Entry(customer_frame, textvariable=self.var_cname, font=("times new roman", 13), bg="lightyellow").place(
            x=68, y=34, width=185
        )

        Label(customer_frame, text="Contact No.", font=("times new roman", 14), bg="white").place(x=265, y=34)
        Entry(customer_frame, textvariable=self.var_contact, font=("times new roman", 13), bg="lightyellow").place(
            x=370, y=34, width=142
        )

        cal_cart_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        cal_cart_frame.place(x=420, y=188, width=526, height=362)

        # --------------- calculator frame ---------------------
        self.var_cal_input = StringVar()

        cal_frame = Frame(cal_cart_frame, bd=9, relief=RIDGE, bg="white")
        cal_frame.place(x=5, y=10, width=264, height=340)

        Entry(
            cal_frame,
            textvariable=self.var_cal_input,
            font=("arial", 15, "bold"),
            width=20,
            bd=10,
            relief=GROOVE,
            state="readonly",
            justify=RIGHT,
        ).grid(row=0, columnspan=4)

        buttons = [
            ("7", 1, 0, lambda: self.get_input("7")),
            ("8", 1, 1, lambda: self.get_input("8")),
            ("9", 1, 2, lambda: self.get_input("9")),
            ("+", 1, 3, lambda: self.get_input("+")),
            ("4", 2, 0, lambda: self.get_input("4")),
            ("5", 2, 1, lambda: self.get_input("5")),
            ("6", 2, 2, lambda: self.get_input("6")),
            ("-", 2, 3, lambda: self.get_input("-")),
            ("1", 3, 0, lambda: self.get_input("1")),
            ("2", 3, 1, lambda: self.get_input("2")),
            ("3", 3, 2, lambda: self.get_input("3")),
            ("*", 3, 3, lambda: self.get_input("*")),
            ("0", 4, 0, lambda: self.get_input("0")),
            ("C", 4, 1, self.clear_cal),
            ("=", 4, 2, self.perform_cal),
            ("/", 4, 3, lambda: self.get_input("/")),
        ]
        for label, r, c, cmd in buttons:
            pad_y = 14 if r == 4 else 10
            Button(
                cal_frame,
                text=label,
                font=("arial", 15, "bold"),
                command=cmd,
                bd=5,
                width=4,
                pady=pad_y,
                cursor="hand2",
            ).grid(row=r, column=c)

        # ------------------ cart frame --------------------
        cart_frame = Frame(cal_cart_frame, bd=3, relief=RIDGE)
        cart_frame.place(x=275, y=8, width=245, height=342)
        self.cartTitle = Label(cart_frame, text="Cart  |  Total: [0]", font=("goudy old style", 14), bg="lightgray")
        self.cartTitle.pack(side=TOP, fill=X)

        scrolly_c = Scrollbar(cart_frame, orient=VERTICAL)
        scrollx_c = Scrollbar(cart_frame, orient=HORIZONTAL)

        self.CartTable = ttk.Treeview(
            cart_frame,
            columns=("pid", "name", "price", "qty"),
            yscrollcommand=scrolly_c.set,
            xscrollcommand=scrollx_c.set,
        )
        scrollx_c.pack(side=BOTTOM, fill=X)
        scrolly_c.pack(side=RIGHT, fill=Y)
        scrollx_c.config(command=self.CartTable.xview)
        scrolly_c.config(command=self.CartTable.yview)
        self.CartTable.heading("pid", text="P ID")
        self.CartTable.heading("name", text="Name")
        self.CartTable.heading("price", text="Price")
        self.CartTable.heading("qty", text="Qty")
        self.CartTable["show"] = "headings"
        self.CartTable.column("pid", width=40)
        self.CartTable.column("name", width=95)
        self.CartTable.column("price", width=65)
        self.CartTable.column("qty", width=35)
        self.CartTable.pack(fill=BOTH, expand=1)
        self.CartTable.bind("<ButtonRelease-1>", self.get_data_cart)

        # -------------- add cart widgets frame ---------------
        self.var_pid = StringVar()
        self.var_pname = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_stock = StringVar()

        add_cart_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        add_cart_frame.place(x=420, y=555, width=526, height=110)

        Label(add_cart_frame, text="Product Name", font=("times new roman", 14), bg="white").place(x=6, y=5)
        Entry(
            add_cart_frame,
            textvariable=self.var_pname,
            font=("times new roman", 13),
            bg="lightyellow",
            state="readonly",
        ).place(x=6, y=33, width=200, height=25)

        Label(add_cart_frame, text="Price Per Qty", font=("times new roman", 14), bg="white").place(x=222, y=5)
        Entry(
            add_cart_frame,
            textvariable=self.var_price,
            font=("times new roman", 13),
            bg="lightyellow",
            state="readonly",
        ).place(x=222, y=33, width=150, height=25)

        Label(add_cart_frame, text="Quantity", font=("times new roman", 14), bg="white").place(x=388, y=5)
        Entry(
            add_cart_frame,
            textvariable=self.var_qty,
            font=("times new roman", 13),
            bg="lightyellow",
        ).place(x=388, y=33, width=124, height=25)

        self.lbl_inStock = Label(add_cart_frame, text="In Stock", font=("times new roman", 14), bg="white")
        self.lbl_inStock.place(x=6, y=70)

        Button(
            add_cart_frame,
            command=self.clear_cart,
            text="Clear",
            font=("times new roman", 14, "bold"),
            bg="lightgray",
            cursor="hand2",
        ).place(x=185, y=68, width=140, height=32)
        Button(
            add_cart_frame,
            command=self.add_update_cart,
            text="Add | Update",
            font=("times new roman", 14, "bold"),
            bg="orange",
            cursor="hand2",
        ).place(x=338, y=68, width=174, height=32)

        # ------------------- billing area -------------------
        bill_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        bill_frame.place(x=952, y=110, width=392, height=412)

        Label(
            bill_frame,
            text="Customer Bill Area",
            font=("goudy old style", 20, "bold"),
            bg="#262626",
            fg="white",
        ).pack(side=TOP, fill=X)
        scrolly_b = Scrollbar(bill_frame, orient=VERTICAL)
        scrolly_b.pack(side=RIGHT, fill=Y)

        self.txt_bill_area = Text(bill_frame, yscrollcommand=scrolly_b.set, font=("consolas", 9))
        self.txt_bill_area.pack(fill=BOTH, expand=1)
        scrolly_b.config(command=self.txt_bill_area.yview)

        # ------------------- billing buttons -----------------------
        bill_menu_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        bill_menu_frame.place(x=952, y=526, width=392, height=139)

        self.lbl_amnt = Label(
            bill_menu_frame,
            text="Bill Amount\n[0.00]",
            font=("goudy old style", 13, "bold"),
            bg="#3f51b5",
            fg="white",
        )
        self.lbl_amnt.place(x=2, y=4, width=124, height=68)

        self.lbl_discount = Label(
            bill_menu_frame,
            text="Discount\n[5%]",
            font=("goudy old style", 13, "bold"),
            bg="#8bc34a",
            fg="white",
        )
        self.lbl_discount.place(x=129, y=4, width=116, height=68)

        self.lbl_net_pay = Label(
            bill_menu_frame,
            text="Net Pay\n[0.00]",
            font=("goudy old style", 13, "bold"),
            bg="#607d8b",
            fg="white",
        )
        self.lbl_net_pay.place(x=248, y=4, width=138, height=68)

        Button(
            bill_menu_frame,
            text="Print",
            command=self.print_bill,
            cursor="hand2",
            font=("goudy old style", 14, "bold"),
            bg="#43a047",
            fg="white",
        ).place(x=2, y=78, width=124, height=52)

        Button(
            bill_menu_frame,
            text="Clear All",
            command=self.clear_all,
            cursor="hand2",
            font=("goudy old style", 14, "bold"),
            bg="gray",
            fg="white",
        ).place(x=129, y=78, width=116, height=52)

        Button(
            bill_menu_frame,
            text="Generate Bill",
            command=self.generate_bill,
            cursor="hand2",
            font=("goudy old style", 14, "bold"),
            bg="#009688",
            fg="white",
        ).place(x=248, y=78, width=138, height=52)

        self.show()
        self.update_date_time()

    # ---------------------- calculator ------------------------------
    def get_input(self, char):
        current = self.var_cal_input.get()
        if current == "Error":
            current = ""
        self.var_cal_input.set(current + str(char))

    def clear_cal(self):
        self.var_cal_input.set("")

    def perform_cal(self):
        expr = self.var_cal_input.get().strip()
        if not expr or expr == "Error":
            return
        try:
            result = safe_eval_arithmetic(expr)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            elif isinstance(result, float):
                result = round(result, 4)
            self.var_cal_input.set(str(result))
        except Exception:
            self.var_cal_input.set("Error")

    # ---------------------- products & cart ------------------------------
    def show(self):
        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT pid, name, price, qty, status FROM product WHERE status='Active'")
            rows = cur.fetchall()
            self.product_Table.delete(*self.product_Table.get_children())
            for row in rows:
                self.product_Table.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def search(self):
        term = self.var_search.get().strip()
        if not term:
            messagebox.showerror("Error", "Search input is required.", parent=self.root)
            return
        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute(
                "SELECT pid, name, price, qty, status FROM product "
                "WHERE status='Active' AND name LIKE ?",
                (f"%{term}%",),
            )
            rows = cur.fetchall()
            if rows:
                self.product_Table.delete(*self.product_Table.get_children())
                for row in rows:
                    self.product_Table.insert("", END, values=row)
            else:
                messagebox.showinfo("Search", "No active product found.", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def get_data(self, _ev):
        f = self.product_Table.focus()
        if not f:
            return
        row = self.product_Table.item(f).get("values")
        if not row or len(row) < 5:
            return
        self.var_pid.set(str(row[0]))
        self.var_pname.set(str(row[1]))
        self.var_price.set(str(row[2]))
        self.lbl_inStock.config(text=f"In Stock [{row[3]}]")
        self.var_stock.set(str(row[3]))
        self.var_qty.set("1")

    def get_data_cart(self, _ev):
        f = self.CartTable.focus()
        if not f:
            return
        row = self.CartTable.item(f).get("values")
        if not row or len(row) < 4:
            return
        pid = str(row[0])
        matched = next((item for item in self.cart_list if str(item[0]) == pid), None)
        if matched is None:
            return
        self.var_pid.set(str(matched[0]))
        self.var_pname.set(str(matched[1]))
        self.var_price.set(str(matched[2]))
        self.var_qty.set(str(matched[3]))
        self.lbl_inStock.config(text=f"In Stock [{matched[4]}]")
        self.var_stock.set(str(matched[4]))

    def add_update_cart(self):
        pid = self.var_pid.get().strip()
        qty_str = self.var_qty.get().strip()

        if not pid:
            messagebox.showerror("Error", "Please select a product from the list.", parent=self.root)
            return
        if not qty_str:
            messagebox.showerror("Error", "Quantity is required.", parent=self.root)
            return

        try:
            qty = int(qty_str)
            stock = int(self.var_stock.get())
            float(self.var_price.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid whole number quantity.", parent=self.root)
            return

        if qty < 0 or qty > stock:
            messagebox.showerror("Error", f"Invalid quantity. Available stock: {stock}.", parent=self.root)
            return

        index_ = None
        for idx, row in enumerate(self.cart_list):
            if str(row[0]) == pid:
                index_ = idx
                break

        if index_ is not None:
            op = messagebox.askyesno(
                "Confirm",
                "Product is already in the cart.\nDo you want to Update / Remove it?",
                parent=self.root,
            )
            if op:
                if qty == 0:
                    self.cart_list.pop(index_)
                else:
                    self.cart_list[index_][3] = str(qty)
                    self.cart_list[index_][4] = str(stock)
        else:
            if qty == 0:
                messagebox.showerror("Error", "Quantity must be at least 1 to add a product.", parent=self.root)
                return
            self.cart_list.append(
                [pid, self.var_pname.get(), self.var_price.get(), str(qty), str(stock)]
            )

        self.show_cart()
        self.bill_update()

    def bill_update(self):
        self.bill_amnt = 0.0
        for row in self.cart_list:
            self.bill_amnt += float(row[2]) * int(row[3])
        self.bill_amnt = round(self.bill_amnt, 2)
        self.discount = round((self.bill_amnt * 5.0) / 100.0, 2)
        self.net_pay = round(self.bill_amnt - self.discount, 2)
        self.lbl_amnt.config(text=f"Bill Amount\n[{self.bill_amnt:.2f}]")
        self.lbl_net_pay.config(text=f"Net Pay\n[{self.net_pay:.2f}]")
        self.cartTitle.config(text=f"Cart  |  Total: [{len(self.cart_list)}]")

    def show_cart(self):
        self.CartTable.delete(*self.CartTable.get_children())
        for row in self.cart_list:
            self.CartTable.insert("", END, values=row[:4])

    # ---------------------- billing ------------------------------
    def _next_invoice_number(self):
        os.makedirs(BILL_DIR, exist_ok=True)
        base_inv = time.strftime("%Y%m%d%H%M%S")
        inv = base_inv
        counter = 1
        while os.path.exists(os.path.join(BILL_DIR, f"{inv}.txt")):
            inv = f"{base_inv}_{counter}"
            counter += 1
        return inv

    def generate_bill(self):
        cname = self.var_cname.get().strip()
        contact = self.var_contact.get().strip()

        if not cname or not contact:
            messagebox.showerror("Error", "Customer Name and Contact No. are required.", parent=self.root)
            return
        if not self.cart_list:
            messagebox.showerror("Error", "Please add at least one product to the cart.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()

            # Validate live DB stock before committing anything
            updates = []
            line_items = []
            computed_total = 0.0
            for row in self.cart_list:
                pid, name, _price, qty_s, _stock_s = row
                req_qty = int(qty_s)
                cur.execute("SELECT name, price, qty, status FROM product WHERE pid=?", (pid,))
                db_row = cur.fetchone()
                if db_row is None:
                    messagebox.showerror("Error", f"Product '{name}' no longer exists.", parent=self.root)
                    return
                db_name, db_price_s, db_qty_s, db_status = db_row
                if db_status != "Active":
                    messagebox.showerror("Error", f"Product '{db_name}' is no longer active.", parent=self.root)
                    return
                db_qty = int(db_qty_s)
                if req_qty > db_qty:
                    messagebox.showerror(
                        "Insufficient Stock",
                        f"Only {db_qty} unit(s) of '{db_name}' are available in stock.",
                        parent=self.root,
                    )
                    return
                unit_price = float(db_price_s)
                line_total = round(unit_price * req_qty, 2)
                computed_total += line_total
                new_qty = db_qty - req_qty
                new_status = "Inactive" if new_qty == 0 else "Active"
                updates.append((str(new_qty), new_status, pid))
                line_items.append((db_name, req_qty, line_total))

            for new_qty, new_status, pid in updates:
                cur.execute(
                    "UPDATE product SET qty=?, status=? WHERE pid=?",
                    (new_qty, new_status, pid),
                )
            con.commit()
        except Exception as ex:
            if con is not None:
                con.rollback()
            messagebox.showerror("Error", f"Error updating stock: {str(ex)}", parent=self.root)
            return
        finally:
            if con is not None:
                con.close()

        self.bill_amnt = round(computed_total, 2)
        self.discount = round((self.bill_amnt * 5.0) / 100.0, 2)
        self.net_pay = round(self.bill_amnt - self.discount, 2)
        self.lbl_amnt.config(text=f"Bill Amount\n[{self.bill_amnt:.2f}]")
        self.lbl_net_pay.config(text=f"Net Pay\n[{self.net_pay:.2f}]")

        self.invoice = self._next_invoice_number()
        sep = "=" * 44
        bill_lines = [
            "              XYZ-Inventory",
            sep,
            f" Customer : {cname}",
            f" Phone    : {contact}",
            f" Bill No. : {self.invoice}",
            f" Date     : {time.strftime('%d/%m/%Y %I:%M %p')}",
            f" Served By: {self.current_user['name']} (ID {self.current_user['eid']})",
            sep,
            f" {'Product':<22}{'QTY':>5}{'Price':>15}",
            sep,
        ]
        for db_name, req_qty, line_total in line_items:
            display_name = db_name[:20] + ".." if len(db_name) > 22 else db_name
            bill_lines.append(f" {display_name:<22}{req_qty:>5}  Rs.{line_total:>10.2f}")
        bill_lines.extend([
            sep,
            f" {'Bill Amount':<26}Rs.{self.bill_amnt:>11.2f}",
            f" {'Discount (5%)':<26}Rs.{self.discount:>11.2f}",
            f" {'Net Pay':<26}Rs.{self.net_pay:>11.2f}",
            sep,
            "",
        ])
        bill_text = "\n".join(bill_lines)

        self.txt_bill_area.delete("1.0", END)
        self.txt_bill_area.insert("1.0", bill_text)

        os.makedirs(BILL_DIR, exist_ok=True)
        bill_path = os.path.join(BILL_DIR, f"{self.invoice}.txt")
        with open(bill_path, "w", encoding="utf-8") as fp:
            fp.write(bill_text)

        self.chk_print = 1
        # Clear cart so clicking Generate Bill twice cannot double-deduct stock
        self.cart_list.clear()
        self.clear_cart()
        self.show_cart()
        self.cartTitle.config(text="Cart  |  Total: [0]")
        self.show()

        messagebox.showinfo("Saved", f"Bill {self.invoice} has been generated.", parent=self.root)

    def clear_cart(self):
        self.var_pid.set("")
        self.var_pname.set("")
        self.var_price.set("")
        self.var_qty.set("")
        self.lbl_inStock.config(text="In Stock")
        self.var_stock.set("")

    def clear_all(self):
        self.cart_list.clear()
        self.clear_cart()
        self.show()
        self.show_cart()
        self.var_cname.set("")
        self.var_contact.set("")
        self.var_search.set("")
        self.chk_print = 0
        self.invoice = None
        self.bill_amnt = 0.0
        self.discount = 0.0
        self.net_pay = 0.0
        self.lbl_amnt.config(text="Bill Amount\n[0.00]")
        self.lbl_net_pay.config(text="Net Pay\n[0.00]")
        self.txt_bill_area.delete("1.0", END)
        self.cartTitle.config(text="Cart  |  Total: [0]")

    def _cancel_jobs(self):
        if self.clock_job is not None:
            self.root.after_cancel(self.clock_job)
            self.clock_job = None

    def update_date_time(self):
        if not self.root.winfo_exists():
            return
        time_ = time.strftime("%I:%M:%S %p")
        date_ = time.strftime("%d-%m-%Y")
        self.lbl_clock.config(
            text=f"Employee Billing Portal  |  User: {self.current_user['name']} ({self.current_user['utype']})\t\t"
                 f"Date: {date_}\t\tTime: {time_}"
        )
        self.clock_job = self.root.after(1000, self.update_date_time)

    def logout(self):
        if not messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=self.root):
            return
        self._cancel_jobs()
        launch_login(default_role="Employee")
        self.root.destroy()

    def exit_app(self):
        if not messagebox.askyesno("Exit", "Are you sure you want to exit?", parent=self.root):
            return
        self._cancel_jobs()
        self.root.destroy()

    def print_bill(self):
        if self.chk_print != 1:
            messagebox.showinfo("Print", "Please generate a bill first to print the receipt.", parent=self.root)
            return
        try:
            fd, temp_path = tempfile.mkstemp(suffix=".txt")
            with os.fdopen(fd, "w", encoding="utf-8") as fp:
                fp.write(self.txt_bill_area.get("1.0", "end-1c"))
            os.startfile(temp_path, "print")
            messagebox.showinfo("Print", "Receipt sent to the default printer.", parent=self.root)
        except Exception as ex:
            messagebox.showerror(
                "Print Error",
                f"Could not print automatically ({str(ex)}).\n"
                f"Your bill is saved in:\n{os.path.join(BILL_DIR, f'{self.invoice}.txt')}",
                parent=self.root,
            )


if __name__ == "__main__":
    ensure_db()
    user = consume_session(extract_session_arg(), required_role="Employee")
    if user is None:
        launch_login(default_role="Employee")
    else:
        root = Tk()
        obj = billClass(root, current_user=user)
        root.mainloop()
