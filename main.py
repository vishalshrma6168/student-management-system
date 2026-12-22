import tkinter as tk
from tkinter import ttk, messagebox
import backend

root = tk.Tk()
root.title("Student Management System")
root.geometry("950x700")
root.configure(bg="#F4F6FC")
root.resizable(False, False)
selected_id = None
# Dashboard
def update_total():
    total_label.config(text=str(len(backend.get_students())))

# Load Records
def load_data(data=None):
    for item in table.get_children():
        table.delete(item)

    if data is None:
        data = backend.get_students()

    for row in data:
        table.insert("", "end", iid=str(row[0]), values=row[1:])

    update_total()

# Add Student
def add_student():
    name = name_entry.get().strip()
    course = course_box.get()
    phone = phone_entry.get().strip()
    email = email_entry.get().strip()

    if not name or course == "Select Course" or not phone or not email:
        messagebox.showwarning("Warning", "Fill all fields!")
        return

    if not phone.isdigit() or len(phone) != 10:
        messagebox.showerror("Error", "Enter valid 10-digit phone!")
        return

    if "@" not in email or "." not in email:
        messagebox.showerror("Error", "Enter valid email!")
        return

    backend.add_student(name, course, phone, email)
    clear_fields()
    load_data()
    messagebox.showinfo("Success", "Student Added Successfully!")

# Select Student
def select_student(event):
    global selected_id

    selected = table.selection()
    if not selected:
        return

    selected_id = int(selected[0])
    values = table.item(selected[0], "values")

    clear_fields()

    name_entry.insert(0, values[0])
    course_box.set(values[1])
    phone_entry.insert(0, values[2])
    email_entry.insert(0, values[3])

    selected_id = int(selected[0])

# Update Student
def update_student():
    if selected_id is None:
        messagebox.showwarning("Warning", "Select a student first!")
        return

    name = name_entry.get().strip()
    course = course_box.get()
    phone = phone_entry.get().strip()
    email = email_entry.get().strip()

    if not name or course == "Select Course" or not phone or not email:
        messagebox.showwarning("Warning", "Fill all fields!")
        return

    if not phone.isdigit() or len(phone) != 10:
        messagebox.showerror("Error", "Enter valid phone!")
        return

    if "@" not in email or "." not in email:
        messagebox.showerror("Error", "Enter valid email!")
        return

    backend.update_student(selected_id, name, course, phone, email)

    clear_fields()
    load_data()
    messagebox.showinfo("Success", "Student Updated!")

# Delete Student
def delete_student():
    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a student!")
        return

    if messagebox.askyesno("Confirm", "Delete this student?"):
        backend.delete_student(int(selected[0]))
        clear_fields()
        load_data()
        messagebox.showinfo("Success", "Student Deleted!")

# Search
def search_student():
    keyword = search_entry.get().strip()
    load_data(backend.search_student(keyword))

# Clear
def clear_fields():
    global selected_id
    selected_id = None

    name_entry.delete(0, tk.END)
    course_box.set("Select Course")
    phone_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)

# Header
header = tk.Frame(root, bg="#263A73", height=100)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="🎓 STUDENT MANAGEMENT SYSTEM",
    font=("Arial", 23, "bold"),
    bg="#263A73",
    fg="white"
).pack(pady=15)

tk.Label(
    header,
    text="Manage Your Student Records",
    font=("Arial", 11),
    bg="#263A73",
    fg="#DDE5FF"
).pack()

# Dashboard Card
card = tk.Frame(
    root, bg="white",
    highlightbackground="#DCE3F5",
    highlightthickness=1,
    width=270, height=100
)
card.pack(pady=20)
card.pack_propagate(False)

tk.Label(
    card,
    text="TOTAL STUDENTS",
    font=("Arial", 12, "bold"),
    bg="white",
    fg="#64748B"
).pack(pady=8)

total_label = tk.Label(
    card,
    text="0",
    font=("Arial", 25, "bold"),
    bg="white",
    fg="#4568DC"
)
total_label.pack()

# Form
form = tk.LabelFrame(
    root,
    text="  STUDENT DETAILS  ",
    font=("Arial", 12, "bold"),
    bg="white",
    fg="#263A73",
    padx=15,
    pady=15
)
form.pack(fill="x", padx=30, pady=10)

tk.Label(form, text="Student Name", bg="white",
         fg="#334155").grid(row=0, column=0)

name_entry = tk.Entry(form, width=20, font=("Arial", 11),
                      bg="#F4F6FC", relief="flat")
name_entry.grid(row=1, column=0, padx=10, pady=10, ipady=6)

tk.Label(form, text="Course", bg="white",
         fg="#334155").grid(row=0, column=1)

course_box = ttk.Combobox(
    form, values=["BCA", "MCA", "BBA", "MBA", "B.Com", "M.Com"],
    width=17, state="readonly"
)
course_box.set("Select Course")
course_box.grid(row=1, column=1, padx=10)

tk.Label(form, text="Phone", bg="white",
         fg="#334155").grid(row=0, column=2)

phone_entry = tk.Entry(form, width=18, font=("Arial", 11),
                       bg="#F4F6FC", relief="flat")
phone_entry.grid(row=1, column=2, padx=10, ipady=6)

tk.Label(form, text="Email", bg="white",
         fg="#334155").grid(row=0, column=3)

email_entry = tk.Entry(form, width=22, font=("Arial", 11),
                       bg="#F4F6FC", relief="flat")
email_entry.grid(row=1, column=3, padx=10, ipady=6)

# Buttons
buttons = tk.Frame(form, bg="white")
buttons.grid(row=2, column=0, columnspan=4, pady=15)

def make_button(parent, text, command, color):
    return tk.Button(
        parent, text=text, command=command,
        bg=color, fg="white",
        activebackground=color,
        activeforeground="white",
        font=("Arial", 10, "bold"),
        width=15, relief="flat",
        cursor="hand2"
    )

make_button(buttons, "ADD STUDENT", add_student, "#16A085").grid(row=0, column=0, padx=5)
make_button(buttons, "UPDATE", update_student, "#4568DC").grid(row=0, column=1, padx=5)
make_button(buttons, "DELETE", delete_student, "#E85D75").grid(row=0, column=2, padx=5)
make_button(buttons, "CLEAR", clear_fields, "#64748B").grid(row=0, column=3, padx=5)

# Search
search_frame = tk.Frame(root, bg="#F4F6FC")
search_frame.pack(pady=15)

search_entry = tk.Entry(
    search_frame, width=35,
    font=("Arial", 11), bg="white",
    relief="flat"
)
search_entry.grid(row=0, column=0, padx=10, ipady=7)

make_button(search_frame, "SEARCH", search_student, "#4568DC").grid(row=0, column=1, padx=5)
make_button(search_frame, "SHOW ALL", load_data, "#16A085").grid(row=0, column=2, padx=5)

# Table
tk.Label(
    root,
    text="📋 STUDENT RECORDS",
    font=("Arial", 16, "bold"),
    bg="#F4F6FC",
    fg="#263A73"
).pack(pady=10)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="#334155",
    fieldbackground="white",
    rowheight=32,
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background="#4568DC",
    foreground="white",
    font=("Arial", 10, "bold"),
    padding=8
)

style.map(
    "Treeview",
    background=[("selected", "#DCE5FF")],
    foreground=[("selected", "#263A73")]
)

table = ttk.Treeview(
    root,
    columns=("Name", "Course", "Phone", "Email"),
    show="headings",
    height=7
)
for col in ("Name", "Course", "Phone", "Email"):
    table.heading(col, text=col)
    table.column(col, width=210, anchor="center")

table.pack(padx=30, fill="x")
table.bind("<<TreeviewSelect>>", select_student)

# Footer
tk.Label(
    root,
    text="Student Management System | Python + SQLite",
    bg="#F4F6FC",
    fg="#64748B",
    font=("Arial", 10)
).pack(side="bottom", pady=12)
load_data()
root.mainloop()
