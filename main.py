"""
Central Command Dashboard
AI Object Recognition, Scene Understanding, Voice Narration & Facial Attendance Suite
"""

from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sys
import subprocess
import os
from time import strftime

from db_manager import get_db
from utils import open_path

class MainDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Object & Face Recognition Intelligence Suite")
        
        # Responsive geometry
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1380, int(screen_w * 0.95))
        win_h = min(840, int(screen_h * 0.92))
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.configure(bg="#0b132b")

        self.db = get_db()
        self.python_bin = sys.executable

        # Header Frame
        header = Frame(self.root, bg="#1c2541", height=78)
        header.pack(fill=X, side=TOP)
        header.pack_propagate(False)

        # Title
        title_box = Frame(header, bg="#1c2541")
        title_box.pack(side=LEFT, padx=20, pady=10)

        Label(
            title_box,
            text="AI VISION INTELLIGENCE & RECOGNITION SUITE",
            font=("times new roman", 21, "bold"),
            bg="#1c2541",
            fg="#6fffe9"
        ).pack(anchor=W)

        Label(
            title_box,
            text="Object Detection • Place Understanding & Voice Narration • Moving Video • Biometric Attendance",
            font=("times new roman", 11),
            bg="#1c2541",
            fg="#cbd5e1"
        ).pack(anchor=W)

        # Live Clock & System Status
        status_box = Frame(header, bg="#1c2541")
        status_box.pack(side=RIGHT, padx=25, pady=10)

        self.lbl_clock = Label(status_box, font=("times new roman", 13, "bold"), bg="#1c2541", fg="#38bdf8")
        self.lbl_clock.pack(anchor=E)
        self._update_clock()

        total_students = len(self.db.get_all_students())
        Label(
            status_box,
            text=f"YOLOv8: Ready  |  Voice: Active  |  DB: SQLite ({total_students} profiles)",
            font=("times new roman", 10),
            bg="#1c2541",
            fg="#4ade80"
        ).pack(anchor=E)

        # Main Workspace Container
        main_frame = Frame(self.root, bg="#0b132b")
        main_frame.pack(fill=BOTH, expand=True, padx=20, pady=15)

        # Grid of Cards (3 cols x 2 rows)
        
        # 1. Object Recognition & Scene Voice Narrator (Core Requested Feature!)
        self._create_card(
            main_frame,
            row=0, col=0,
            title="Object & Scene Recognizer",
            subtitle="Identifies objects in pictures & moving video, detects the place/location, and speaks it aloud with voice narration.",
            icon_text="🎯",
            bg_color="#06d6a0",
            hover_color="#05b386",
            command=self.open_object_recognition,
            highlight=True,
            badge_text="★ NEW: VOICE & MOVING VIDEO"
        )

        # 2. Face & Person Image Inspection Studio
        self._create_card(
            main_frame,
            row=0, col=1,
            title="Image Recognition Studio",
            subtitle="Upload person photo to detect faces, extract metadata & view complete student registration profile.",
            icon_text="🔍",
            bg_color="#3a86ff",
            hover_color="#2667d4",
            command=self.open_image_recognition,
            highlight=False
        )

        # 3. Live Webcam Face Attendance
        self._create_card(
            main_frame,
            row=0, col=2,
            title="Live Camera Attendance",
            subtitle="Real-time biometric facial recognition attendance through connected webcam.",
            icon_text="📷",
            bg_color="#059669",
            hover_color="#047857",
            command=self.open_face_recog
        )

        # 4. Student Management & Enrollment
        self._create_card(
            main_frame,
            row=1, col=0,
            title="Student Management",
            subtitle="Register new students, update profiles, search records & capture photo datasets.",
            icon_text="👥",
            bg_color="#4f46e5",
            hover_color="#4338ca",
            command=self.open_student
        )

        # 5. Train AI Classifier
        self._create_card(
            main_frame,
            row=1, col=1,
            title="Train AI Classifier",
            subtitle="Retrain the LBPH face recognizer with newly captured face samples.",
            icon_text="🧠",
            bg_color="#8338ec",
            hover_color="#6d28d9",
            command=self.open_train
        )

        # 6. Attendance Records & Logs
        self._create_card(
            main_frame,
            row=1, col=2,
            title="Attendance Logs & Reports",
            subtitle="Browse historical biometric attendance records, filter, and export to CSV.",
            icon_text="📊",
            bg_color="#ffb703",
            hover_color="#d49700",
            command=self.open_attend
        )

        # Uniform Grid Sizing
        for c in range(3):
            main_frame.grid_columnconfigure(c, weight=1, uniform="group1")
        for r in range(2):
            main_frame.grid_rowconfigure(r, weight=1, uniform="group2")

        # Bottom Bar
        bottom_bar = Frame(self.root, bg="#1c2541", height=48)
        bottom_bar.pack(fill=X, side=BOTTOM)
        bottom_bar.pack_propagate(False)

        Label(
            bottom_bar,
            text="Engines: YOLOv8 ONNX (80 Classes) • LBPH Face Recognizer • TTS Voice Synthesizer • SQLite3",
            font=("times new roman", 11),
            bg="#1c2541",
            fg="#94a3b8"
        ).pack(side=LEFT, padx=20)

        Button(
            bottom_bar,
            text="🚪 Exit System",
            command=self.root.quit,
            font=("times new roman", 11, "bold"),
            bg="#dc2626",
            fg="white",
            relief="flat",
            padx=14,
            pady=3,
            cursor="hand2"
        ).pack(side=RIGHT, padx=15)

        Button(
            bottom_bar,
            text="📁 Dataset Folder",
            command=self.open_dataset_folder,
            font=("times new roman", 11),
            bg="#334155",
            fg="white",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        ).pack(side=RIGHT, padx=5)

        Button(
            bottom_bar,
            text="❓ Help",
            command=self.open_help,
            font=("times new roman", 11),
            bg="#334155",
            fg="white",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        ).pack(side=RIGHT, padx=5)

        Button(
            bottom_bar,
            text="👨‍💻 Developer",
            command=self.open_developer,
            font=("times new roman", 11),
            bg="#334155",
            fg="white",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        ).pack(side=RIGHT, padx=5)

    def _create_card(self, parent, row, col, title, subtitle, icon_text, bg_color, hover_color, command, highlight=False, badge_text=""):
        border_col = "#6fffe9" if highlight else "#334155"
        card = Frame(parent, bg="#1c2541", bd=2, relief="solid", highlightbackground=border_col, highlightthickness=2 if highlight else 1)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        top_accent = Frame(card, bg=bg_color, height=6)
        top_accent.pack(fill=X, side=TOP)

        content = Frame(card, bg="#1c2541")
        content.pack(fill=BOTH, expand=True, padx=18, pady=12)

        top_row = Frame(content, bg="#1c2541")
        top_row.pack(fill=X, anchor=W)

        Label(
            top_row,
            text=icon_text,
            font=("Helvetica", 30),
            bg="#1c2541",
            fg="#f8fafc"
        ).pack(side=LEFT)

        if badge_text:
            Label(
                top_row,
                text=badge_text,
                font=("Helvetica", 9, "bold"),
                bg=bg_color,
                fg="black",
                padx=8,
                pady=2
            ).pack(side=RIGHT)

        Label(
            content,
            text=title,
            font=("times new roman", 16, "bold"),
            bg="#1c2541",
            fg="#f8fafc"
        ).pack(anchor=W, pady=(8, 4))

        Label(
            content,
            text=subtitle,
            font=("times new roman", 10),
            bg="#1c2541",
            fg="#94a3b8",
            wraplength=330,
            justify=LEFT
        ).pack(anchor=W, pady=(0, 12))

        btn = Button(
            content,
            text=f"Launch {title.split()[0]} →",
            command=command,
            font=("times new roman", 11, "bold"),
            bg=bg_color,
            fg="black" if bg_color in ("#06d6a0", "#ffb703") else "white",
            activebackground=hover_color,
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2"
        )
        btn.pack(side=BOTTOM, fill=X)

    def _update_clock(self):
        time_str = strftime('%I:%M:%S %p | %d %b %Y')
        self.lbl_clock.config(text=time_str)
        self.root.after(1000, self._update_clock)

    # ---------------- Application Launchers ----------------

    def open_object_recognition(self):
        subprocess.Popen([self.python_bin, "object_recognition.py"])

    def open_image_recognition(self):
        subprocess.Popen([self.python_bin, "image_recognition.py"])

    def open_student(self):
        subprocess.Popen([self.python_bin, "student.py"])

    def open_face_recog(self):
        subprocess.Popen([self.python_bin, "face_recogniton.py"])

    def open_train(self):
        subprocess.Popen([self.python_bin, "train.py"])

    def open_attend(self):
        subprocess.Popen([self.python_bin, "Attendence.py"])

    def open_dataset_folder(self):
        open_path("data")

    def open_developer(self):
        subprocess.Popen([self.python_bin, "Devloper.py"])

    def open_help(self):
        subprocess.Popen([self.python_bin, "help.py"])


def main():
    root = Tk()
    MainDashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
