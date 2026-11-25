"""
Secure Login & Authentication Portal
"""

from tkinter import *
from tkinter import messagebox
import json
import os
import sys
import subprocess

USERS_FILE = "users.json"

# Initialize users store if missing
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump({"admin": "admin123"}, f)

class LoginSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("System Login Portal")
        
        # Centered responsive window
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w, win_h = 520, 620
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.configure(bg="#0f172a")
        self.root.resizable(False, False)

        # Header Title
        title_box = Frame(self.root, bg="#1e3a8a", height=70)
        title_box.pack(fill=X, side=TOP)
        title_box.pack_propagate(False)

        Label(
            title_box,
            text="AI RECOGNITION SYSTEM",
            font=("times new roman", 18, "bold"),
            bg="#1e3a8a",
            fg="white"
        ).pack(pady=8)

        Label(
            title_box,
            text="User Authentication & Security Portal",
            font=("times new roman", 10),
            bg="#1e3a8a",
            fg="#93c5fd"
        ).pack()

        # Login Card
        card = Frame(self.root, bg="#1e293b", bd=2, relief="groove")
        card.pack(fill=BOTH, expand=True, padx=30, pady=25)

        Label(
            card,
            text="Sign In",
            font=("times new roman", 20, "bold"),
            bg="#1e293b",
            fg="#38bdf8"
        ).pack(pady=(20, 15))

        # Username Input
        Label(card, text="Username", font=("times new roman", 12, "bold"), bg="#1e293b", fg="#cbd5e1").pack(anchor=W, padx=35, pady=(5, 2))
        self.txt_user = Entry(card, font=("times new roman", 12), bg="#0f172a", fg="white", insertbackground="white", relief="solid", bd=1)
        self.txt_user.pack(fill=X, padx=35, ipady=6, pady=(0, 12))
        self.txt_user.insert(0, "admin")

        # Password Input
        Label(card, text="Password", font=("times new roman", 12, "bold"), bg="#1e293b", fg="#cbd5e1").pack(anchor=W, padx=35, pady=(5, 2))
        self.txt_pass = Entry(card, font=("times new roman", 12), show="*", bg="#0f172a", fg="white", insertbackground="white", relief="solid", bd=1)
        self.txt_pass.pack(fill=X, padx=35, ipady=6, pady=(0, 8))
        self.txt_pass.insert(0, "admin123")

        self.show_pass = IntVar(value=0)
        Checkbutton(
            card,
            text="Show Password",
            variable=self.show_pass,
            command=self.toggle_password,
            font=("times new roman", 10),
            bg="#1e293b",
            fg="#94a3b8",
            selectcolor="#0f172a",
            activebackground="#1e293b",
            activeforeground="#38bdf8"
        ).pack(anchor=W, padx=35, pady=(0, 15))

        # Main Action Button: Login
        btn_login = Button(
            card,
            text="LOGIN TO DASHBOARD",
            font=("times new roman", 13, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.login
        )
        btn_login.pack(fill=X, padx=35, ipady=8, pady=(5, 12))

        # Secondary Buttons
        btn_grid = Frame(card, bg="#1e293b")
        btn_grid.pack(fill=X, padx=35, pady=5)

        Button(
            btn_grid,
            text="Add User",
            font=("times new roman", 10, "bold"),
            bg="#059669",
            fg="white",
            relief="flat",
            cursor="hand2",
            width=11,
            pady=4,
            command=self.new_user_window
        ).pack(side=LEFT, padx=(0, 5))

        Button(
            btn_grid,
            text="Change Pass",
            font=("times new roman", 10, "bold"),
            bg="#d97706",
            fg="white",
            relief="flat",
            cursor="hand2",
            width=11,
            pady=4,
            command=self.change_password_window
        ).pack(side=LEFT, padx=5)

        Button(
            btn_grid,
            text="Delete User",
            font=("times new roman", 10, "bold"),
            bg="#dc2626",
            fg="white",
            relief="flat",
            cursor="hand2",
            width=11,
            pady=4,
            command=self.delete_user_window
        ).pack(side=RIGHT, padx=(5, 0))

        Button(
            card,
            text="Exit",
            font=("times new roman", 10),
            bg="#475569",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.root.quit
        ).pack(pady=(15, 0), ipadx=20)

    def toggle_password(self):
        self.txt_pass.config(show="" if self.show_pass.get() == 1 else "*")

    def login(self):
        username = self.txt_user.get().strip()
        password = self.txt_pass.get().strip()

        with open(USERS_FILE, "r") as f:
            users = json.load(f)

        if username in users and users[username] == password:
            self.root.destroy()
            subprocess.Popen([sys.executable, "main.py"])
        else:
            messagebox.showerror("Authentication Failed", "Invalid username or password!", parent=self.root)

    def new_user_window(self):
        win = Toplevel(self.root)
        win.title("Register New User")
        win.geometry("380x280")
        win.configure(bg="#0f172a")
        win.resizable(False, False)

        Label(win, text="Create New User", font=("times new roman", 15, "bold"), bg="#0f172a", fg="#38bdf8").pack(pady=15)

        Label(win, text="Username", font=("times new roman", 11), bg="#0f172a", fg="#cbd5e1").pack(anchor=W, padx=30)
        u_entry = Entry(win, font=("times new roman", 11))
        u_entry.pack(fill=X, padx=30, ipady=4, pady=(2, 10))

        Label(win, text="Password", font=("times new roman", 11), bg="#0f172a", fg="#cbd5e1").pack(anchor=W, padx=30)
        p_entry = Entry(win, font=("times new roman", 11), show="*")
        p_entry.pack(fill=X, padx=30, ipady=4, pady=(2, 15))

        def add_user():
            u = u_entry.get().strip()
            p = p_entry.get().strip()
            if not u or not p:
                messagebox.showerror("Error", "All fields are required!", parent=win)
                return
            with open(USERS_FILE, "r") as f:
                users = json.load(f)
            if u in users:
                messagebox.showerror("Error", "User already exists!", parent=win)
                return
            users[u] = p
            with open(USERS_FILE, "w") as f:
                json.dump(users, f)
            messagebox.showinfo("Success", f"User '{u}' created successfully!", parent=win)
            win.destroy()

        Button(win, text="Register User", font=("times new roman", 11, "bold"), bg="#059669", fg="white", relief="flat", cursor="hand2", command=add_user).pack(pady=10)

    def change_password_window(self):
        win = Toplevel(self.root)
        win.title("Change User Password")
        win.geometry("380x320")
        win.configure(bg="#0f172a")
        win.resizable(False, False)

        Label(win, text="Change Password", font=("times new roman", 15, "bold"), bg="#0f172a", fg="#38bdf8").pack(pady=12)

        Label(win, text="Username", font=("times new roman", 10), bg="#0f172a", fg="#cbd5e1").pack(anchor=W, padx=30)
        u_entry = Entry(win, font=("times new roman", 11))
        u_entry.pack(fill=X, padx=30, ipady=4, pady=(2, 8))

        Label(win, text="Old Password", font=("times new roman", 10), bg="#0f172a", fg="#cbd5e1").pack(anchor=W, padx=30)
        old_entry = Entry(win, font=("times new roman", 11), show="*")
        old_entry.pack(fill=X, padx=30, ipady=4, pady=(2, 8))

        Label(win, text="New Password", font=("times new roman", 10), bg="#0f172a", fg="#cbd5e1").pack(anchor=W, padx=30)
        new_entry = Entry(win, font=("times new roman", 11), show="*")
        new_entry.pack(fill=X, padx=30, ipady=4, pady=(2, 12))

        def change():
            u = u_entry.get().strip()
            o = old_entry.get().strip()
            n = new_entry.get().strip()
            if not u or not o or not n:
                messagebox.showerror("Error", "All fields are required!", parent=win)
                return
            with open(USERS_FILE, "r") as f:
                users = json.load(f)
            if u not in users or users[u] != o:
                messagebox.showerror("Error", "Incorrect username or old password!", parent=win)
                return
            users[u] = n
            with open(USERS_FILE, "w") as f:
                json.dump(users, f)
            messagebox.showinfo("Success", "Password changed successfully!", parent=win)
            win.destroy()

        Button(win, text="Save New Password", font=("times new roman", 11, "bold"), bg="#d97706", fg="white", relief="flat", cursor="hand2", command=change).pack(pady=8)

    def delete_user_window(self):
        win = Toplevel(self.root)
        win.title("Delete User")
        win.geometry("360x220")
        win.configure(bg="#0f172a")
        win.resizable(False, False)

        Label(win, text="Delete User Account", font=("times new roman", 15, "bold"), bg="#0f172a", fg="#f87171").pack(pady=15)

        Label(win, text="Username to Delete", font=("times new roman", 10), bg="#0f172a", fg="#cbd5e1").pack(anchor=W, padx=30)
        u_entry = Entry(win, font=("times new roman", 11))
        u_entry.pack(fill=X, padx=30, ipady=4, pady=(2, 15))

        def delete():
            u = u_entry.get().strip()
            if not u:
                messagebox.showerror("Error", "Username is required!", parent=win)
                return
            with open(USERS_FILE, "r") as f:
                users = json.load(f)
            if u not in users:
                messagebox.showerror("Error", "User not found!", parent=win)
                return
            del users[u]
            with open(USERS_FILE, "w") as f:
                json.dump(users, f)
            messagebox.showinfo("Success", f"User '{u}' deleted successfully!", parent=win)
            win.destroy()

        Button(win, text="Confirm Delete", font=("times new roman", 11, "bold"), bg="#dc2626", fg="white", relief="flat", cursor="hand2", command=delete).pack(pady=6)


if __name__ == "__main__":
    root = Tk()
    LoginSystem(root)
    root.mainloop()
