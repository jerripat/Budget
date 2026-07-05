from tkinter import *
from tkinter import messagebox, Menu
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import sqlite3


# -----------------------------
# DATABASE FUNCTIONS
# -----------------------------

def create_tables():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            deposit REAL DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS charges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            charge REAL NOT NULL,
            description TEXT,
            FOREIGN KEY(customer_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


def insert_user(name, deposit):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        INSERT INTO users (name, deposit)
        VALUES (?, ?)
    """, (name, deposit))

    conn.commit()
    conn.close()


def get_users():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        SELECT id, name, deposit
        FROM users
        ORDER BY id
    """)

    rows = c.fetchall()

    conn.close()
    return rows


def get_customer_name(customer_id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        SELECT name
        FROM users
        WHERE id = ?
    """, (customer_id,))

    result = c.fetchone()

    conn.close()

    if result:
        return result[0]

    return "Unknown Customer"


def insert_charge(customer_id, charge, description):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        INSERT INTO charges (customer_id, charge, description)
        VALUES (?, ?, ?)
    """, (customer_id, charge, description))

    conn.commit()
    conn.close()


def get_charges_by_customer_id(customer_id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        SELECT id, customer_id, charge, description
        FROM charges
        WHERE customer_id = ?
        ORDER BY id
    """, (customer_id,))

    rows = c.fetchall()

    conn.close()
    return rows


# -----------------------------
# MAIN WINDOW
# -----------------------------

create_tables()

root = ttk.Window(themename="superhero")
root.title("Budget App")
root.geometry("650x550")


# -----------------------------
# TITLE
# -----------------------------

lblTitle = ttk.Label(
    root,
    text="Customers",
    font=("Arial", 22),
    bootstyle="info"
)
lblTitle.place(x=25, y=20)


# -----------------------------
# ENTRY FIELDS
# -----------------------------

lblName = ttk.Label(
    root,
    text="Name:",
    bootstyle="info",
    font=("Arial", 16)
)
lblName.place(x=50, y=80)

txtName = ttk.Entry(root, width=25)
txtName.place(x=125, y=80)

lblDeposit = ttk.Label(
    root,
    text="Deposit:",
    bootstyle="info",
    font=("Arial", 16)
)
lblDeposit.place(x=350, y=80)

txtDeposit = ttk.Entry(root, width=10)
txtDeposit.place(x=450, y=80)


# -----------------------------
# CUSTOMER TREEVIEW
# -----------------------------

treeFrame = ttk.Frame(root)
treeFrame.place(x=25, y=200, width=600, height=250)

treeScroll = ttk.Scrollbar(treeFrame)
treeScroll.pack(side=RIGHT, fill=Y)

tree = ttk.Treeview(
    treeFrame,
    columns=("id", "name", "deposit"),
    show="headings",
    yscrollcommand=treeScroll.set,
    bootstyle="info"
)

tree.heading("id", text="ID")
tree.heading("name", text="Name")
tree.heading("deposit", text="Deposit")

tree.column("id", width=75, anchor=CENTER)
tree.column("name", width=250)
tree.column("deposit", width=150, anchor=CENTER)

tree.pack(fill=BOTH, expand=True)

treeScroll.config(command=tree.yview)

tree.tag_configure("oddrow", background="#1b3a57")
tree.tag_configure("evenrow", background="#245f87")


# -----------------------------
# CUSTOMER TREE FUNCTIONS
# -----------------------------

def clear_tree():
    for row in tree.get_children():
        tree.delete(row)


def load_customers():
    clear_tree()

    rows = get_users()

    for index, row in enumerate(rows):
        tag = "evenrow" if index % 2 == 0 else "oddrow"

        customer_id = row[0]
        customer_name = row[1]
        deposit = row[2]

        if deposit is None:
            deposit = 0.0

        tree.insert(
            "",
            END,
            iid=str(customer_id),
            values=(
                customer_id,
                customer_name,
                f"${float(deposit):.2f}"
            ),
            tags=(tag,)
        )


# -----------------------------
# CUSTOMER FUNCTIONS
# -----------------------------

def save_customer():
    name = txtName.get().strip()
    deposit = txtDeposit.get().strip()

    if name == "" or deposit == "":
        messagebox.showwarning(
            "Warning",
            "Please enter a name and deposit."
        )
        return

    try:
        deposit = float(deposit)
    except ValueError:
        messagebox.showerror(
            "Error",
            "Deposit must be a number."
        )
        return

    insert_user(name, deposit)

    txtName.delete(0, END)
    txtDeposit.delete(0, END)

    load_customers()


def get_selected_customer():
    selected = tree.focus()

    if selected == "":
        messagebox.showwarning(
            "Warning",
            "Please select a customer first."
        )
        return None

    values = tree.item(selected, "values")

    customer_id = values[0]
    customer_name = values[1]

    return customer_id, customer_name


# -----------------------------
# CHARGE WINDOW WITH ENTRY FIELDS
# -----------------------------

def open_charge_window(customer_id, customer_name):
    charge_window = ttk.Toplevel(root)
    charge_window.title("Customer Charges")
    charge_window.geometry("600x500")

    lblTitle = ttk.Label(
        charge_window,
        text=f"Charges for {customer_name}",
        font=("Arial", 18),
        bootstyle="info"
    )
    lblTitle.pack(pady=20)

    lblID = ttk.Label(
        charge_window,
        text="Customer ID:"
    )
    lblID.place(x=25, y=80)

    txtCustomerID = ttk.Entry(charge_window, width=10)
    txtCustomerID.place(x=150, y=80)

    txtCustomerID.insert(0, customer_id)
    txtCustomerID.config(state="readonly")

    lblCharge = ttk.Label(
        charge_window,
        text="Charge:"
    )
    lblCharge.place(x=25, y=130)

    txtCharge = ttk.Entry(charge_window, width=25)
    txtCharge.place(x=150, y=130)

    lblDescription = ttk.Label(
        charge_window,
        text="Description:"
    )
    lblDescription.place(x=25, y=180)

    txtDescription = ttk.Entry(charge_window, width=35)
    txtDescription.place(x=150, y=180)

    chargeTreeFrame = ttk.Frame(charge_window)
    chargeTreeFrame.place(x=25, y=280, width=550, height=175)

    chargeScroll = ttk.Scrollbar(chargeTreeFrame)
    chargeScroll.pack(side=RIGHT, fill=Y)

    chargeTree = ttk.Treeview(
        chargeTreeFrame,
        columns=("id", "customer_id", "charge", "description"),
        show="headings",
        yscrollcommand=chargeScroll.set,
        bootstyle="info"
    )

    chargeTree.heading("id", text="ID")
    chargeTree.heading("customer_id", text="Customer ID")
    chargeTree.heading("charge", text="Charge")
    chargeTree.heading("description", text="Description")

    chargeTree.column("id", width=50, anchor=CENTER)
    chargeTree.column("customer_id", width=100, anchor=CENTER)
    chargeTree.column("charge", width=100, anchor=CENTER)
    chargeTree.column("description", width=250)

    chargeTree.pack(fill=BOTH, expand=True)

    chargeScroll.config(command=chargeTree.yview)

    chargeTree.tag_configure("oddrow", background="#1b3a57")
    chargeTree.tag_configure("evenrow", background="#245f87")

    def clear_charge_tree():
        for row in chargeTree.get_children():
            chargeTree.delete(row)

    def load_charges():
        clear_charge_tree()

        rows = get_charges_by_customer_id(customer_id)

        for index, row in enumerate(rows):
            tag = "evenrow" if index % 2 == 0 else "oddrow"

            charge_id = row[0]
            customer_id_value = row[1]
            charge_amount = row[2]
            description = row[3]

            if charge_amount is None:
                charge_amount = 0.0

            chargeTree.insert(
                "",
                END,
                values=(
                    charge_id,
                    customer_id_value,
                    f"${float(charge_amount):.2f}",
                    description
                ),
                tags=(tag,)
            )

    def save_charge():
        charge = txtCharge.get().strip()
        description = txtDescription.get().strip()

        if charge == "":
            messagebox.showwarning(
                "Warning",
                "Please enter a charge."
            )
            return

        try:
            charge = float(charge)
        except ValueError:
            messagebox.showerror(
                "Error",
                "Charge must be a number."
            )
            return

        insert_charge(customer_id, charge, description)

        txtCharge.delete(0, END)
        txtDescription.delete(0, END)

        load_charges()

        messagebox.showinfo(
            "Saved",
            "Charge added successfully."
        )

    btnSaveCharge = ttk.Button(
        charge_window,
        text="Save Charge",
        bootstyle="success",
        command=save_charge
    )
    btnSaveCharge.place(x=150, y=230)

    load_charges()


# -----------------------------
# CHARGE WINDOW BY CUSTOMER ID ONLY
# -----------------------------

def load_customer_charges(customer_id, chargeTree):
    for row in chargeTree.get_children():
        chargeTree.delete(row)

    charges = get_charges_by_customer_id(customer_id)

    for index, charge in enumerate(charges):
        tag = "evenrow" if index % 2 == 0 else "oddrow"

        charge_id = charge[0]
        customer_id_value = charge[1]
        charge_amount = charge[2]
        description = charge[3]

        if charge_amount is None:
            charge_amount = 0.0

        chargeTree.insert(
            "",
            END,
            values=(
                charge_id,
                customer_id_value,
                f"${float(charge_amount):.2f}",
                description
            ),
            tags=(tag,)
        )

    chargeTree.tag_configure("evenrow", background="#245f87")
    chargeTree.tag_configure("oddrow", background="#1b3a57")


def open_charge_window_by_id(customer_id):
    customer_name = get_customer_name(customer_id)

    customer_charges = ttk.Toplevel(root)
    customer_charges.title(f"Customer Charges - ID {customer_id}")
    customer_charges.geometry("600x400")

    lblTitle = ttk.Label(
        customer_charges,
        text=f"Charges for {customer_name}",
        font=("Arial", 18),
        bootstyle="info"
    )
    lblTitle.pack(pady=15)

    chargeTreeFrame = ttk.Frame(customer_charges)
    chargeTreeFrame.pack(
        padx=20,
        pady=10,
        fill=BOTH,
        expand=True
    )

    chargeScroll = ttk.Scrollbar(chargeTreeFrame)
    chargeScroll.pack(side=RIGHT, fill=Y)

    chargeTree = ttk.Treeview(
        chargeTreeFrame,
        columns=("id", "customer_id", "charge", "description"),
        show="headings",
        yscrollcommand=chargeScroll.set,
        height=12,
        bootstyle="info"
    )

    chargeTree.heading("id", text="Charge ID")
    chargeTree.heading("customer_id", text="Customer ID")
    chargeTree.heading("charge", text="Charge")
    chargeTree.heading("description", text="Description")

    chargeTree.column("id", width=80, anchor=CENTER)
    chargeTree.column("customer_id", width=100, anchor=CENTER)
    chargeTree.column("charge", width=100, anchor=CENTER)
    chargeTree.column("description", width=250, anchor=W)

    chargeTree.pack(fill=BOTH, expand=True)

    chargeScroll.config(command=chargeTree.yview)

    load_customer_charges(customer_id, chargeTree)


def open_selected_charge_window():
    selected_customer = get_selected_customer()

    if selected_customer is None:
        return

    customer_id, customer_name = selected_customer

    open_charge_window_by_id(customer_id)


def open_selected_charge_entry_window():
    selected_customer = get_selected_customer()

    if selected_customer is None:
        return

    customer_id, customer_name = selected_customer

    open_charge_window(customer_id, customer_name)


# -----------------------------
# RIGHT-CLICK MENU FOR TREEVIEW
# -----------------------------

right_click_menu = Menu(root, tearoff=0)

right_click_menu.add_command(
    label="Open Charges",
    command=open_selected_charge_window
)

right_click_menu.add_command(
    label="Add Charge",
    command=open_selected_charge_entry_window
)


def show_right_click_menu(event):
    row_id = tree.identify_row(event.y)

    if row_id:
        tree.selection_set(row_id)
        tree.focus(row_id)

        right_click_menu.tk_popup(event.x_root, event.y_root)

    right_click_menu.grab_release()


tree.bind("<Button-3>", show_right_click_menu)


# -----------------------------
# MENU FUNCTIONS
# -----------------------------

def new_customer():
    txtName.delete(0, END)
    txtDeposit.delete(0, END)
    txtName.focus()


def refresh_customers():
    load_customers()
    messagebox.showinfo(
        "Refreshed",
        "Customer list refreshed."
    )


def exit_app():
    root.destroy()


def add_menu(root):
    menu_bar = Menu(root)

    # File menu
    file_menu = Menu(menu_bar, tearoff=0)

    file_menu.add_command(
        label="New Customer",
        command=new_customer
    )

    file_menu.add_command(
        label="Refresh",
        command=refresh_customers
    )

    file_menu.add_separator()

    file_menu.add_command(
        label="Exit",
        command=exit_app
    )

    menu_bar.add_cascade(
        label="File",
        menu=file_menu
    )

    # Customer menu
    customer_menu = Menu(menu_bar, tearoff=0)

    customer_menu.add_command(
        label="Save Customer",
        command=save_customer
    )

    customer_menu.add_command(
        label="Open Charges",
        command=open_selected_charge_window
    )

    customer_menu.add_command(
        label="Add Charge",
        command=open_selected_charge_entry_window
    )

    menu_bar.add_cascade(
        label="Customers",
        menu=customer_menu
    )

    # Help menu
    help_menu = Menu(menu_bar, tearoff=0)

    help_menu.add_command(
        label="About",
        command=lambda: messagebox.showinfo(
            "About",
            "Budget App\nCustomer and charge tracker"
        )
    )

    menu_bar.add_cascade(
        label="Help",
        menu=help_menu
    )

    root.config(menu=menu_bar)


# -----------------------------
# BUTTONS
# -----------------------------

btnSaveCustomer = ttk.Button(
    root,
    text="Save Customer",
    bootstyle="success",
    command=save_customer
)
btnSaveCustomer.place(x=450, y=130)


# -----------------------------
# LOAD DATA, ADD MENU, AND RUN
# -----------------------------

load_customers()
add_menu(root)

root.mainloop()