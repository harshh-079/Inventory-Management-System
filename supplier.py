from tkinter import *
from tkinter import ttk, messagebox

from auth import (
    connect_db,
    consume_session,
    ensure_db,
    extract_session_arg,
    launch_login,
)


class supplierClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+260+180")
        self.root.title("Manage Suppliers | Inventory Management System")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        # ------------ all variables --------------
        self.var_searchtxt = StringVar()
        self.var_sup_invoice = StringVar()
        self.var_name = StringVar()
        self.var_contact = StringVar()

        # -------------- title ---------------
        Label(
            self.root,
            text="Supplier Details",
            font=("goudy old style", 20, "bold"),
            bg="#0f4d7d",
            fg="white",
        ).place(x=50, y=10, width=1030, height=42)

        # ---------- Search Controls (aligned without overlap) -------------
        Label(self.root, text="Invoice No.", bg="white", font=("goudy old style", 14)).place(x=680, y=75)
        Entry(
            self.root,
            textvariable=self.var_searchtxt,
            font=("goudy old style", 14),
            bg="lightyellow",
        ).place(x=780, y=75, width=130, height=28)
        Button(
            self.root,
            command=self.search,
            text="Search",
            font=("goudy old style", 14),
            bg="#4caf50",
            fg="white",
            cursor="hand2",
        ).place(x=918, y=74, width=82, height=30)
        Button(
            self.root,
            command=self.clear,
            text="All",
            font=("goudy old style", 14),
            bg="#083531",
            fg="white",
            cursor="hand2",
        ).place(x=1008, y=74, width=72, height=30)

        # -------------- content ---------------
        Label(self.root, text="Invoice No.", font=("goudy old style", 15), bg="white").place(x=50, y=80)
        Entry(self.root, textvariable=self.var_sup_invoice, font=("goudy old style", 15), bg="lightyellow").place(
            x=180, y=80, width=220
        )

        Label(self.root, text="Name", font=("goudy old style", 15), bg="white").place(x=50, y=122)
        Entry(self.root, textvariable=self.var_name, font=("goudy old style", 15), bg="lightyellow").place(
            x=180, y=122, width=220
        )

        Label(self.root, text="Contact", font=("goudy old style", 15), bg="white").place(x=50, y=164)
        Entry(self.root, textvariable=self.var_contact, font=("goudy old style", 15), bg="lightyellow").place(
            x=180, y=164, width=220
        )

        Label(self.root, text="Description", font=("goudy old style", 15), bg="white").place(x=50, y=206)
        self.txt_desc = Text(self.root, font=("goudy old style", 14), bg="lightyellow")
        self.txt_desc.place(x=180, y=206, width=470, height=130)

        # -------------- buttons -----------------
        Button(
            self.root,
            text="Save",
            command=self.add,
            font=("goudy old style", 15),
            bg="#2196f3",
            fg="white",
            cursor="hand2",
        ).place(x=180, y=370, width=110, height=36)
        Button(
            self.root,
            text="Update",
            command=self.update,
            font=("goudy old style", 15),
            bg="#4caf50",
            fg="white",
            cursor="hand2",
        ).place(x=300, y=370, width=110, height=36)
        Button(
            self.root,
            text="Delete",
            command=self.delete,
            font=("goudy old style", 15),
            bg="#f44336",
            fg="white",
            cursor="hand2",
        ).place(x=420, y=370, width=110, height=36)
        Button(
            self.root,
            text="Clear",
            command=self.clear,
            font=("goudy old style", 15),
            bg="#607d8b",
            fg="white",
            cursor="hand2",
        ).place(x=540, y=370, width=110, height=36)

        # ------------ supplier details table -------------
        sup_frame = Frame(self.root, bd=3, relief=RIDGE)
        sup_frame.place(x=680, y=118, width=400, height=352)

        scrolly = Scrollbar(sup_frame, orient=VERTICAL)
        scrollx = Scrollbar(sup_frame, orient=HORIZONTAL)

        self.SupplierTable = ttk.Treeview(
            sup_frame,
            columns=("invoice", "name", "contact", "desc"),
            yscrollcommand=scrolly.set,
            xscrollcommand=scrollx.set,
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.SupplierTable.xview)
        scrolly.config(command=self.SupplierTable.yview)
        self.SupplierTable.heading("invoice", text="Invoice")
        self.SupplierTable.heading("name", text="Name")
        self.SupplierTable.heading("contact", text="Contact")
        self.SupplierTable.heading("desc", text="Description")
        self.SupplierTable["show"] = "headings"
        self.SupplierTable.column("invoice", width=75)
        self.SupplierTable.column("name", width=110)
        self.SupplierTable.column("contact", width=95)
        self.SupplierTable.column("desc", width=120)
        self.SupplierTable.pack(fill=BOTH, expand=1)
        self.SupplierTable.bind("<ButtonRelease-1>", self.get_data)
        self.show()

    def add(self):
        invoice = self.var_sup_invoice.get().strip()
        name = self.var_name.get().strip()
        if not invoice or not name:
            messagebox.showerror("Error", "Invoice No. and Name are required.", parent=self.root)
            return
        if not invoice.isdigit():
            messagebox.showerror("Error", "Invoice No. must be a number.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT invoice FROM supplier WHERE invoice=?", (int(invoice),))
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "Invoice No. is already assigned.", parent=self.root)
                return
            cur.execute(
                "INSERT INTO supplier(invoice,name,contact,desc) VALUES(?,?,?,?)",
                (
                    int(invoice),
                    name,
                    self.var_contact.get().strip(),
                    self.txt_desc.get("1.0", "end-1c").strip(),
                ),
            )
            con.commit()
            messagebox.showinfo("Success", "Supplier Added Successfully.", parent=self.root)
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
            cur.execute("SELECT invoice,name,contact,desc FROM supplier ORDER BY invoice ASC")
            rows = cur.fetchall()
            self.SupplierTable.delete(*self.SupplierTable.get_children())
            for row in rows:
                self.SupplierTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def get_data(self, _ev):
        f = self.SupplierTable.focus()
        if not f:
            return
        row = self.SupplierTable.item(f).get("values")
        if not row or len(row) < 4:
            return
        self.var_sup_invoice.set(str(row[0]))
        self.var_name.set(str(row[1]))
        self.var_contact.set(str(row[2]))
        self.txt_desc.delete("1.0", END)
        self.txt_desc.insert(END, str(row[3]))

    def update(self):
        invoice = self.var_sup_invoice.get().strip()
        name = self.var_name.get().strip()
        if not invoice or not name:
            messagebox.showerror("Error", "Invoice No. and Name are required.", parent=self.root)
            return
        if not invoice.isdigit():
            messagebox.showerror("Error", "Invoice No. must be a number.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT invoice FROM supplier WHERE invoice=?", (int(invoice),))
            if cur.fetchone() is None:
                messagebox.showerror("Error", "Invalid Invoice No.", parent=self.root)
                return
            cur.execute(
                "UPDATE supplier SET name=?,contact=?,desc=? WHERE invoice=?",
                (
                    name,
                    self.var_contact.get().strip(),
                    self.txt_desc.get("1.0", "end-1c").strip(),
                    int(invoice),
                ),
            )
            con.commit()
            messagebox.showinfo("Success", "Supplier Updated Successfully.", parent=self.root)
            self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def delete(self):
        invoice = self.var_sup_invoice.get().strip()
        if not invoice:
            messagebox.showerror("Error", "Invoice No. is required.", parent=self.root)
            return
        if not invoice.isdigit():
            messagebox.showerror("Error", "Invoice No. must be a number.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT invoice FROM supplier WHERE invoice=?", (int(invoice),))
            if cur.fetchone() is None:
                messagebox.showerror("Error", "Invalid Invoice No.", parent=self.root)
                return
            if messagebox.askyesno("Confirm", "Do you really want to delete this supplier?", parent=self.root):
                cur.execute("DELETE FROM supplier WHERE invoice=?", (int(invoice),))
                con.commit()
                messagebox.showinfo("Delete", "Supplier Deleted Successfully.", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def clear(self):
        self.var_sup_invoice.set("")
        self.var_name.set("")
        self.var_contact.set("")
        self.txt_desc.delete("1.0", END)
        self.var_searchtxt.set("")
        self.show()

    def search(self):
        invoice = self.var_searchtxt.get().strip()
        if not invoice:
            messagebox.showerror("Error", "Invoice No. is required.", parent=self.root)
            return
        if not invoice.isdigit():
            messagebox.showerror("Error", "Invoice No. must be a number.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute(
                "SELECT invoice,name,contact,desc FROM supplier WHERE invoice=?",
                (int(invoice),),
            )
            row = cur.fetchone()
            if row is not None:
                self.SupplierTable.delete(*self.SupplierTable.get_children())
                self.SupplierTable.insert("", END, values=row)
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
        obj = supplierClass(root)
        root.mainloop()
