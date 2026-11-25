"""
Student Portal / Kiosk Mode
Allows students to view attendance logs and perform live facial recognition attendance.
"""

from tkinter import *
from PIL import Image, ImageTk
import subprocess
import sys
import os
from time import strftime

class StudentPortal:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Attendance Portal")
        
        # Responsive geometry
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1100, int(screen_w * 0.85))
        win_h = min(680, int(screen_h * 0.80))
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.configure(bg="#0f172a")

        self.python_bin = sys.executable

        # Header Frame
        header = Frame(self.root, bg="#1e3a8a", height=75)
        header.pack(fill=X, side=TOP)
        header.pack_propagate(False)

        Label(
            header,
            text="STUDENT ATTENDANCE KIOSK",
            font=("times new roman", 20, "bold"),
            bg="#1e3a8a",
            fg="white"
        ).pack(side=LEFT, padx=25, pady=12)

        self.lbl_clock = Label(header, font=("times new roman", 12, "bold"), bg="#1e3a8a", fg="#38bdf8")
        self.lbl_clock.pack(side=RIGHT, padx=25)
        self._update_clock()

        # Center Container
        center = Frame(self.root, bg="#0f172a")
        center.place(relx=0.5, rely=0.55, anchor="center")

        # Card 1: Face Detection Attendance
        c1 = Frame(center, bg="#1e293b", bd=2, relief="solid", highlightbackground="#059669", highlightthickness=2, width=320, height=360)
        c1.pack(side=LEFT, padx=20)
        c1.pack_propagate(False)

        Frame(c1, bg="#059669", height=6).pack(fill=X)
        Label(c1, text="📷", font=("Helvetica", 40), bg="#1e293b", fg="white").pack(pady=(25, 10))
        Label(c1, text="Mark Attendance", font=("times new roman", 17, "bold"), bg="#1e293b", fg="#f8fafc").pack()
        Label(c1, text="Scan face using webcam to log your attendance.", font=("times new roman", 11), bg="#1e293b", fg="#94a3b8", wraplength=260, justify="center").pack(pady=10)

        Button(
            c1,
            text="Start Face Scan →",
            command=self.face_recog,
            font=("times new roman", 12, "bold"),
            bg="#059669",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).pack(side=BOTTOM, fill=X, padx=20, pady=25, ipady=6)

        # Card 2: Attendance Records
        c2 = Frame(center, bg="#1e293b", bd=2, relief="solid", highlightbackground="#0284c7", highlightthickness=2, width=320, height=360)
        c2.pack(side=LEFT, padx=20)
        c2.pack_propagate(False)

        Frame(c2, bg="#0284c7", height=6).pack(fill=X)
        Label(c2, text="📊", font=("Helvetica", 40), bg="#1e293b", fg="white").pack(pady=(25, 10))
        Label(c2, text="Attendance Logs", font=("times new roman", 17, "bold"), bg="#1e293b", fg="#f8fafc").pack()
        Label(c2, text="View daily logs and past attendance history.", font=("times new roman", 11), bg="#1e293b", fg="#94a3b8", wraplength=260, justify="center").pack(pady=10)

        Button(
            c2,
            text="View Records →",
            command=self.attend,
            font=("times new roman", 12, "bold"),
            bg="#0284c7",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).pack(side=BOTTOM, fill=X, padx=20, pady=25, ipady=6)

        # Bottom Bar
        bottom = Frame(self.root, bg="#1e293b", height=45)
        bottom.pack(fill=X, side=BOTTOM)
        bottom.pack_propagate(False)

        Label(bottom, text="Student Kiosk Mode", font=("times new roman", 10), bg="#1e293b", fg="#94a3b8").pack(side=LEFT, padx=20)
        Button(bottom, text="Exit", command=self.root.quit, font=("times new roman", 10), bg="#dc2626", fg="white", relief="flat", padx=12, pady=2, cursor="hand2").pack(side=RIGHT, padx=15)

    def _update_clock(self):
        time_str = strftime('%I:%M:%S %p')
        self.lbl_clock.config(text=time_str)
        self.root.after(1000, self._update_clock)

    def attend(self):
        subprocess.Popen([self.python_bin, "Attendence.py"])

    def face_recog(self):
        subprocess.Popen([self.python_bin, "face_recogniton.py"])


if __name__ == "__main__":
    root = Tk()
    StudentPortal(root)
    root.mainloop()