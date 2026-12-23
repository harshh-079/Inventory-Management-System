import os
from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk

from auth import (
    BILL_DIR,
    IMAGES_DIR,
    consume_session,
    ensure_db,
    extract_session_arg,
    launch_login,
)


class salesClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+260+180")
        self.root.title("View Customer Bills | Inventory Management System")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        self.bill_list = []
        self.var_invoice = StringVar()

        # --------------- title ---------------------
        Label(
            self.root,
            text="View Customer Bills",
            font=("goudy old style", 30),
            bg="#184a45",
            fg="white",
            bd=3,
            relief=RIDGE,
        ).pack(side=TOP, fill=X, padx=10, pady=20)

        Label(self.root, text="Invoice No.", font=("times new roman", 15), bg="white").place(x=50, y=98)
        Entry(self.root, textvariable=self.var_invoice, font=("times new roman", 15), bg="lightyellow").place(
            x=160, y=98, width=185, height=28
        )

        Button(
            self.root,
            text="Search",
            command=self.search,
            font=("times new roman", 15, "bold"),
            bg="#2196f3",
            fg="white",
            cursor="hand2",
        ).place(x=360, y=97, width=120, height=30)
        Button(
            self.root,
            text="Clear",
            command=self.clear,
            font=("times new roman", 15, "bold"),
            bg="lightgray",
            cursor="hand2",
        ).place(x=490, y=97, width=120, height=30)

        # ----------------- bill list -------------------
        sales_frame = Frame(self.root, bd=3, relief=RIDGE)
        sales_frame.place(x=50, y=140, width=210, height=330)

        scrolly = Scrollbar(sales_frame, orient=VERTICAL)
        self.Sales_List = Listbox(
            sales_frame,
            font=("goudy old style", 13),
            bg="white",
            yscrollcommand=scrolly.set,
        )
        scrolly.pack(side=RIGHT, fill=Y)
        scrolly.config(command=self.Sales_List.yview)
        self.Sales_List.pack(fill=BOTH, expand=1)
        self.Sales_List.bind("<ButtonRelease-1>", self.get_data)

        # --------------- bill area ----------------------
        bill_frame = Frame(self.root, bd=3, relief=RIDGE)
        bill_frame.place(x=275, y=140, width=415, height=330)

        Label(bill_frame, text="Customer Bill Area", font=("goudy old style", 18, "bold"), bg="orange").pack(
            side=TOP, fill=X
        )

        scrolly2 = Scrollbar(bill_frame, orient=VERTICAL)
        self.bill_area = Text(
            bill_frame,
            bg="lightyellow",
            font=("consolas", 9),
            yscrollcommand=scrolly2.set,
        )
        scrolly2.pack(side=RIGHT, fill=Y)
        scrolly2.config(command=self.bill_area.yview)
        self.bill_area.pack(fill=BOTH, expand=1)

        # ------------- image (fits within 1100px window) -----------------
        img_path = os.path.join(IMAGES_DIR, "cat2.jpg")
        if os.path.exists(img_path):
            photo = Image.open(img_path).resize((380, 330))
            self.bill_photo = ImageTk.PhotoImage(photo)
            Label(self.root, image=self.bill_photo, bd=2, relief=RIDGE).place(x=705, y=140)

        self.show()

    def show(self):
        os.makedirs(BILL_DIR, exist_ok=True)
        self.bill_list.clear()
        self.Sales_List.delete(0, END)
        for fname in sorted(os.listdir(BILL_DIR), reverse=True):
            full_path = os.path.join(BILL_DIR, fname)
            if os.path.isfile(full_path) and fname.lower().endswith(".txt"):
                self.Sales_List.insert(END, fname)
                self.bill_list.append(fname[:-4])

    def _display_bill(self, file_name):
        path = os.path.join(BILL_DIR, file_name)
        if not os.path.isfile(path):
            messagebox.showerror("Error", "Bill file not found.", parent=self.root)
            return
        self.bill_area.delete("1.0", END)
        with open(path, "r", encoding="utf-8", errors="replace") as fp:
            self.bill_area.insert(END, fp.read())

    def get_data(self, _ev):
        sel = self.Sales_List.curselection()
        if not sel:
            return
        file_name = self.Sales_List.get(sel[0])
        self._display_bill(file_name)

    def search(self):
        invoice = self.var_invoice.get().strip()
        if invoice.lower().endswith(".txt"):
            invoice = invoice[:-4]
        if not invoice:
            messagebox.showerror("Error", "Invoice No. is required.", parent=self.root)
            return
        if invoice in self.bill_list:
            self._display_bill(f"{invoice}.txt")
        else:
            messagebox.showinfo("Search", "Invalid Invoice No.", parent=self.root)

    def clear(self):
        self.var_invoice.set("")
        self.bill_area.delete("1.0", END)
        self.show()


if __name__ == "__main__":
    ensure_db()
    user = consume_session(extract_session_arg(), required_role="Admin")
    if user is None:
        launch_login(default_role="Admin")
    else:
        root = Tk()
        obj = salesClass(root)
        root.mainloop()
