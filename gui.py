import sqlite3
from tkinter import *
from tkinter import ttk, messagebox

# ---------------- DATABASE ----------------
conn = sqlite3.connect('hospital.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS patients(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    mobile TEXT,
    disease TEXT,
    blood_group TEXT,
    doctor TEXT
)
''')
conn.commit()

# Predefined doctor assignment logic (based on disease)
def assign_doctor(disease):
    disease = disease.lower()
    if "heart" in disease:
        return "Dr. Ravi (Cardiology)"
    elif "skin" in disease:
        return "Dr. Meera (Dermatology)"
    elif "bone" in disease or "fracture" in disease:
        return "Dr. Arjun (Orthopaedics)"
    elif "child" in disease or "fever" in disease:
        return "Dr. Kavya (Pediatrics)"
    else:
        return "Dr. Nisha (General Medicine)"

# ---------------- FUNCTIONS ----------------
def add_patient():
    name = name_var.get()
    age = age_var.get()
    gender = gender_var.get()
    mobile = mobile_var.get()
    disease = disease_var.get()
    bgroup = bgroup_var.get()

    if name == "" or age == "" or mobile == "" or disease == "":
        messagebox.showerror("Error", "Please fill all fields")
        return

    doctor = assign_doctor(disease)
    cursor.execute('INSERT INTO patients (name, age, gender, mobile, disease, blood_group, doctor) VALUES (?, ?, ?, ?, ?, ?, ?)',
                   (name, age, gender, mobile, disease, bgroup, doctor))
    conn.commit()
    messagebox.showinfo("Success", f"Patient added successfully!\nAssigned Doctor: {doctor}")
    clear_fields()
    show_all()

def clear_fields():
    name_var.set("")
    age_var.set("")
    gender_var.set("Select")
    mobile_var.set("")
    disease_var.set("")
    bgroup_var.set("Select")

def show_all():
    tree.delete(*tree.get_children())
    cursor.execute('SELECT * FROM patients')
    for row in cursor.fetchall():
        tree.insert('', END, values=row)

def delete_patient():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Warning", "Please select a record to delete")
        return
    data = tree.item(selected)['values']
    cursor.execute('DELETE FROM patients WHERE id=?', (data[0],))
    conn.commit()
    messagebox.showinfo("Deleted", "Patient record deleted successfully")
    show_all()

def update_patient():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Warning", "Please select a record to update")
        return
    data = tree.item(selected)['values']
    cursor.execute('UPDATE patients SET name=?, age=?, gender=?, mobile=?, disease=?, blood_group=?, doctor=? WHERE id=?',
                   (name_var.get(), age_var.get(), gender_var.get(), mobile_var.get(),
                    disease_var.get(), bgroup_var.get(), assign_doctor(disease_var.get()), data[0]))
    conn.commit()
    messagebox.showinfo("Updated", "Patient record updated successfully")
    show_all()

def search_patient():
    search = search_var.get()
    filter_type = filter_var.get()
    query = f"SELECT * FROM patients WHERE {filter_type} LIKE ?"
    cursor.execute(query, ('%' + search + '%',))
    tree.delete(*tree.get_children())
    for row in cursor.fetchall():
        tree.insert('', END, values=row)

def show_reports():
    cursor.execute('SELECT disease, COUNT(*) FROM patients GROUP BY disease')
    data = cursor.fetchall()
    report_win = Toplevel(root)
    report_win.title("Reports by Disease")
    Label(report_win, text="Disease-wise Patient Count", font=('Arial', 14, 'bold')).pack(pady=5)
    for disease, count in data:
        Label(report_win, text=f"{disease}: {count} patients").pack()

# ---------------- GUI ----------------
root = Tk()
root.title("Hospital Management System")
root.geometry("1100x700")
root.configure(bg="#f2f2f2")

title = Label(root, text="🏥 HOSPITAL MANAGEMENT SYSTEM", font=("Arial", 20, "bold"), bg="#0066cc", fg="white", pady=10)
title.pack(fill=X)

# Variables
name_var = StringVar()
age_var = StringVar()
gender_var = StringVar(value="Select")
mobile_var = StringVar()
disease_var = StringVar()
bgroup_var = StringVar(value="Select")
search_var = StringVar()
filter_var = StringVar(value="name")

# Input Frame
frame = Frame(root, bg="#f2f2f2")
frame.pack(pady=10)

Label(frame, text="Name:", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
Entry(frame, textvariable=name_var, width=25).grid(row=0, column=1)

Label(frame, text="Age:", font=("Arial", 12)).grid(row=0, column=2)
Entry(frame, textvariable=age_var, width=10).grid(row=0, column=3)

Label(frame, text="Gender:", font=("Arial", 12)).grid(row=1, column=0)
OptionMenu(frame, gender_var, "Male", "Female", "Other").grid(row=1, column=1)

Label(frame, text="Mobile:", font=("Arial", 12)).grid(row=1, column=2)
Entry(frame, textvariable=mobile_var, width=15).grid(row=1, column=3)

Label(frame, text="Disease/Problem:", font=("Arial", 12)).grid(row=2, column=0)
Entry(frame, textvariable=disease_var, width=25).grid(row=2, column=1)

Label(frame, text="Blood Group:", font=("Arial", 12)).grid(row=2, column=2)
OptionMenu(frame, bgroup_var, "A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-").grid(row=2, column=3)

# Buttons
btn_frame = Frame(root, bg="#f2f2f2")
btn_frame.pack(pady=5)

Button(btn_frame, text="Add", width=12, bg="#0066cc", fg="white", command=add_patient).grid(row=0, column=0, padx=10)
Button(btn_frame, text="Update", width=12, bg="#009933", fg="white", command=update_patient).grid(row=0, column=1, padx=10)
Button(btn_frame, text="Delete", width=12, bg="#cc0000", fg="white", command=delete_patient).grid(row=0, column=2, padx=10)
Button(btn_frame, text="Clear", width=12, bg="#999999", fg="white", command=clear_fields).grid(row=0, column=3, padx=10)
Button(btn_frame, text="Show Reports", width=15, bg="#ff9900", fg="white", command=show_reports).grid(row=0, column=4, padx=10)

# Search section
search_frame = Frame(root, bg="#f2f2f2")
search_frame.pack(pady=5)
Label(search_frame, text="Search by:", font=("Arial", 12)).grid(row=0, column=0)
OptionMenu(search_frame, filter_var, "name", "disease", "age", "doctor").grid(row=0, column=1)
Entry(search_frame, textvariable=search_var, width=25).grid(row=0, column=2, padx=5)
Button(search_frame, text="Search", command=search_patient, bg="#0066cc", fg="white").grid(row=0, column=3, padx=10)
Button(search_frame, text="Show All", command=show_all, bg="#009933", fg="white").grid(row=0, column=4, padx=10)

# Table
tree_frame = Frame(root)
tree_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)

cols = ("ID", "Name", "Age", "Gender", "Mobile", "Disease", "Blood Group", "Doctor")
tree = ttk.Treeview(tree_frame, columns=cols, show='headings')
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=120)
tree.pack(fill=BOTH, expand=True)

show_all()
root.mainloop()
