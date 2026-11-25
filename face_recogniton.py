"""
Live Face Recognition & Attendance System
Real-time webcam face recognition using LBPH Face Recognizer and SQLite DB.
"""

import cv2
import os
import sys
from PIL import Image, ImageTk
from tkinter import Tk, Label, Button, Frame, messagebox
from datetime import datetime

from db_manager import get_db

class FaceRecognition:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time Face Recognition & Attendance")
        
        # Responsive geometry
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1200, int(screen_w * 0.90))
        win_h = min(720, int(screen_h * 0.85))
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.configure(bg="#0f172a")

        self.db = get_db()
        self.marked_students = {}

        # Header Title
        title_lbl = Label(
            self.root,
            text="LIVE FACE RECOGNITION ATTENDANCE",
            font=("times new roman", 22, "bold"),
            bg="#1e3a8a",
            fg="white"
        )
        title_lbl.pack(fill="x", ipady=12)

        # Content Card
        center_frame = Frame(self.root, bg="#1e293b", bd=2, relief="groove")
        center_frame.place(relx=0.5, rely=0.5, anchor="center", width=550, height=360)

        Label(
            center_frame,
            text="Face Recognition Scanner",
            font=("times new roman", 18, "bold"),
            bg="#1e293b",
            fg="#38bdf8"
        ).pack(pady=(25, 10))

        info_text = (
            "This module activates your camera for real-time face detection\n"
            "and recognition against trained student profiles.\n\n"
            "• Green Box: Recognized Student (Attendance Marked)\n"
            "• Red Box: Unrecognized Face\n\n"
            "Press 'q' or 'ESC' on the camera window to stop."
        )
        Label(
            center_frame,
            text=info_text,
            font=("times new roman", 12),
            bg="#1e293b",
            fg="#e2e8f0",
            justify="center"
        ).pack(pady=10)

        # Start Camera Button
        btn_recog = Button(
            center_frame,
            text="📷 Start Face Recognition Camera",
            command=self.face_recog,
            font=("times new roman", 14, "bold"),
            bg="#059669",
            fg="white",
            activebackground="#047857",
            activeforeground="white",
            bd=0,
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        btn_recog.pack(pady=20)

    # Save attendance to CSV and Database
    def mark_attendance(self, id_pred, roll, name, dep, face_img=None):
        attendance_folder = os.path.join(os.getcwd(), "attendance_records")
        os.makedirs(attendance_folder, exist_ok=True)

        now = datetime.now()
        date_today = now.strftime("%d-%m-%Y")
        hour_stamp = now.strftime("%H-00")
        safe_dep = dep.replace(" ", "_")

        file_name = f"attendance_{hour_stamp}_{safe_dep}_{date_today}.csv"
        file_path = os.path.join(attendance_folder, file_name)

        # Avoid duplicate within 1 hour
        last_marked_time = self.marked_students.get(roll)
        if last_marked_time and (now - last_marked_time).seconds < 3600:
            return

        try:
            if not os.path.exists(file_path):
                with open(file_path, "w", newline="") as f:
                    f.write("ID,Roll,Name,Dep,Time,Date,Status,Photo\n")

            time_str = now.strftime("%H:%M:%S")

            # Save snapshot photo
            photo_folder = os.path.join(os.getcwd(), "attendance_photos", date_today)
            os.makedirs(photo_folder, exist_ok=True)
            photo_filename = f"{name}_{roll}_{now.strftime('%H%M%S')}.jpg"
            photo_path = os.path.join(photo_folder, photo_filename)
            if face_img is not None and face_img.size > 0:
                cv2.imwrite(photo_path, face_img)

            # Append to CSV
            with open(file_path, "a", newline="") as f:
                f.write(f"{id_pred},{roll},{name},{dep},{time_str},{date_today},Present,{photo_path}\n")

            # Also log to SQLite database
            conn = self.db.get_connection()
            c = conn.cursor()
            c.execute("""
                INSERT INTO attendance (student_id, roll, name, department, time, date, status, photo_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (id_pred, roll, name, dep, time_str, date_today, "Present", photo_path))
            conn.commit()
            conn.close()

            self.marked_students[roll] = now

        except Exception as e:
            print(f"Error marking attendance: {e}")

    # Face recognition logic
    def face_recog(self):
        cascade_path = "haarcascade_frontalface_default.xml"
        classifier_path = "classifier.xml"

        if not os.path.exists(cascade_path):
            messagebox.showerror("Error", f"Haar cascade XML '{cascade_path}' not found!", parent=self.root)
            return

        if not os.path.exists(classifier_path):
            messagebox.showerror("Error", "classifier.xml not found! Please train the model first.", parent=self.root)
            return

        face_cascade = cv2.CascadeClassifier(cascade_path)
        try:
            clf = cv2.face.LBPHFaceRecognizer_create()
            clf.read(classifier_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load classifier: {e}", parent=self.root)
            return

        video_cap = cv2.VideoCapture(0)
        if not video_cap.isOpened():
            messagebox.showerror("Error", "Could not access webcam! Please connect a camera.", parent=self.root)
            return

        cv2.namedWindow("Live Face Recognition Attendance - Press 'q' to Exit", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Live Face Recognition Attendance - Press 'q' to Exit", 800, 600)

        while True:
            ret, img = video_cap.read()
            if not ret or img is None:
                break

            gray_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray_image, 1.2, 5)

            for (x, y, w, h) in faces:
                face_crop = img[y:y + h, x:x + w]
                try:
                    face_resized = cv2.resize(gray_image[y:y + h, x:x + w], (450, 450))
                    id_pred, distance = clf.predict(face_resized)
                except Exception:
                    id_pred, distance = -1, 999

                # In LBPH, 0 is exact match, 100+ is weak
                confidence = max(0, min(100, int(100 * (1 - distance / 300))))
                name, roll, dep = "Unknown", "Unknown", "Unknown"

                if id_pred != -1:
                    student_data = self.db.get_student_by_id(id_pred)
                    if student_data:
                        name = student_data.get("Name", "Unknown")
                        roll = student_data.get("Roll", "Unknown")
                        dep = student_data.get("Dep", "Unknown")

                if confidence >= 65 and name != "Unknown":
                    # Green box for recognized
                    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 200, 0), 2)
                    cv2.rectangle(img, (x, max(0, y - 75)), (x + w, y), (0, 200, 0), cv2.FILLED)
                    cv2.putText(img, f"Name: {name}", (x + 6, y - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    cv2.putText(img, f"Roll: {roll} ({confidence}%)", (x + 6, y - 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
                    cv2.putText(img, f"Dep: {dep}", (x + 6, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

                    self.mark_attendance(id_pred, roll, name, dep, face_crop)
                else:
                    # Red box for unknown
                    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 2)
                    cv2.rectangle(img, (x, max(0, y - 30)), (x + w, y), (0, 0, 255), cv2.FILLED)
                    cv2.putText(img, f"Unknown ({confidence}%)", (x + 6, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            # Instructions overlay
            cv2.putText(img, "Press 'q' or 'ESC' to exit", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.imshow("Live Face Recognition Attendance - Press 'q' to Exit", img)

            key = cv2.waitKey(20) & 0xFF
            if key in (ord('q'), ord('Q'), ord('b'), ord('B'), 27):
                break

        video_cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    root = Tk()
    app = FaceRecognition(root)
    root.mainloop()
