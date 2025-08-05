import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json
import os
import csv

DATA_FILE = "volunteers.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def export_csv():
    data = load_data()
    if not data:
        messagebox.showinfo("Export", "No data to export.")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        with open(file_path, mode='w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=["name", "email", "phone", "reason"])
            writer.writeheader()
            for row in data:
                writer.writerow(row)
        messagebox.showinfo("Export", "Data exported successfully!")

class VolunteerHubApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Volunteer Hub Dashboard")
        self.root.geometry("500x400")

        tk.Label(root, text="Volunteer Hub", font=("Helvetica", 20, "bold")).pack(pady=20)

        tk.Button(root, text="Volunteer Register", width=25, command=self.register_window).pack(pady=10)
        tk.Button(root, text="Admin Login", width=25, command=self.check_login).pack(pady=10)

    def register_window(self):
        reg_win = tk.Toplevel(self.root)
        reg_win.title("Register as Volunteer")
        reg_win.geometry("400x400")

        tk.Label(reg_win, text="Full Name").pack()
        name_entry = tk.Entry(reg_win)
        name_entry.pack()

        tk.Label(reg_win, text="Email").pack()
        email_entry = tk.Entry(reg_win)
        email_entry.pack()

        tk.Label(reg_win, text="Phone Number").pack()
        phone_entry = tk.Entry(reg_win)
        phone_entry.pack()

        tk.Label(reg_win, text="Why do you want to volunteer?").pack()
        reason_entry = tk.Text(reg_win, height=4, width=30)
        reason_entry.pack()

        def submit():
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip()
            reason = reason_entry.get("1.0", "end").strip()

            if not all([name, email, phone, reason]):
                messagebox.showerror("Error", "Please fill in all fields.")
                return

            data = load_data()
            data.append({"name": name, "email": email, "phone": phone, "reason": reason})
            save_data(data)

            messagebox.showinfo("Success", "Registered successfully!")
            reg_win.destroy()

        tk.Button(reg_win, text="Submit", command=submit).pack(pady=10)

    def check_login(self):
        pwd = simpledialog.askstring("Admin Login", "Enter admin password:", show="*")
        if pwd == "admin123":
            self.view_volunteers()
        else:
            messagebox.showerror("Access Denied", "Incorrect password")

    def view_volunteers(self):
        view_window = tk.Toplevel(self.root)
        view_window.title("Registered Volunteers")
        view_window.geometry("850x450")

        search_var = tk.StringVar()
        tk.Entry(view_window, textvariable=search_var, width=40).pack(pady=5)

        cols = ("Name", "Email", "Phone", "Reason")
        frame = tk.Frame(view_window)
        frame.pack(fill="both", expand=True)

        scroll_y = tk.Scrollbar(frame)
        scroll_y.pack(side="right", fill="y")

        tree = ttk.Treeview(frame, columns=cols, show="headings", yscrollcommand=scroll_y.set)
        scroll_y.config(command=tree.yview)

        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=180, anchor="center")
        tree.pack(fill="both", expand=True)

        def load_data_to_table():
            tree.delete(*tree.get_children())
            data = load_data()
            query = search_var.get().lower()
            for v in data:
                name = v.get("name", "")
                email = v.get("email", "")
                phone = v.get("phone", "")
                reason = v.get("reason", "")
                if query in name.lower() or query in email.lower():
                    tree.insert("", "end", values=(name, email, phone, reason))

        def delete_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Delete", "No item selected")
                return
            data = load_data()
            for sel in selected:
                values = tree.item(sel)['values']
                data = [v for v in data if v.get("name") != values[0] or v.get("email") != values[1]]
            save_data(data)
            load_data_to_table()
            messagebox.showinfo("Deleted", "Selected records deleted.")

        def edit_selected():
            selected = tree.selection()
            if len(selected) != 1:
                messagebox.showwarning("Edit", "Please select one item to edit.")
                return
            item = tree.item(selected[0])['values']
            edit_win = tk.Toplevel(view_window)
            edit_win.title("Edit Volunteer")

            tk.Label(edit_win, text="Name").pack()
            name_e = tk.Entry(edit_win)
            name_e.insert(0, item[0])
            name_e.pack()

            tk.Label(edit_win, text="Email").pack()
            email_e = tk.Entry(edit_win)
            email_e.insert(0, item[1])
            email_e.pack()

            tk.Label(edit_win, text="Phone").pack()
            phone_e = tk.Entry(edit_win)
            phone_e.insert(0, item[2])
            phone_e.pack()

            tk.Label(edit_win, text="Reason").pack()
            reason_e = tk.Text(edit_win, height=4)
            reason_e.insert("1.0", item[3])
            reason_e.pack()

            def save_changes():
                new_data = load_data()
                for v in new_data:
                    if v.get("name") == item[0] and v.get("email") == item[1]:
                        v["name"] = name_e.get()
                        v["email"] = email_e.get()
                        v["phone"] = phone_e.get()
                        v["reason"] = reason_e.get("1.0", "end").strip()
                        break
                save_data(new_data)
                edit_win.destroy()
                load_data_to_table()
                messagebox.showinfo("Updated", "Data updated successfully.")

            tk.Button(edit_win, text="Save Changes", command=save_changes).pack(pady=10)

        search_var.trace_add("write", lambda *args: load_data_to_table())

        tk.Button(view_window, text="🔄 Refresh", command=load_data_to_table).pack(side="left", padx=5)
        tk.Button(view_window, text="🗑 Delete Selected", command=delete_selected).pack(side="left", padx=5)
        tk.Button(view_window, text="✏️ Edit Selected", command=edit_selected).pack(side="left", padx=5)
        tk.Button(view_window, text="📁 Export CSV", command=export_csv).pack(side="left", padx=5)

        load_data_to_table()

if __name__ == "__main__":
    root = tk.Tk()
    app = VolunteerHubApp(root)
    root.mainloop()
