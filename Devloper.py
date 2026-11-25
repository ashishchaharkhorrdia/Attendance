"""
Developer Information Window
"""

from tkinter import *
from PIL import Image, ImageTk
import os

class Developer:
    def __init__(self, root):
        self.root = root
        self.root.title("Developer Information")
        self.root.geometry("680x480")
        self.root.configure(bg="#0f172a")
        self.root.resizable(False, False)

        title_lbl = Label(
            self.root,
            text="DEVELOPER PROFILE",
            font=("times new roman", 20, "bold"),
            bg="#1e3a8a",
            fg="white"
        )
        title_lbl.pack(fill="x", ipady=10)

        main_card = Frame(self.root, bg="#1e293b", bd=2, relief="groove")
        main_card.place(relx=0.5, rely=0.55, anchor="center", width=580, height=360)

        # Developer photo or placeholder
        photo_path = "images/selfi2.jpg"
        if os.path.exists(photo_path):
            try:
                img = Image.open(photo_path).resize((130, 130), Image.Resampling.LANCZOS)
                self.photoimg = ImageTk.PhotoImage(img)
                lbl_img = Label(main_card, image=self.photoimg, bg="#1e293b")
                lbl_img.pack(pady=(15, 10))
            except Exception:
                pass

        Label(
            main_card,
            text="Ashish Chahar",
            font=("times new roman", 18, "bold"),
            bg="#1e293b",
            fg="#38bdf8"
        ).pack()

        Label(
            main_card,
            text="Full-Stack Python & AI Developer",
            font=("times new roman", 13, "italic"),
            bg="#1e293b",
            fg="#94a3b8"
        ).pack(pady=4)

        bio_text = (
            "Specialized in Computer Vision, Machine Learning, and GUI Systems.\n"
            "Project: Advanced Face Recognition Attendance & Image Inspection System.\n"
            "Stack: Python 3, OpenCV (LBPH & Haar Cascade), SQLite, Tkinter, PIL."
        )
        Label(
            main_card,
            text=bio_text,
            font=("times new roman", 11),
            bg="#1e293b",
            fg="#e2e8f0",
            justify="center"
        ).pack(pady=12)

        Button(
            main_card,
            text="Close",
            command=self.root.destroy,
            font=("times new roman", 11, "bold"),
            bg="#475569",
            fg="white",
            relief="flat",
            padx=18,
            pady=4,
            cursor="hand2"
        ).pack(pady=6)


if __name__ == "__main__":
    root = Tk()
    Developer(root)
    root.mainloop()
