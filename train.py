"""
Model Trainer for Face Recognition System
Trains the LBPH (Local Binary Patterns Histograms) Face Recognizer on images in the data/ directory.
"""

import cv2
import os
import numpy as np
from PIL import Image
from tkinter import Tk, Label, Button, Frame, ttk, messagebox
import threading

class Train:
    def __init__(self, root):
        self.root = root
        self.root.title("Train Dataset Model")
        self.root.geometry("640x380")
        self.root.configure(bg="#0f172a")
        self.root.resizable(False, False)

        title_lbl = Label(
            self.root,
            text="AI MODEL TRAINING CENTER",
            font=("times new roman", 20, "bold"),
            bg="#1e3a8a",
            fg="white"
        )
        title_lbl.pack(fill="x", ipady=12)

        card = Frame(self.root, bg="#1e293b", bd=2, relief="groove")
        card.place(relx=0.5, rely=0.55, anchor="center", width=560, height=270)

        Label(
            card,
            text="Train LBPH Face Recognizer",
            font=("times new roman", 16, "bold"),
            bg="#1e293b",
            fg="#38bdf8"
        ).pack(pady=(15, 6))

        info = (
            "This process reads all face photos captured in the 'data/' folder,\n"
            "extracts face patterns, and generates an updated 'classifier.xml'.\n"
            "Run this whenever you add new students or capture new photos."
        )
        Label(
            card,
            text=info,
            font=("times new roman", 11),
            bg="#1e293b",
            fg="#cbd5e1",
            justify="center"
        ).pack(pady=6)

        self.progress = ttk.Progressbar(card, orient="horizontal", length=480, mode="determinate")
        self.progress.pack(pady=12)

        self.lbl_status = Label(
            card,
            text="Ready to train.",
            font=("times new roman", 10),
            bg="#1e293b",
            fg="#94a3b8"
        )
        self.lbl_status.pack(pady=(0, 10))

        self.train_btn = Button(
            card,
            text="🚀 START TRAINING",
            command=self.start_training_thread,
            font=("times new roman", 13, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        self.train_btn.pack()

    def start_training_thread(self):
        self.train_btn.config(state="disabled", text="Training in Progress...")
        self.progress["value"] = 0
        threading.Thread(target=self.train_classifier, daemon=True).start()

    def train_classifier(self):
        data_dir = "data"
        if not os.path.exists(data_dir):
            self.root.after(0, lambda: messagebox.showerror("Error", "No 'data/' folder found! Please take photo samples first.", parent=self.root))
            self.root.after(0, self._reset_btn)
            return

        image_paths = [os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.lower().endswith((".jpg", ".png", ".jpeg"))]

        if not image_paths:
            self.root.after(0, lambda: messagebox.showerror("Error", "No images found in 'data/' folder! Capture student samples first.", parent=self.root))
            self.root.after(0, self._reset_btn)
            return

        total_files = len(image_paths)
        faces = []
        ids = []

        self.root.after(0, lambda: self.lbl_status.config(text=f"Loading {total_files} sample images..."))

        for i, img_path in enumerate(image_paths):
            try:
                # Format: user.<id>.<img_id>.jpg
                base_name = os.path.basename(img_path)
                parts = base_name.split(".")
                if len(parts) >= 3 and parts[0] == "user":
                    student_id = int(parts[1])
                else:
                    continue

                pil_img = Image.open(img_path).convert('L')
                pil_img = pil_img.resize((450, 450))
                image_np = np.array(pil_img, 'uint8')

                faces.append(image_np)
                ids.append(student_id)

            except Exception as e:
                print(f"Skipping corrupt image {img_path}: {e}")

            if i % 10 == 0 or i == total_files - 1:
                pct = int(((i + 1) / total_files) * 70)
                self.root.after(0, lambda p=pct, curr=i+1: self._update_progress(p, f"Reading: {curr}/{total_files} images"))

        if not faces:
            self.root.after(0, lambda: messagebox.showerror("Error", "No valid 'user.<id>.<count>.jpg' images found in dataset!", parent=self.root))
            self.root.after(0, self._reset_btn)
            return

        ids = np.array(ids)

        self.root.after(0, lambda: self._update_progress(80, "Training LBPH Face Recognizer..."))

        try:
            clf = cv2.face.LBPHFaceRecognizer_create()
            clf.train(faces, ids)
            self.root.after(0, lambda: self._update_progress(95, "Saving trained model to classifier.xml..."))
            clf.write("classifier.xml")

            unique_students = len(np.unique(ids))
            self.root.after(0, lambda: self._update_progress(100, f"Training complete! ({len(faces)} faces, {unique_students} students)"))
            self.root.after(0, lambda: messagebox.showinfo(
                "Training Complete",
                f"Successfully trained model with {len(faces)} image samples across {unique_students} students!\nSaved to 'classifier.xml'.",
                parent=self.root
            ))
        except Exception as e:
            self.root.after(0, lambda err=str(e): messagebox.showerror("Training Error", f"Failed to train classifier: {err}", parent=self.root))

        self.root.after(0, self._reset_btn)

    def _update_progress(self, val, msg):
        self.progress["value"] = val
        self.lbl_status.config(text=msg)

    def _reset_btn(self):
        self.train_btn.config(state="normal", text="🚀 START TRAINING")


if __name__ == "__main__":
    root = Tk()
    obj = Train(root)
    root.mainloop()
