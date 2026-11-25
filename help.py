"""
Help & Technical Support Window
"""

from tkinter import *

class HelpSupport:
    def __init__(self, root):
        self.root = root
        self.root.title("Help & System Support")
        self.root.geometry("640x440")
        self.root.configure(bg="#0f172a")
        self.root.resizable(False, False)

        title_lbl = Label(
            self.root,
            text="HELP & SYSTEM SUPPORT",
            font=("times new roman", 20, "bold"),
            bg="#1e3a8a",
            fg="white"
        )
        title_lbl.pack(fill="x", ipady=10)

        card = Frame(self.root, bg="#1e293b", bd=2, relief="groove")
        card.place(relx=0.5, rely=0.55, anchor="center", width=560, height=330)

        Label(
            card,
            text="System Guide & Troubleshooting",
            font=("times new roman", 16, "bold"),
            bg="#1e293b",
            fg="#38bdf8"
        ).pack(pady=(15, 8))

        guide = (
            "1. Image Recognition Studio: Upload any image to detect all faces,\n"
            "   inspect image metadata, and look up matching registered students.\n\n"
            "2. Student Management: Register new students, update information, or\n"
            "   take 50 webcam training samples with 1 click.\n\n"
            "3. Model Training: Run 'Train Data' whenever new photo samples are added.\n\n"
            "4. Database: Runs out-of-the-box using high-performance local SQLite.\n\n"
            "📧 Email Support: support@facerecognition.local / college@gmail.com"
        )
        Label(
            card,
            text=guide,
            font=("times new roman", 11),
            bg="#1e293b",
            fg="#e2e8f0",
            justify="left"
        ).pack(padx=20, pady=10)

        Button(
            card,
            text="Close Help",
            command=self.root.destroy,
            font=("times new roman", 11, "bold"),
            bg="#0284c7",
            fg="white",
            relief="flat",
            padx=18,
            pady=4,
            cursor="hand2"
        ).pack(pady=8)


if __name__ == "__main__":
    root = Tk()
    HelpSupport(root)
    root.mainloop()
