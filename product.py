from tkinter import *
from tkinter import ttk, messagebox

from auth import (
    connect_db,
    consume_session,
    ensure_db,
    extract_session_arg,
    launch_login,
)

_SEARCH_COLUMNS = {
    "Category": "Category",
    "Supplier": "Supplier",
    "Name": "name",
}


class productClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+260+180")
        self.root.title("Manage Products | Inventory Management System")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        # ----------- variables -------------
        self.var_cat = StringVar()
        self.var_sup = StringVar()
        self.var_pid = StringVar()
        self.var_name = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_status = StringVar()
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()

        self.cat_list = []
        self.sup_list = []
        self.fetch_cat_sup()

        product_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        product_frame.place(x=10, y=10, width=450, height=480)

        Label(
            product_frame,
            text="Manage Product Details",
            font=("goudy old style", 18, "bold"),
            bg="#0f4d7d",
            fg="white",
        ).pack(side=TOP, fill=X)

        Label(product_frame, text="Category", font=("goudy old style", 17), bg="white").place(x=30, y=60)
        Label(product_frame, text="Supplier", font=("goudy old style", 17), bg="white").place(x=30, y=110)
        Label(product_frame, text="Name", font=("goudy old style", 17), bg="white").place(x=30, y=160)
        Label(product_frame, text="Price", font=("goudy old style", 17), bg="white").place(x=30, y=210)
        Label(product_frame, text="Quantity", font=("goudy old style", 17), bg="white").place(x=30, y=260)
        Label(product_frame, text="Status", font=("goudy old style", 17), bg="white").place(x=30, y=310)

        self.cmb_cat = ttk.Combobox(
            product_frame,
            textvariable=self.var_cat,
            values=self.cat_list,
            state="readonly",
            justify=CENTER,
            font=("goudy old style", 15),
        )
        self.cmb_cat.place(x=150, y=60, width=250)
        self.cmb_cat.current(0)

        self.cmb_sup = ttk.Combobox(
            product_frame,
            textvariable=self.var_sup,
            values=self.sup_list,
            state="readonly",
            justify=CENTER,
            font=("goudy old style", 15),
        )
        self.cmb_sup.place(x=150, y=110, width=250)
        self.cmb_sup.current(0)

        Entry(product_frame, textvariable=self.var_name, font=("goudy old style", 15), bg="lightyellow").place(
            x=150, y=160, width=250
        )
        Entry(product_frame, textvariable=self.var_price, font=("goudy old style", 15), bg="lightyellow").place(
            x=150, y=210, width=250
        )
        Entry(product_frame, textvariable=self.var_qty, font=("goudy old style", 15), bg="lightyellow").place(
            x=150, y=260, width=250
        )

        self.cmb_status = ttk.Combobox(
            product_frame,
            textvariable=self.var_status,
            values=("Active", "Inactive"),
            state="readonly",
            justify=CENTER,
            font=("goudy old style", 15),
        )
        self.cmb_status.place(x=150, y=310, width=250)
        self.cmb_status.current(0)

        # -------------- buttons -----------------
        Button(
            product_frame,
            text="Save",
            command=self.add,
            font=("goudy old style", 15),
            bg="#2196f3",
            fg="white",
            cursor="hand2",
        ).place(x=10, y=400, width=100, height=40)
        Button(
            product_frame,
            text="Update",
            command=self.update,
            font=("goudy old style", 15),
            bg="#4caf50",
            fg="white",
            cursor="hand2",
        ).place(x=120, y=400, width=100, height=40)
        Button(
            product_frame,
            text="Delete",
            command=self.delete,
            font=("goudy old style", 15),
            bg="#f44336",
            fg="white",
            cursor="hand2",
        ).place(x=230, y=400, width=100, height=40)
        Button(
            product_frame,
            text="Clear",
            command=self.clear,
            font=("goudy old style", 15),
            bg="#607d8b",
            fg="white",
            cursor="hand2",
        ).place(x=340, y=400, width=100, height=40)

        # ---------- Search Frame -------------
        search_frame = LabelFrame(
            self.root,
            text="Search Product",
            font=("goudy old style", 12, "bold"),
            bd=2,
            relief=RIDGE,
            bg="white",
        )
        search_frame.place(x=475, y=10, width=615, height=78)

        cmb_search = ttk.Combobox(
            search_frame,
            textvariable=self.var_searchby,
            values=("Select", "Category", "Supplier", "Name"),
            state="readonly",
            justify=CENTER,
            font=("goudy old style", 14),
        )
        cmb_search.place(x=10, y=10, width=140)
        cmb_search.current(0)

        Entry(
            search_frame,
            textvariable=self.var_searchtxt,
            font=("goudy old style", 14),
            bg="lightyellow",
        ).place(x=160, y=10, width=190, height=29)
        Button(
            search_frame,
            text="Search",
            command=self.search,
            font=("goudy old style", 14),
            bg="#4caf50",
            fg="white",
            cursor="hand2",
        ).place(x=360, y=9, width=118, height=30)
        Button(
            search_frame,
            text="Show All",
            command=self.clear,
            font=("goudy old style", 14),
            bg="#083531",
            fg="white",
            cursor="hand2",
        ).place(x=486, y=9, width=115, height=30)

        # ------------ product details table -------------
        table_frame = Frame(self.root, bd=3, relief=RIDGE)
        table_frame.place(x=475, y=98, width=615, height=392)

        scrolly = Scrollbar(table_frame, orient=VERTICAL)
        scrollx = Scrollbar(table_frame, orient=HORIZONTAL)

        self.ProductTable = ttk.Treeview(
            table_frame,
            columns=("pid", "Category", "Supplier", "name", "price", "qty", "status"),
            yscrollcommand=scrolly.set,
            xscrollcommand=scrollx.set,
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.ProductTable.xview)
        scrolly.config(command=self.ProductTable.yview)

        columns = [
            ("pid", "P ID", 55),
            ("Category", "Category", 95),
            ("Supplier", "Supplier", 95),
            ("name", "Name", 115),
            ("price", "Price", 75),
            ("qty", "Qty", 60),
            ("status", "Status", 80),
        ]
        for col, text, width in columns:
            self.ProductTable.heading(col, text=text)
            self.ProductTable.column(col, width=width)
        self.ProductTable["show"] = "headings"
        self.ProductTable.pack(fill=BOTH, expand=1)
        self.ProductTable.bind("<ButtonRelease-1>", self.get_data)
        self.show()

    def fetch_cat_sup(self):
        self.cat_list = ["Empty"]
        self.sup_list = ["Empty"]
        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT name FROM category ORDER BY name ASC")
            cats = cur.fetchall()
            if cats:
                self.cat_list = ["Select"] + [row[0] for row in cats]
            cur.execute("SELECT name FROM supplier ORDER BY name ASC")
            sups = cur.fetchall()
            if sups:
                self.sup_list = ["Select"] + [row[0] for row in sups]
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def _validate_inputs(self):
        cat = self.var_cat.get().strip()
        sup = self.var_sup.get().strip()
        name = self.var_name.get().strip()
        price_s = self.var_price.get().strip()
        qty_s = self.var_qty.get().strip()

        if cat in ("", "Select", "Empty") or sup in ("", "Select", "Empty"):
            messagebox.showerror("Error", "Please select a valid Category and Supplier.", parent=self.root)
            return None
        if not name or not price_s or not qty_s:
            messagebox.showerror("Error", "Name, Price, and Quantity are required.", parent=self.root)
            return None
        try:
            price = float(price_s)
            qty = int(qty_s)
            if price < 0 or qty < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror(
                "Error",
                "Price must be a non-negative number and Quantity must be a non-negative integer.",
                parent=self.root,
            )
            return None
        return cat, sup, name, f"{price:.2f}", str(qty), self.var_status.get()

    def add(self):
        validated = self._validate_inputs()
        if validated is None:
            return
        cat, sup, name, price, qty, status = validated

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT pid FROM product WHERE LOWER(name)=LOWER(?)", (name,))
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "Product already exists.", parent=self.root)
                return
            cur.execute(
                "INSERT INTO product(Category,Supplier,name,price,qty,status) VALUES(?,?,?,?,?,?)",
                (cat, sup, name, price, qty, status),
            )
            con.commit()
            messagebox.showinfo("Success", "Product Added Successfully.", parent=self.root)
            self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def show(self):
        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT pid,Category,Supplier,name,price,qty,status FROM product ORDER BY pid ASC")
            rows = cur.fetchall()
            self.ProductTable.delete(*self.ProductTable.get_children())
            for row in rows:
                self.ProductTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def get_data(self, _ev):
        f = self.ProductTable.focus()
        if not f:
            return
        row = self.ProductTable.item(f).get("values")
        if not row or len(row) < 7:
            return
        self.var_pid.set(str(row[0]))
        self.var_cat.set(str(row[1]))
        self.var_sup.set(str(row[2]))
        self.var_name.set(str(row[3]))
        self.var_price.set(str(row[4]))
        self.var_qty.set(str(row[5]))
        self.var_status.set(str(row[6]))

    def update(self):
        pid = self.var_pid.get().strip()
        if not pid:
            messagebox.showerror("Error", "Please select a product from the list.", parent=self.root)
            return
        validated = self._validate_inputs()
        if validated is None:
            return
        cat, sup, name, price, qty, status = validated

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT pid FROM product WHERE pid=?", (pid,))
            if cur.fetchone() is None:
                messagebox.showerror("Error", "Invalid Product.", parent=self.root)
                return
            cur.execute(
                "SELECT pid FROM product WHERE LOWER(name)=LOWER(?) AND pid<>?",
                (name, pid),
            )
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "Another product with this name already exists.", parent=self.root)
                return
            cur.execute(
                "UPDATE product SET Category=?,Supplier=?,name=?,price=?,qty=?,status=? WHERE pid=?",
                (cat, sup, name, price, qty, status, pid),
            )
            con.commit()
            messagebox.showinfo("Success", "Product Updated Successfully.", parent=self.root)
            self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def delete(self):
        pid = self.var_pid.get().strip()
        if not pid:
            messagebox.showerror("Error", "Select a product from the list.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT pid FROM product WHERE pid=?", (pid,))
            if cur.fetchone() is None:
                messagebox.showerror("Error", "Invalid Product.", parent=self.root)
                return
            if messagebox.askyesno("Confirm", "Do you really want to delete this product?", parent=self.root):
                cur.execute("DELETE FROM product WHERE pid=?", (pid,))
                con.commit()
                messagebox.showinfo("Delete", "Product Deleted Successfully.", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def clear(self):
        self.fetch_cat_sup()
        self.cmb_cat.config(values=self.cat_list)
        self.cmb_sup.config(values=self.sup_list)
        self.var_cat.set(self.cat_list[0])
        self.var_sup.set(self.sup_list[0])
        self.var_name.set("")
        self.var_price.set("")
        self.var_qty.set("")
        self.var_status.set("Active")
        self.var_pid.set("")
        self.var_searchby.set("Select")
        self.var_searchtxt.set("")
        self.show()

    def search(self):
        search_by = self.var_searchby.get()
        search_txt = self.var_searchtxt.get().strip()
        column = _SEARCH_COLUMNS.get(search_by)

        if column is None:
            messagebox.showerror("Error", "Select a 'Search By' option.", parent=self.root)
            return
        if not search_txt:
            messagebox.showerror("Error", "Search input is required.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute(
                f"SELECT pid,Category,Supplier,name,price,qty,status "
                f"FROM product WHERE {column} LIKE ?",
                (f"%{search_txt}%",),
            )
            rows = cur.fetchall()
            if rows:
                self.ProductTable.delete(*self.ProductTable.get_children())
                for row in rows:
                    self.ProductTable.insert("", END, values=row)
            else:
                messagebox.showinfo("Search", "No record found.", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()


if __name__ == "__main__":
    ensure_db()
    user = consume_session(extract_session_arg(), required_role="Admin")
    if user is None:
        launch_login(default_role="Admin")
    else:
        root = Tk()
        obj = productClass(root)
        root.mainloop()
