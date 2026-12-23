import os
from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from auth import (
    IMAGES_DIR,
    connect_db,
    consume_session,
    ensure_db,
    extract_session_arg,
    launch_login,
)


class categoryClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+260+180")
        self.root.title("Manage Categories | Inventory Management System")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        # ------------ variables -------------
        self.var_cat_id = StringVar()
        self.var_name = StringVar()

        # --------------- title ---------------------
        Label(
            self.root,
            text="Manage Product Category",
            font=("goudy old style", 30),
            bg="#184a45",
            fg="white",
            bd=3,
            relief=RIDGE,
        ).pack(side=TOP, fill=X, padx=10, pady=20)

        Label(self.root, text="Enter Category Name", font=("goudy old style", 26), bg="white").place(x=50, y=100)
        Entry(self.root, textvariable=self.var_name, bg="lightyellow", font=("goudy old style", 18)).place(
            x=50, y=165, width=300
        )

        Button(
            self.root,
            text="ADD",
            command=self.add,
            font=("goudy old style", 15),
            bg="#4caf50",
            fg="white",
            cursor="hand2",
        ).place(x=360, y=165, width=150, height=34)
        Button(
            self.root,
            text="Delete",
            command=self.delete,
            font=("goudy old style", 15),
            bg="red",
            fg="white",
            cursor="hand2",
        ).place(x=520, y=165, width=150, height=34)

        # ------------ category details table -------------
        cat_frame = Frame(self.root, bd=3, relief=RIDGE)
        cat_frame.place(x=700, y=100, width=380, height=110)

        scrolly = Scrollbar(cat_frame, orient=VERTICAL)
        scrollx = Scrollbar(cat_frame, orient=HORIZONTAL)

        self.CategoryTable = ttk.Treeview(
            cat_frame,
            columns=("cid", "name"),
            yscrollcommand=scrolly.set,
            xscrollcommand=scrollx.set,
        )
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.CategoryTable.xview)
        scrolly.config(command=self.CategoryTable.yview)
        self.CategoryTable.heading("cid", text="C ID")
        self.CategoryTable.heading("name", text="Name")
        self.CategoryTable["show"] = "headings"
        self.CategoryTable.column("cid", width=90)
        self.CategoryTable.column("name", width=220)
        self.CategoryTable.pack(fill=BOTH, expand=1)
        self.CategoryTable.bind("<ButtonRelease-1>", self.get_data)
        self.show()

        # ----------------- images ---------------------
        img1_path = os.path.join(IMAGES_DIR, "cat.jpg")
        if os.path.exists(img1_path):
            im1 = Image.open(img1_path).resize((500, 250))
            self.im1 = ImageTk.PhotoImage(im1)
            Label(self.root, image=self.im1, bd=2, relief=RAISED).place(x=50, y=225)

        img2_path = os.path.join(IMAGES_DIR, "category.jpg")
        if os.path.exists(img2_path):
            im2 = Image.open(img2_path).resize((500, 250))
            self.im2 = ImageTk.PhotoImage(im2)
            Label(self.root, image=self.im2, bd=2, relief=RAISED).place(x=580, y=225)

    def add(self):
        name = self.var_name.get().strip()
        if not name:
            messagebox.showerror("Error", "Category Name is required.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT cid FROM category WHERE LOWER(name)=LOWER(?)", (name,))
            if cur.fetchone() is not None:
                messagebox.showerror("Error", "Category already exists.", parent=self.root)
                return
            cur.execute("INSERT INTO category(name) VALUES(?)", (name,))
            con.commit()
            messagebox.showinfo("Success", "Category Added Successfully.", parent=self.root)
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
            cur.execute("SELECT cid, name FROM category ORDER BY cid ASC")
            rows = cur.fetchall()
            self.CategoryTable.delete(*self.CategoryTable.get_children())
            for row in rows:
                self.CategoryTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            if con is not None:
                con.close()

    def clear(self):
        self.var_cat_id.set("")
        self.var_name.set("")
        self.show()

    def get_data(self, _ev):
        f = self.CategoryTable.focus()
        if not f:
            return
        row = self.CategoryTable.item(f).get("values")
        if not row or len(row) < 2:
            return
        self.var_cat_id.set(str(row[0]))
        self.var_name.set(str(row[1]))

    def delete(self):
        cid = self.var_cat_id.get().strip()
        if not cid:
            messagebox.showerror("Error", "Please select a category from the table.", parent=self.root)
            return

        con = None
        try:
            con = connect_db()
            cur = con.cursor()
            cur.execute("SELECT name FROM category WHERE cid=?", (cid,))
            row = cur.fetchone()
            if row is None:
                messagebox.showerror("Error", "Invalid Category.", parent=self.root)
                return

            cat_name = row[0]
            linked = cur.execute(
                "SELECT COUNT(*) FROM product WHERE LOWER(Category)=LOWER(?)",
                (cat_name,),
            ).fetchone()[0]
            prompt = (
                f"Do you really want to delete '{cat_name}'?"
                if linked == 0
                else f"'{cat_name}' is used by {linked} product(s).\nDelete anyway?"
            )
            if messagebox.askyesno("Confirm", prompt, parent=self.root):
                cur.execute("DELETE FROM category WHERE cid=?", (cid,))
                con.commit()
                messagebox.showinfo("Delete", "Category Deleted Successfully.", parent=self.root)
                self.clear()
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
        obj = categoryClass(root)
        root.mainloop()
