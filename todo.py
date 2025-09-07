import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import datetime

FILE_NAME = "tasks.json"

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Task Manager")
        self.root.geometry("700x500")
        self.root.configure(bg="#F5F6FA")

        # ====== Sidebar (Categories) ======
        sidebar = tk.Frame(root, bg="#2F3640", width=180)
        sidebar.pack(side="left", fill="y")

        tk.Label(
            sidebar, text="Categories", bg="#2F3640",
            fg="white", font=("Segoe UI", 12, "bold")
        ).pack(pady=10)

        self.categories = ["All", "Work", "Personal", "Urgent"]
        self.category_var = tk.StringVar(value="All")

        for cat in self.categories:
            btn = tk.Radiobutton(
                sidebar, text=cat, variable=self.category_var,
                value=cat, indicatoron=0, width=18,
                font=("Segoe UI", 11),
                bg="#353B48", fg="white",
                selectcolor="#44BD32", activebackground="#718093",
                command=self.refresh_tasks
            )
            btn.pack(pady=5)

        # ====== Main Frame ======
        main_frame = tk.Frame(root, bg="#F5F6FA")
        main_frame.pack(side="right", expand=True, fill="both")

        # Header
        today = datetime.date.today().strftime("%A, %B %d, %Y")
        header = tk.Frame(main_frame, bg="#273C75", height=50)
        header.pack(fill="x")

        tk.Label(
            header, text="My Tasks",
            font=("Segoe UI", 16, "bold"),
            bg="#273C75", fg="white"
        ).pack(side="left", padx=10)

        tk.Label(
            header, text=today,
            font=("Segoe UI", 11),
            bg="#273C75", fg="white"
        ).pack(side="right", padx=10)

        # Task Treeview
        self.tree = ttk.Treeview(
            main_frame, columns=("Category", "Due", "Status"),
            show="headings", selectmode="browse"
        )
        self.tree.heading("Category", text="Category")
        self.tree.heading("Due", text="Due Date")
        self.tree.heading("Status", text="Status")

        self.tree.column("Category", width=120, anchor="center")
        self.tree.column("Due", width=120, anchor="center")
        self.tree.column("Status", width=100, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=15, pady=10)

        # Buttons
        btn_frame = tk.Frame(main_frame, bg="#F5F6FA")
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="➕ Add Task", command=self.add_task).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="✅ Mark Done", command=self.mark_done).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="🗑 Delete", command=self.delete_task).grid(row=0, column=2, padx=5)

        # Load tasks
        self.tasks = []
        self.load_tasks()
        self.refresh_tasks()

    def add_task(self):
        # Popup input dialog
        win = tk.Toplevel(self.root)
        win.title("Add Task")
        win.geometry("300x250")
        win.configure(bg="#F5F6FA")

        tk.Label(win, text="Task:", font=("Segoe UI", 11), bg="#F5F6FA").pack(pady=5)
        task_entry = tk.Entry(win, font=("Segoe UI", 11))
        task_entry.pack(pady=5)

        tk.Label(win, text="Category:", font=("Segoe UI", 11), bg="#F5F6FA").pack(pady=5)
        category_box = ttk.Combobox(win, values=self.categories[1:], state="readonly")
        category_box.set("Work")
        category_box.pack(pady=5)

        tk.Label(win, text="Due Date (YYYY-MM-DD):", font=("Segoe UI", 11), bg="#F5F6FA").pack(pady=5)
        due_entry = tk.Entry(win, font=("Segoe UI", 11))
        due_entry.pack(pady=5)

        def save_task():
            task_name = task_entry.get().strip()
            category = category_box.get()
            due_date = due_entry.get().strip()

            if not task_name:
                messagebox.showwarning("Warning", "Task cannot be empty!")
                return

            self.tasks.append({
                "task": task_name,
                "category": category,
                "due": due_date if due_date else "-",
                "done": False
            })
            self.save_tasks()
            self.refresh_tasks()
            win.destroy()

        ttk.Button(win, text="Save", command=save_task).pack(pady=10)

    def delete_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task to delete!")
            return
        item = self.tree.item(selected)
        task_name = item["values"][0]
        self.tasks = [t for t in self.tasks if not (t["task"] == task_name and t["category"] == item["values"][0])]
        self.save_tasks()
        self.refresh_tasks()

    def mark_done(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a task to mark done!")
            return
        item = self.tree.item(selected)
        task_name = item["values"][0]

        for t in self.tasks:
            if t["task"] == task_name:
                t["done"] = True
        self.save_tasks()
        self.refresh_tasks()

    def refresh_tasks(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        selected_category = self.category_var.get()
        for task in self.tasks:
            if selected_category == "All" or task["category"] == selected_category:
                status = "✔ Done" if task["done"] else "Pending"
                self.tree.insert("", "end", values=(task["category"], task["due"], status))

    def save_tasks(self):
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, indent=4)

    def load_tasks(self):
        if os.path.exists(FILE_NAME):
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
