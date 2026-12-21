import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from datetime import datetime

# ---------------- CONFIGURATION ----------------

BG = "#101827"
SIDEBAR = "#182438"
CARD = "#1B2B43"
BLUE = "#2563EB"
GREEN = "#10B981"
ORANGE = "#F59E0B"
WHITE = "#F8FAFC"
GREY = "#AAB7CA"
RED = "#EF4444"

DB_NAME = "billing_system.db"
INVOICE_DIR = "invoices"

os.makedirs(INVOICE_DIR, exist_ok=True)

# ---------------- DATABASE ----------------

conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    price REAL,
    stock INTEGER
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    mobile TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer TEXT,
    mobile TEXT,
    subtotal REAL,
    discount REAL,
    gst REAL,
    total REAL,
    date TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS invoice_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER,
    product TEXT,
    quantity INTEGER,
    price REAL,
    amount REAL
)
""")

conn.commit()


# ---------------- MAIN APPLICATION ----------------

class BillingApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Pro Billing Management System")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)
        self.root.configure(bg=BG)

        self.cart = []
        self.current_page = None

        self.setup_style()
        self.create_layout()
        self.show_dashboard()

    # ---------------- STYLING ----------------

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=CARD,
            foreground=WHITE,
            fieldbackground=CARD,
            rowheight=30,
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background=SIDEBAR,
            foreground=WHITE,
            font=("Arial", 10, "bold")
        )

        style.map(
            "Treeview",
            background=[("selected", BLUE)]
        )

        style.configure(
            "TCombobox",
            fieldbackground=CARD,
            background=CARD,
            foreground=WHITE
        )

    # ---------------- LAYOUT ----------------

    def create_layout(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo = tk.Label(
            self.sidebar,
            text="⚡ PRO BILLING",
            bg=SIDEBAR,
            fg=WHITE,
            font=("Arial", 18, "bold")
        )
        logo.pack(pady=30)

        self.main_area = tk.Frame(self.root, bg=BG)
        self.main_area.pack(side="right", fill="both", expand=True)

        menu_items = [
            ("Dashboard", self.show_dashboard),
            ("New Billing", self.show_billing),
            ("Products", self.show_products),
            ("Customers", self.show_customers),
            ("Invoices", self.show_invoices),
            ("Reports", self.show_reports),
            ("Settings", self.show_settings),
            ("Exit", self.exit_app)
        ]

        for name, command in menu_items:
            btn = tk.Button(
                self.sidebar,
                text=name,
                command=command,
                bg=SIDEBAR,
                fg=WHITE,
                activebackground=BLUE,
                activeforeground=WHITE,
                font=("Arial", 11),
                relief="flat",
                anchor="w",
                padx=25,
                pady=13,
                cursor="hand2"
            )
            btn.pack(fill="x", padx=8, pady=2)

    def clear_page(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    def page_title(self, title):
        tk.Label(
            self.main_area,
            text=title,
            bg=BG,
            fg=WHITE,
            font=("Arial", 24, "bold")
        ).pack(anchor="w", padx=30, pady=25)

    def create_button(self, parent, text, command, color=BLUE):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=WHITE,
            activebackground=color,
            activeforeground=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2"
        )

    def create_entry(self, parent, width=25):
        return tk.Entry(
            parent,
            width=width,
            bg=CARD,
            fg=WHITE,
            insertbackground=WHITE,
            font=("Arial", 11),
            relief="flat"
        )

    def create_table(self, parent, columns, headings):
        table = ttk.Treeview(
            parent,
            columns=columns,
            show="headings"
        )

        for col, heading in zip(columns, headings):
            table.heading(col, text=heading)
            table.column(col, width=130, anchor="center")

        return table

    # ---------------- DASHBOARD ----------------

    def show_dashboard(self):
        self.clear_page()
        self.page_title("Dashboard Overview")

        cur.execute("SELECT COUNT(*) FROM products")
        products = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM customers")
        customers = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM invoices")
        bills = cur.fetchone()[0]

        cur.execute("SELECT COALESCE(SUM(total), 0) FROM invoices")
        sales = cur.fetchone()[0]

        stats = [
            ("TOTAL SALES", f"₹{sales:.2f}", BLUE),
            ("TOTAL BILLS", bills, GREEN),
            ("PRODUCTS", products, ORANGE),
            ("CUSTOMERS", customers, RED)
        ]

        cards = tk.Frame(self.main_area, bg=BG)
        cards.pack(fill="x", padx=25)

        for title, value, color in stats:
            card = tk.Frame(cards, bg=CARD, padx=20, pady=20)
            card.pack(side="left", fill="both", expand=True, padx=7)

            tk.Label(
                card,
                text=title,
                bg=CARD,
                fg=GREY,
                font=("Arial", 10, "bold")
            ).pack(anchor="w")

            tk.Label(
                card,
                text=value,
                bg=CARD,
                fg=color,
                font=("Arial", 22, "bold")
            ).pack(anchor="w", pady=10)

        tk.Label(
            self.main_area,
            text="Recent Invoices",
            bg=BG,
            fg=WHITE,
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=30, pady=25)

        table = self.create_table(
            self.main_area,
            ("id", "customer", "total", "date"),
            ("Invoice ID", "Customer", "Amount", "Date")
        )
        table.pack(fill="both", expand=True, padx=30, pady=5)

        cur.execute("""
            SELECT id, customer, total, date
            FROM invoices ORDER BY id DESC LIMIT 10
        """)

        for row in cur.fetchall():
            table.insert("", "end", values=row)

    # ---------------- PRODUCTS ----------------

    def show_products(self):
        self.clear_page()
        self.page_title("Product Management")

        form = tk.Frame(self.main_area, bg=CARD, padx=20, pady=20)
        form.pack(fill="x", padx=30)

        tk.Label(form, text="Product Name", bg=CARD, fg=WHITE).grid(row=0, column=0, padx=8)
        name = self.create_entry(form)
        name.grid(row=1, column=0, padx=8, pady=8)

        tk.Label(form, text="Price", bg=CARD, fg=WHITE).grid(row=0, column=1, padx=8)
        price = self.create_entry(form)
        price.grid(row=1, column=1, padx=8, pady=8)

        tk.Label(form, text="Stock", bg=CARD, fg=WHITE).grid(row=0, column=2, padx=8)
        stock = self.create_entry(form)
        stock.grid(row=1, column=2, padx=8, pady=8)

        table = self.create_table(
            self.main_area,
            ("id", "name", "price", "stock"),
            ("ID", "Product", "Price", "Stock")
        )
        table.pack(fill="both", expand=True, padx=30, pady=20)

        def refresh():
            table.delete(*table.get_children())
            cur.execute("SELECT * FROM products")
            for row in cur.fetchall():
                table.insert("", "end", values=row)

        def add_product():
            try:
                product_name = name.get().strip()
                product_price = float(price.get())
                product_stock = int(stock.get())

                if not product_name or product_price < 0 or product_stock < 0:
                    raise ValueError

                cur.execute(
                    "INSERT INTO products(name, price, stock) VALUES (?, ?, ?)",
                    (product_name, product_price, product_stock)
                )
                conn.commit()
                refresh()
                name.delete(0, "end")
                price.delete(0, "end")
                stock.delete(0, "end")
                messagebox.showinfo("Success", "Product added successfully!")

            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Product already exists.")

            except ValueError:
                messagebox.showerror("Error", "Enter valid product details.")

        def delete_product():
            selected = table.selection()

            if not selected:
                messagebox.showwarning("Select", "Select a product first.")
                return

            product_id = table.item(selected[0])["values"][0]

            if messagebox.askyesno("Confirm", "Delete selected product?"):
                cur.execute("DELETE FROM products WHERE id=?", (product_id,))
                conn.commit()
                refresh()

        self.create_button(form, "Add Product", add_product, GREEN).grid(row=1, column=3, padx=10)
        self.create_button(form, "Delete Selected", delete_product, RED).grid(row=1, column=4, padx=10)

        refresh()

    # ---------------- CUSTOMERS ----------------

    def show_customers(self):
        self.clear_page()
        self.page_title("Customer Management")

        form = tk.Frame(self.main_area, bg=CARD, padx=20, pady=20)
        form.pack(fill="x", padx=30)

        tk.Label(form, text="Customer Name", bg=CARD, fg=WHITE).grid(row=0, column=0)
        name = self.create_entry(form)
        name.grid(row=1, column=0, padx=10)

        tk.Label(form, text="Mobile Number", bg=CARD, fg=WHITE).grid(row=0, column=1)
        mobile = self.create_entry(form)
        mobile.grid(row=1, column=1, padx=10)

        table = self.create_table(
            self.main_area,
            ("id", "name", "mobile"),
            ("ID", "Customer Name", "Mobile")
        )
        table.pack(fill="both", expand=True, padx=30, pady=20)

        def refresh():
            table.delete(*table.get_children())
            cur.execute("SELECT * FROM customers ORDER BY id DESC")
            for row in cur.fetchall():
                table.insert("", "end", values=row)

        def add_customer():
            customer_name = name.get().strip()
            customer_mobile = mobile.get().strip()

            if not customer_name or not customer_mobile:
                messagebox.showerror("Error", "Enter customer name and mobile.")
                return

            cur.execute(
                "INSERT INTO customers(name, mobile) VALUES (?, ?)",
                (customer_name, customer_mobile)
            )
            conn.commit()
            name.delete(0, "end")
            mobile.delete(0, "end")
            refresh()
            messagebox.showinfo("Success", "Customer added!")

        def delete_customer():
            selected = table.selection()
            if not selected:
                messagebox.showwarning("Select", "Select a customer first.")
                return

            customer_id = table.item(selected[0])["values"][0]

            if messagebox.askyesno("Confirm", "Delete this customer?"):
                cur.execute("DELETE FROM customers WHERE id=?", (customer_id,))
                conn.commit()
                refresh()

        self.create_button(form, "Add Customer", add_customer, GREEN).grid(row=1, column=2, padx=10)
        self.create_button(form, "Delete Selected", delete_customer, RED).grid(row=1, column=3, padx=10)

        refresh()

    # ---------------- NEW BILLING ----------------

    def show_billing(self):
        self.clear_page()
        self.page_title("Create New Bill")

        self.cart = []

        customer_frame = tk.Frame(self.main_area, bg=CARD, padx=15, pady=15)
        customer_frame.pack(fill="x", padx=25)

        tk.Label(customer_frame, text="Customer Name", bg=CARD, fg=WHITE).grid(row=0, column=0)
        customer_name = self.create_entry(customer_frame)
        customer_name.grid(row=1, column=0, padx=10)

        tk.Label(customer_frame, text="Mobile Number", bg=CARD, fg=WHITE).grid(row=0, column=1)
        customer_mobile = self.create_entry(customer_frame)
        customer_mobile.grid(row=1, column=1, padx=10)

        product_frame = tk.Frame(self.main_area, bg=BG)
        product_frame.pack(fill="x", padx=25, pady=15)

        tk.Label(product_frame, text="Product", bg=BG, fg=WHITE).pack(side="left")

        cur.execute("SELECT name FROM products WHERE stock > 0")
        product_names = [row[0] for row in cur.fetchall()]

        product_box = ttk.Combobox(
            product_frame,
            values=product_names,
            width=25,
            state="readonly"
        )
        product_box.pack(side="left", padx=10)

        tk.Label(product_frame, text="Quantity", bg=BG, fg=WHITE).pack(side="left")
        quantity = self.create_entry(product_frame, 8)
        quantity.pack(side="left", padx=10)

        table = self.create_table(
            self.main_area,
            ("product", "quantity", "price", "amount"),
            ("Product", "Quantity", "Price", "Amount")
        )
        table.pack(fill="both", expand=True, padx=25, pady=10)

        totals = tk.Frame(self.main_area, bg=CARD, padx=15, pady=15)
        totals.pack(fill="x", padx=25, pady=10)

        subtotal_label = tk.Label(totals, text="Subtotal: ₹0.00", bg=CARD, fg=WHITE, font=("Arial", 11))
        subtotal_label.pack(anchor="e")

        tk.Label(totals, text="Discount (%)", bg=CARD, fg=WHITE).pack(anchor="e")
        discount_entry = self.create_entry(totals, 10)
        discount_entry.insert(0, "0")
        discount_entry.pack(anchor="e")

        tk.Label(totals, text="GST (%)", bg=CARD, fg=WHITE).pack(anchor="e")
        gst_entry = self.create_entry(totals, 10)
        gst_entry.insert(0, "18")
        gst_entry.pack(anchor="e")

        total_label = tk.Label(
            totals,
            text="Grand Total: ₹0.00",
            bg=CARD,
            fg=GREEN,
            font=("Arial", 18, "bold")
        )
        total_label.pack(anchor="e", pady=5)

        def calculate():
            subtotal = sum(item["amount"] for item in self.cart)

            try:
                discount_percent = float(discount_entry.get())
                gst_percent = float(gst_entry.get())

                if not 0 <= discount_percent <= 100 or not 0 <= gst_percent <= 100:
                    raise ValueError

                discount_amount = subtotal * discount_percent / 100
                taxable_amount = subtotal - discount_amount
                gst_amount = taxable_amount * gst_percent / 100
                total = taxable_amount + gst_amount

                subtotal_label.config(text=f"Subtotal: ₹{subtotal:.2f}")
                total_label.config(text=f"Grand Total: ₹{total:.2f}")

                return subtotal, discount_amount, gst_amount, total

            except ValueError:
                messagebox.showerror("Error", "Enter valid discount and GST percentages.")
                return None

        def add_to_cart():
            product = product_box.get()

            if not product:
                messagebox.showwarning("Select", "Select a product.")
                return

            try:
                qty = int(quantity.get())
                if qty <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Enter a valid quantity.")
                return

            cur.execute("SELECT price, stock FROM products WHERE name=?", (product,))
            result = cur.fetchone()

            if not result:
                return

            price_value, stock_value = result
            already_added = sum(item["quantity"] for item in self.cart if item["product"] == product)

            if qty + already_added > stock_value:
                messagebox.showerror("Stock", f"Only {stock_value - already_added} units available.")
                return

            existing = next((item for item in self.cart if item["product"] == product), None)

            if existing:
                existing["quantity"] += qty
                existing["amount"] = existing["quantity"] * existing["price"]
            else:
                self.cart.append({
                    "product": product,
                    "quantity": qty,
                    "price": price_value,
                    "amount": qty * price_value
                })

            refresh_cart()
            quantity.delete(0, "end")

        def refresh_cart():
            table.delete(*table.get_children())

            for item in self.cart:
                table.insert(
                    "",
                    "end",
                    values=(
                        item["product"],
                        item["quantity"],
                        f"₹{item['price']:.2f}",
                        f"₹{item['amount']:.2f}"
                    )
                )

            calculate()

        def remove_item():
            selected = table.selection()

            if not selected:
                messagebox.showwarning("Select", "Select an item to remove.")
                return

            index = table.index(selected[0])
            self.cart.pop(index)
            refresh_cart()

        def save_invoice():
            customer = customer_name.get().strip()
            mobile = customer_mobile.get().strip()

            if not customer or not mobile:
                messagebox.showerror("Error", "Enter customer name and mobile.")
                return

            if not self.cart:
                messagebox.showwarning("Empty", "Add products to the bill first.")
                return

            amounts = calculate()
            if amounts is None:
                return

            subtotal, discount, gst, total = amounts
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            try:
                cur.execute("""
                    INSERT INTO invoices
                    (customer, mobile, subtotal, discount, gst, total, date)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (customer, mobile, subtotal, discount, gst, total, date))

                invoice_id = cur.lastrowid

                for item in self.cart:
                    cur.execute(
                        "SELECT stock FROM products WHERE name=?",
                        (item["product"],)
                    )
                    current_stock = cur.fetchone()

                    if not current_stock or current_stock[0] < item["quantity"]:
                        raise ValueError(f"Insufficient stock for {item['product']}.")

                    cur.execute("""
                        INSERT INTO invoice_items
                        (invoice_id, product, quantity, price, amount)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        invoice_id,
                        item["product"],
                        item["quantity"],
                        item["price"],
                        item["amount"]
                    ))

                    cur.execute(
                        "UPDATE products SET stock = stock - ? WHERE name=?",
                        (item["quantity"], item["product"])
                    )

                conn.commit()

                invoice_text = f"""
              PRO BILLING MANAGEMENT SYSTEM
              --------------------------------
              Invoice Number: {invoice_id}
              Date: {date}

              Customer: {customer}
              Mobile: {mobile}

              --------------------------------
              PRODUCT       QTY       PRICE       AMOUNT
              --------------------------------
"""

                for item in self.cart:
                    invoice_text += (
                        f"{item['product']}    "
                        f"{item['quantity']}    "
                        f"{item['price']:.2f}    "
                        f"{item['amount']:.2f}\n"
                    )

                invoice_text += f"""
              --------------------------------
              Subtotal: ₹{subtotal:.2f}
              Discount: ₹{discount:.2f}
              GST: ₹{gst:.2f}
              GRAND TOTAL: ₹{total:.2f}

              Thank you for your business!
"""

                file_path = os.path.join(INVOICE_DIR, f"invoice_{invoice_id}.txt")

                with open(file_path, "w", encoding="utf-8") as file:
                    file.write(invoice_text)

                messagebox.showinfo(
                    "Success",
                    f"Invoice #{invoice_id} saved successfully!"
                )

                self.show_billing()

            except (sqlite3.Error, ValueError) as error:
                conn.rollback()
                messagebox.showerror("Invoice Error", str(error))

        self.create_button(product_frame, "Add to Cart", add_to_cart, GREEN).pack(side="left", padx=10)

        buttons = tk.Frame(self.main_area, bg=BG)
        buttons.pack(fill="x", padx=25, pady=5)

        self.create_button(buttons, "Remove Item", remove_item, RED).pack(side="left", padx=5)
        self.create_button(buttons, "Generate Invoice", save_invoice, GREEN).pack(side="right", padx=5)

    # ---------------- INVOICES ----------------

    def show_invoices(self):
        self.clear_page()
        self.page_title("Invoice History")

        table = self.create_table(
            self.main_area,
            ("id", "customer", "mobile", "total", "date"),
            ("Invoice ID", "Customer", "Mobile", "Total", "Date")
        )
        table.pack(fill="both", expand=True, padx=30, pady=10)

        cur.execute("""
            SELECT id, customer, mobile, total, date
            FROM invoices ORDER BY id DESC
        """)

        for row in cur.fetchall():
            table.insert("", "end", values=row)

        def open_invoice():
            selected = table.selection()

            if not selected:
                messagebox.showwarning("Select", "Select an invoice first.")
                return

            invoice_id = table.item(selected[0])["values"][0]
            path = os.path.abspath(
                os.path.join(INVOICE_DIR, f"invoice_{invoice_id}.txt")
            )

            if os.path.exists(path):
                try:
                    os.startfile(path)
                except Exception as error:
                    messagebox.showerror("Error", str(error))
            else:
                messagebox.showerror("Not Found", "Invoice file not found.")

        self.create_button(
            self.main_area,
            "Open Selected Invoice",
            open_invoice,
            BLUE
        ).pack(anchor="e", padx=30, pady=10)

    # ---------------- REPORTS ----------------

    def show_reports(self):
        self.clear_page()
        self.page_title("Sales Reports")

        cur.execute("SELECT COUNT(*), COALESCE(SUM(total), 0) FROM invoices")
        bill_count, total_sales = cur.fetchone()

        cur.execute("SELECT COUNT(*) FROM products")
        product_count = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM customers")
        customer_count = cur.fetchone()[0]

        report_data = [
            ("Total Revenue", f"₹{total_sales:.2f}"),
            ("Total Invoices", bill_count),
            ("Total Products", product_count),
            ("Total Customers", customer_count)
        ]

        for title, value in report_data:
            card = tk.Frame(self.main_area, bg=CARD, padx=25, pady=18)
            card.pack(fill="x", padx=30, pady=8)

            tk.Label(
                card,
                text=title,
                bg=CARD,
                fg=GREY,
                font=("Arial", 12)
            ).pack(side="left")

            tk.Label(
                card,
                text=value,
                bg=CARD,
                fg=GREEN,
                font=("Arial", 16, "bold")
            ).pack(side="right")

    # ---------------- SETTINGS ----------------

    def show_settings(self):
        self.clear_page()
        self.page_title("Settings")

        card = tk.Frame(self.main_area, bg=CARD, padx=25, pady=25)
        card.pack(fill="x", padx=30, pady=10)

        tk.Label(
            card,
            text="Pro Billing Management System",
            bg=CARD,
            fg=WHITE,
            font=("Arial", 18, "bold")
        ).pack(anchor="w")

        tk.Label(
            card,
            text="Version 1.0",
            bg=CARD,
            fg=GREY
        ).pack(anchor="w", pady=8)

        tk.Label(
            card,
            text=f"Database: {os.path.abspath(DB_NAME)}",
            bg=CARD,
            fg=GREY
        ).pack(anchor="w", pady=5)

        tk.Label(
            card,
            text=f"Invoice Folder: {os.path.abspath(INVOICE_DIR)}",
            bg=CARD,
            fg=GREY
        ).pack(anchor="w", pady=5)

        tk.Label(
            card,
            text="Your billing data is stored locally on this computer.",
            bg=CARD,
            fg=GREEN
        ).pack(anchor="w", pady=15)

    # ---------------- EXIT ----------------

    def exit_app(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            conn.close()
            self.root.destroy()


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = BillingApp(root)
    root.mainloop()