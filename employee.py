from tkinter import *
from tkinter import ttk, messagebox

from auth import (
    connect_db,
    consume_session,
    ensure_db,
    extract_session_arg,
    hash_password,
    launch_login,
)

_SEARCH_COLUMNS = {
    "Email": "email",
    "Name": "name",
    "Contact": "contact",
}


class employeeClass:
    def __init__(self, root, current_user=None):
        self.root = root
        self.current_user = current_user
        self.root.geometry("1100x520+260+180")
        self.root.title("Manage Employees | Inventory Management System")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        # ------------ all variables --------------
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()
        self.var_emp_id = StringVar()
        self.var_gender = StringVar()
        self.var_contact = StringVar()
        self.var_name = StringVar()
        self.var_dob = StringVar()
        self.var_doj = StringVar()
        self.var_email = StringVar()
        self.var_pass = StringVar()
        self.var_utype = StringVar()
        self.var_salary = StringVar()

        # ---------- Search Frame -------------
        search_frame = LabelFrame(
            self.root,
            text="Search Employee",
            font=("goudy old style", 12, "bold"),
            bd=2,
            relief=RIDGE,
            bg="white",
        )
        search_frame.place(x=200, y=15, width=700, height=70)

        cmb_search = ttk.Combobox(
            search_frame,
            textvariable=self.var_searchby,
            values=("Select", "Email", "Name", "Contact"),
            state="readonly",
            justify=CENTER,
            font=("goudy old style", 14),
        )
        cmb_search.place(x=10, y=10, width=155)
        cmb_search.current(0)

        Entry(
            search_frame,
            textvariable=self.var_searchtxt,
            font=("goudy old style", 14),
            bg="lightyellow",
        ).place(x=175, y=10, width=220, height=29)
        Button(
            search_frame,
            command=self.search,
            text="Search",
            font=("goudy old style", 14),
            bg="#4caf50",
            fg="white",
            cursor="hand2",
        ).place(x=408, y=9, width=130, height=30)
        Button(
            search_frame,
            command=self.clear,
            text="Show All",
            font=("goudy old style", 14),
            bg="#083531",
            fg="white",
            cursor="hand2",
        ).place(x=548, y=9, width=130, height=30)

        # -------------- title ---------------
        Label(
            self.root,
            text="Employee & Account Details",
            font=("goudy old style", 15, "bold"),
            bg="#0f4d7d",
            fg="white",
        ).place(x=50, y=98, width=1000, height=30)

        # -------------- content ---------------
        # row 1
        Label(self.root, text="Emp ID", font=("goudy old style", 15), bg="white").place(x=50, y=145)
        Label(self.root, text="Gender", font=("goudy old style", 15), bg="white").place(x=370, y=145)
        Label(self.root, text="Contact", font=("goudy old style", 15), bg="white").place(x=740, y=145)

        Entry(self.root, textvariable=self.var_emp_id, font=("goudy old style", 15), bg="lightyellow").place(
            x=150, y=145, width=185
        )
        cmb_gender = ttk.Combobox(
            self.root,
            textvariable=self.var_gender,
            values=("Select", "Male", "Female", "Other"),
            state="readonly",
            justify=CENTER,
            font=("goudy old style", 15),
        )
        cmb_gender.place(x=500, y=145, width=190)
        cmb_gender.current(0)
        Entry(self.root, textvariable=self.var_contact, font=("goudy old style", 15), bg="lightyellow").place(
            x=850, y=145, width=190
        )

        # row 2
        Label(self.root, text="Name", font=("goudy old style", 15), bg="white").place(x=50, y=185)
        Label(self.root, text="D.O.B.", font=("goudy old style", 15), bg="white").place(x=370, y=185)
        Label(self.root, text="D.O.J.", font=("goudy old style", 15), bg="white").place(x=740, y=185)

        Entry(self.root, textvariable=self.var_name, font=("goudy old style", 15), bg="lightyellow").place(
            x=150, y=185, width=185
        )
        Entry(self.root, textvariable=self.var_dob, font=("goudy old style", 15), bg="lightyellow").place(
            x=500, y=185, width=190
        )
        Entry(self.root, textvariable=self.var_doj, font=("goudy old style", 15), bg="lightyellow").place(
            x=850, y=185, width=190
        )

        # row 3
        Label(self.root, text="Email", font=("goudy old style", 15), bg="white").place(x=50, y=225)
        Label(self.root, text="Password", font=("goudy old style", 15), bg="white").place(x=370, y=225)
        Label(self.root, text="User Type", font=("goudy old style", 15), bg="white").place(x=740, y=225)

        Entry(self.root, textvariable=self.var_email, font=("goudy old style", 15), bg="lightyellow").place(
            x=150, y=225, width=185
        )
        Entry(
            self.root,
            textvariable=self.var_pass,
            show="*",
            font=("goudy old style", 15),
            bg="lightyellow",
        ).place(x=500, y=225, width=190)
        cmb_utype = ttk.Combobox(
            self.root,
            textvariable=self.var_utype,
            values=("Admin", "Employee"),
            state="readonly",
            justify=CENTER,
            font=("goudy old style", 15),
        )
        cmb_utype.place(x=850, y=225, width=190)
        cmb_utype.current(1)

        Label(
            self.root,
            text="(Leave Password blank on Update to keep existing password)",
            font=("times new roman", 9, "italic"),
            bg="white",
            fg="#64748b",
        ).place(x=500, y=253)

        # row 4
        Label(self.root, text="Address", font=("goudy old style", 15), bg="white").place(x=50, y=272)
        Label(self.root, text="Salary", font=("goudy old style", 15), bg="white").place(x=500, y=275)

        self.txt_address = Text(self.root, font=("goudy old style", 14), bg="lightyellow")
        self.txt_address.place(x=150, y=272, width=310, height=62)
        Entry(self.root, textvariable=self.var_salary, font=("goudy old style", 15), bg="lightyellow").place(
            x=600, y=275, width=190
        )

        # -------------- buttons -----------------
        Button(
            self.root,
            text="Save",
            command=self.add,
            font=("goudy old style", 15),
            bg="#2196f3",
            fg="white",
            cursor="hand2",
        ).place(x=500, y=312, width=120, height=30)
        Button(
            self.root,
            text="Update",
            command=self.update,
            font=("goudy old style", 15),
            bg="#4caf50",
            fg="white",
            cursor="hand2",
        ).place(x=632, y=312, width=120, height=30)
        Button(
            self.root,
            text="Delete",
            command=self.delete,
            font=("goudy old style", 15),
            bg="#f44336",
            fg="white",
            cursor="hand2",
        ).place(x=764, y=312, width=120, height=30)
        Button(
            self.root,
            text="Clear",
            command=self.clear,
            font=("goudy old style", 15),
            bg="#607d8b",
            fg="white",
            cursor="hand2",
        ).place(x=896, y=312, width=120, height=30)

        # ------------ employee details table -------------
        emp_frame = Frame(self.root, bd=3, relief=RIDGE)
        emp_frame.place(x=0, y=358, relwidth=1, height=162)

        scrolly = Scrollbar(emp_frame, orient=VERTICAL)
        scrollx = Scrollbar(emp_frame, orient=HORIZONTAL)

        self.EmployeeTable = ttk.Treeview(
            emp_frame,
            columns=("eid", "name", "email", "gender", "contact", "dob", "doj", "pass", "utype", "address", "salary"),
            yscrollcommand=scrolly.set,
            xscrollcommand=scrollx.set,
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.EmployeeTable.xview)
        scrolly.config(command=self.EmployeeTable.yview)

        headings = [
            ("eid", "EMP ID", 75),
            ("name", "Name", 110),
            ("email", "Email", 145),
            ("gender", "Gender", 75),
            ("contact", "Contact", 100),
            ("dob", "D.O.B", 90),
            ("doj", "D.O.J", 90),
            ("pass", "Password", 85),
            ("utype", "User Type", 85),
            ("address", "Address", 145),
            ("salary", "Salary", 85),
        ]
        for col, text, width in headings:
            self.EmployeeTable.heading(col, text=text)
            self.EmployeeTable.column(col, width=width)
        self.EmployeeTable["show"] = "headings"
        self.EmployeeTable.pack(fill=BOTH, expand=1)
        self.EmployeeTable.bind("<ButtonRelease-1>", self.get_data)
        self.show()

    def _masked_row(self, row):
        row = list(row)
        row[7] = "********"
        return tuple(row)

    def add(self):
        emp_id = self.var_emp_id.get().strip()
        name = self.var_name.get().strip()
        email = self.var_email.get().strip()
        password = self.var_pass.get()

        if not emp_id or not name or not email or not password:
            messagebox.showerror(
                "Error",
                "Employee ID, Name, Email, and Password are required.",
                parent=self.root,
            )
            return
        if not emp_id.isdigit():
            messagebox.showerror("Error", "Employee ID must be a number.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT eid FROM employee WHERE eid=?", (int(emp_id),))
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "This Employee ID is already assigned.", parent=self.root)
                return

            cur.execute("SELECT eid FROM employee WHERE LOWER(email)=LOWER(?)", (email,))
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "This Email is already registered.", parent=self.root)
                return

            cur.execute(
                "INSERT INTO employee(eid,name,email,gender,contact,dob,doj,pass,utype,address,salary) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (
                    int(emp_id),
                    name,
                    email,
                    self.var_gender.get(),
                    self.var_contact.get().strip(),
                    self.var_dob.get().strip(),
                    self.var_doj.get().strip(),
                    hash_password(password),
                    self.var_utype.get(),
                    self.txt_address.get("1.0", "end-1c").strip(),
                    self.var_salary.get().strip(),
                ),
            )
            con.commit()
            messagebox.showinfo("Success", "Employee Added Successfully.", parent=self.root)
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
            cur.execute(
                "SELECT eid,name,email,gender,contact,dob,doj,pass,utype,address,salary "
                "FROM employee ORDER BY eid ASC"
            )
            rows = cur.fetchall()
            self.EmployeeTable.delete(*self.EmployeeTable.get_children())
            for row in rows:
                self.EmployeeTable.insert("", END, values=self._masked_row(row))
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def get_data(self, _ev):
        f = self.EmployeeTable.focus()
        if not f:
            return
        row = self.EmployeeTable.item(f).get("values")
        if not row or len(row) < 11:
            return
        self.var_emp_id.set(str(row[0]))
        self.var_name.set(str(row[1]))
        self.var_email.set(str(row[2]))
        self.var_gender.set(str(row[3]))
        self.var_contact.set(str(row[4]))
        self.var_dob.set(str(row[5]))
        self.var_doj.set(str(row[6]))
        # Keep password box blank so users don't accidentally overwrite with asterisks
        self.var_pass.set("")
        self.var_utype.set(str(row[8]))
        self.txt_address.delete("1.0", END)
        self.txt_address.insert(END, str(row[9]))
        self.var_salary.set(str(row[10]))

    def update(self):
        emp_id = self.var_emp_id.get().strip()
        name = self.var_name.get().strip()
        email = self.var_email.get().strip()
        new_password = self.var_pass.get()
        new_utype = self.var_utype.get()

        if not emp_id or not name or not email:
            messagebox.showerror(
                "Error",
                "Employee ID, Name, and Email are required.",
                parent=self.root,
            )
            return
        if not emp_id.isdigit():
            messagebox.showerror("Error", "Employee ID must be a number.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT pass, utype FROM employee WHERE eid=?", (int(emp_id),))
            existing = cur.fetchone()
            if existing is None:
                messagebox.showerror("Error", "Invalid Employee ID.", parent=self.root)
                return

            cur.execute(
                "SELECT eid FROM employee WHERE LOWER(email)=LOWER(?) AND eid<>?",
                (email, int(emp_id)),
            )
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "This Email is already assigned to another user.", parent=self.root)
                return

            old_pass, old_utype = existing
            if old_utype == "Admin" and new_utype != "Admin":
                admin_count = cur.execute("SELECT COUNT(*) FROM employee WHERE utype='Admin'").fetchone()[0]
                if admin_count <= 1:
                    messagebox.showerror(
                        "Not Allowed",
                        "Cannot demote the last remaining Admin account.",
                        parent=self.root,
                    )
                    return

            final_pass = hash_password(new_password) if new_password else old_pass

            cur.execute(
                "UPDATE employee SET name=?,email=?,gender=?,contact=?,dob=?,doj=?,pass=?,utype=?,address=?,salary=? "
                "WHERE eid=?",
                (
                    name,
                    email,
                    self.var_gender.get(),
                    self.var_contact.get().strip(),
                    self.var_dob.get().strip(),
                    self.var_doj.get().strip(),
                    final_pass,
                    new_utype,
                    self.txt_address.get("1.0", "end-1c").strip(),
                    self.var_salary.get().strip(),
                    int(emp_id),
                ),
            )
            con.commit()
            messagebox.showinfo("Success", "Employee Updated Successfully.", parent=self.root)
            self.var_pass.set("")
            self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def delete(self):
        emp_id = self.var_emp_id.get().strip()
        if not emp_id:
            messagebox.showerror("Error", "Employee ID is required.", parent=self.root)
            return
        if not emp_id.isdigit():
            messagebox.showerror("Error", "Employee ID must be a number.", parent=self.root)
            return

        if self.current_user is not None and int(emp_id) == int(self.current_user["eid"]):
            messagebox.showerror(
                "Not Allowed",
                "You cannot delete the currently logged-in Admin account.",
                parent=self.root,
            )
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT utype FROM employee WHERE eid=?", (int(emp_id),))
            row = cur.fetchone()
            if row is None:
                messagebox.showerror("Error", "Invalid Employee ID.", parent=self.root)
                return

            if row[0] == "Admin":
                admin_count = cur.execute("SELECT COUNT(*) FROM employee WHERE utype='Admin'").fetchone()[0]
                if admin_count <= 1:
                    messagebox.showerror(
                        "Not Allowed",
                        "Cannot delete the last remaining Admin account.",
                        parent=self.root,
                    )
                    return

            if messagebox.askyesno("Confirm", "Do you really want to delete this account?", parent=self.root):
                cur.execute("DELETE FROM employee WHERE eid=?", (int(emp_id),))
                con.commit()
                messagebox.showinfo("Delete", "Employee Deleted Successfully.", parent=self.root)
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def clear(self):
        self.var_emp_id.set("")
        self.var_name.set("")
        self.var_email.set("")
        self.var_gender.set("Select")
        self.var_contact.set("")
        self.var_dob.set("")
        self.var_doj.set("")
        self.var_pass.set("")
        self.var_utype.set("Employee")
        self.txt_address.delete("1.0", END)
        self.var_salary.set("")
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
                f"SELECT eid,name,email,gender,contact,dob,doj,pass,utype,address,salary "
                f"FROM employee WHERE {column} LIKE ?",
                (f"%{search_txt}%",),
            )
            rows = cur.fetchall()
            if rows:
                self.EmployeeTable.delete(*self.EmployeeTable.get_children())
                for row in rows:
                    self.EmployeeTable.insert("", END, values=self._masked_row(row))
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
        obj = employeeClass(root, current_user=user)
        root.mainloop()
