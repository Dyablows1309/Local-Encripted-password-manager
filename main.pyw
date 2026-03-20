import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import shutil
import datetime
from cryptography.fernet import Fernet

# ---- LOCAL FOLDERS / FILES ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_FOLDER, exist_ok=True)

JSON_FILE = os.path.join(DATA_FOLDER, "parole.json")
KEY_FILE_DB = os.path.join(DATA_FOLDER, "key.key")

# ---- LOCAL ADMIN PASSWORD ----
# Change this before using the app in a real environment.
MASTER_PASSWORD = "admin123"

# ---- LOCAL ENCRYPTION KEY ----
# Create the local encryption key on first run.
if not os.path.exists(KEY_FILE_DB):
    key_db = Fernet.generate_key()
    with open(KEY_FILE_DB, "wb") as f:
        f.write(key_db)
else:
    with open(KEY_FILE_DB, "rb") as f:
        key_db = f.read()

fernet_db = Fernet(key_db)

# ---- ENCRYPTION / JSON HELPERS ----
def encrypt_password(password):
    return fernet_db.encrypt(password.encode()).decode()

def decrypt_password(token):
    try:
        return fernet_db.decrypt(token.encode()).decode()
    except Exception:
        return "******"

def load_data():
    # Create an empty local database file on first run.
    if not os.path.exists(JSON_FILE):
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=4, ensure_ascii=False)

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    backup_json()

def backup_json():
    # Create a timestamped backup every time the database is saved.
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak_file = os.path.join(DATA_FOLDER, f"backup_{timestamp}.json")
    shutil.copy(JSON_FILE, bak_file)

# ---- UI HOVER EFFECT ----
def add_hover_effect(btn, bg_color, hover_color):
    btn.bind("<Enter>", lambda e: btn.config(bg=hover_color))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))

# ---- MAIN GUI CLASS ----
class PasswordManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Manager Local")
        self.root.geometry("1000x700")
        self.admin_mode = False
        self.data = load_data()
        self.search_var = tk.StringVar()
        self.last_deleted = None
        self.sort_state = {"Mail": False, "User": False, "Parola": False}

        self.setup_tree()
        self.setup_buttons()
        self.setup_add_frame()
        self.populate_table()
        self.setup_autocomplete()

    # ---- TABLE / SEARCH AREA ----
    def setup_tree(self):
        frame_top = tk.Frame(self.root)
        frame_top.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(frame_top, text="Search:", font=("Arial", 11)).pack(side=tk.LEFT)

        self.search_var.trace_add("write", self.search_table)
        self.search_entry = tk.Entry(frame_top, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)

        clear_btn = tk.Button(
            frame_top,
            text="✖",
            font=("Arial", 10, "bold"),
            bg="#E57373",
            fg="white",
            bd=0,
            relief="flat",
            command=self.clear_search,
            width=3,
            height=1
        )
        clear_btn.pack(side=tk.LEFT, padx=5)
        add_hover_effect(clear_btn, "#E57373", "#d32f2f")

        self.tree = ttk.Treeview(
            self.root,
            columns=("Mail", "User", "Parola"),
            show="headings",
            height=20
        )

        for col in ("Mail", "User", "Parola"):
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_column(c))

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", self.copy_on_click)

    # ---- COLUMN SORTING ----
    def sort_column(self, col):
        reverse = self.sort_state[col]
        data_list = [(self.tree.set(k, col), k) for k in self.tree.get_children()]
        data_list.sort(reverse=reverse)

        for index, (_, k) in enumerate(data_list):
            self.tree.move(k, "", index)

        self.sort_state[col] = not reverse

    # ---- CLEAR SEARCH ----
    def clear_search(self):
        self.search_var.set("")
        self.populate_table()

    # ---- AUTOCOMPLETE ----
    def setup_autocomplete(self):
        self.search_entry.bind("<KeyRelease>", self.autocomplete_suggestions)
        self.suggestion_listbox = None

    def autocomplete_suggestions(self, event):
        query = self.search_var.get().lower()

        if self.suggestion_listbox:
            self.suggestion_listbox.destroy()
            self.suggestion_listbox = None

        if not query:
            return

        suggestions = [user for user in self.data if query in user.lower()]

        if suggestions:
            self.suggestion_listbox = tk.Listbox(self.root, height=min(5, len(suggestions)))
            self.suggestion_listbox.place(
                x=self.search_entry.winfo_rootx() - self.root.winfo_rootx(),
                y=self.search_entry.winfo_rooty() - self.root.winfo_rooty() + 25
            )

            for s in suggestions:
                self.suggestion_listbox.insert(tk.END, s)

            self.suggestion_listbox.bind("<<ListboxSelect>>", self.fill_autocomplete)

    def fill_autocomplete(self, event):
        if not self.suggestion_listbox:
            return

        selection = self.suggestion_listbox.get(tk.ACTIVE)
        self.search_var.set(selection)
        self.suggestion_listbox.destroy()
        self.suggestion_listbox = None
        self.search_table()

    # ---- TOP ACTION BUTTONS ----
    def setup_buttons(self):
        frame = tk.Frame(self.root)
        frame.pack(pady=10, padx=10)

        self.login_button = tk.Button(
            frame,
            text="Admin Login",
            width=20,
            bg="#2196F3",
            fg="white",
            command=self.login
        )
        self.login_button.grid(row=0, column=0, padx=5, pady=5)
        add_hover_effect(self.login_button, "#2196F3", "#1976D2")

        self.delete_button = tk.Button(
            frame,
            text="Delete User",
            width=20,
            bg="#f44336",
            fg="white",
            command=self.delete_user,
            state=tk.DISABLED
        )
        self.delete_button.grid(row=0, column=1, padx=5, pady=5)
        add_hover_effect(self.delete_button, "#f44336", "#d32f2f")

        self.edit_button = tk.Button(
            frame,
            text="Edit User",
            width=20,
            bg="#FFC107",
            fg="black",
            command=self.edit_user,
            state=tk.DISABLED
        )
        self.edit_button.grid(row=0, column=2, padx=5, pady=5)
        add_hover_effect(self.edit_button, "#FFC107", "#FFA000")

        self.undo_button = tk.Button(
            frame,
            text="Undo Delete",
            width=20,
            bg="#9C27B0",
            fg="white",
            command=self.undo_delete,
            state=tk.DISABLED
        )
        self.undo_button.grid(row=0, column=3, padx=5, pady=5)
        add_hover_effect(self.undo_button, "#9C27B0", "#7B1FA2")

    # ---- ADD USER PANEL ----
    def setup_add_frame(self):
        self.add_frame = tk.LabelFrame(
            self.root,
            text="Add User",
            font=("Arial", 12, "bold"),
            padx=10,
            pady=10
        )

        tk.Label(self.add_frame, text="Mail").grid(row=0, column=0)
        tk.Label(self.add_frame, text="User").grid(row=0, column=1)
        tk.Label(self.add_frame, text="Password").grid(row=0, column=2)

        self.mail_entry = tk.Entry(self.add_frame)
        self.mail_entry.grid(row=1, column=0, padx=5, pady=5)

        self.user_entry = tk.Entry(self.add_frame)
        self.user_entry.grid(row=1, column=1, padx=5, pady=5)

        self.password_entry = tk.Entry(self.add_frame, show="*")
        self.password_entry.grid(row=1, column=2, padx=5, pady=5)

        add_btn = tk.Button(
            self.add_frame,
            text="Add",
            command=self.add_user,
            bg="#4CAF50",
            fg="white"
        )
        add_btn.grid(row=1, column=3, padx=5, pady=5)
        add_hover_effect(add_btn, "#4CAF50", "#388E3C")

        self.add_frame.pack_forget()

    # ---- TABLE POPULATION ----
    def populate_table(self):
        self.data = load_data()

        for row in self.tree.get_children():
            self.tree.delete(row)

        for user, info in self.data.items():
            pw_display = decrypt_password(info["parola"]) if self.admin_mode else "******"
            self.tree.insert("", "end", values=(info["mail"], user, pw_display))

    def search_table(self, *args):
        query = self.search_var.get().lower()

        for row in self.tree.get_children():
            self.tree.delete(row)

        for user, info in self.data.items():
            if query in user.lower() or query in info["mail"].lower():
                pw_display = decrypt_password(info["parola"]) if self.admin_mode else "******"
                self.tree.insert("", "end", values=(info["mail"], user, pw_display))

    # ---- ADMIN LOGIN ----
    def login(self):
        def check(event=None):
            if entry.get() == MASTER_PASSWORD:
                self.admin_mode = True
                self.add_frame.pack(pady=10)
                self.delete_button.config(state=tk.NORMAL)
                self.edit_button.config(state=tk.NORMAL)
                login_win.destroy()
                self.root.after(100, self.populate_table)
                messagebox.showinfo("Success", "You are now logged in as Admin.")
            else:
                messagebox.showerror("Error", "Wrong master password.")

        login_win = tk.Toplevel(self.root)
        login_win.title("Admin Login")
        login_win.geometry("300x120")

        tk.Label(login_win, text="Master password:").pack(pady=5)
        entry = tk.Entry(login_win, show="*")
        entry.pack(pady=5)
        entry.focus_set()
        entry.bind("<Return>", check)

        tk.Button(login_win, text="Login", command=check, bg="#2196F3", fg="white").pack(pady=5)

    # ---- CRUD OPERATIONS ----
    def add_user(self):
        if not self.admin_mode:
            messagebox.showwarning("Access denied", "You must be an Admin.")
            return

        mail = self.mail_entry.get().strip()
        user = self.user_entry.get().strip()
        pw = self.password_entry.get().strip()

        if not mail or not user or not pw:
            messagebox.showerror("Error", "Please fill in all fields.")
            return

        self.data[user] = {
            "mail": mail,
            "parola": encrypt_password(pw)
        }

        save_data(self.data)
        self.populate_table()

        self.mail_entry.delete(0, tk.END)
        self.user_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)

    def delete_user(self):
        if not self.admin_mode:
            messagebox.showwarning("Access denied", "You must be an Admin.")
            return

        sel = self.tree.selection()
        if not sel:
            return

        user = self.tree.item(sel[0], "values")[1]

        if messagebox.askyesno("Confirmation", f"Delete user {user}?"):
            self.last_deleted = (user, self.data[user])
            self.undo_button.config(state=tk.NORMAL)
            self.data.pop(user, None)
            save_data(self.data)
            self.populate_table()

    def undo_delete(self):
        if self.last_deleted:
            user, info = self.last_deleted
            self.data[user] = info
            save_data(self.data)
            self.populate_table()
            self.last_deleted = None
            self.undo_button.config(state=tk.DISABLED)
            messagebox.showinfo("Restored", f"User {user} was restored.")

    def edit_user(self):
        if not self.admin_mode:
            messagebox.showwarning("Access denied", "You must be an Admin to edit passwords.")
            return

        sel = self.tree.selection()
        if not sel:
            return

        user = self.tree.item(sel[0], "values")[1]
        info = self.data[user]

        edit_win = tk.Toplevel(self.root)
        edit_win.title(f"Edit {user}")

        tk.Label(edit_win, text="Mail").grid(row=0, column=0)
        tk.Label(edit_win, text="Password").grid(row=1, column=0)

        mail_entry = tk.Entry(edit_win)
        mail_entry.insert(0, info["mail"])
        mail_entry.grid(row=0, column=1, padx=5, pady=5)

        password_entry = tk.Entry(edit_win)
        password_entry.insert(0, decrypt_password(info["parola"]))
        password_entry.grid(row=1, column=1, padx=5, pady=5)

        def save_edit():
            new_mail = mail_entry.get().strip()
            new_pw = password_entry.get().strip()

            if not new_mail or not new_pw:
                messagebox.showerror("Error", "Please fill in all fields.")
                return

            self.data[user] = {
                "mail": new_mail,
                "parola": encrypt_password(new_pw)
            }

            save_data(self.data)
            self.populate_table()
            edit_win.destroy()

        save_btn = tk.Button(edit_win, text="Save", command=save_edit, bg="#4CAF50", fg="white")
        save_btn.grid(row=2, column=0, columnspan=2, pady=5)
        add_hover_effect(save_btn, "#4CAF50", "#388E3C")

    def copy_on_click(self, event):
        if not self.admin_mode:
            messagebox.showwarning("Access denied", "You must be an Admin.")
            return

        sel = self.tree.selection()
        if not sel:
            return

        pw = self.tree.item(sel[0], "values")[2]
        self.root.clipboard_clear()
        self.root.clipboard_append(pw)
        messagebox.showinfo("Copied", "Password copied to clipboard.")

# ---- APP ENTRY POINT ----
if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordManager(root)
    root.mainloop()
