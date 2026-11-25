"""
Student Management System
Allows registration, update, deletion, search, and photo dataset capture for students.
Uses SQLite via db_manager (no external MySQL server required).
"""

from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk
from tkinter import messagebox
import cv2
import os

from db_manager import get_db

class student:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        
        # Responsive geometry
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1500, int(screen_w * 0.96))
        win_h = min(780, int(screen_h * 0.90))
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.configure(bg="#f8fafc")

        self.db = get_db()

        # Variables
        self.var_dep = StringVar()
        self.var_course = StringVar()
        self.var_year = StringVar()
        self.var_Sem = StringVar()
        self.var_id = StringVar()
        self.var_name = StringVar()
        self.var_div = StringVar()
        self.var_roll = StringVar()
        self.var_gender = StringVar()
        self.var_dob = StringVar()
        self.var_email = StringVar()
        self.var_phone = StringVar()
        self.var_address = StringVar()
        self.var_teacher = StringVar()
        self.var_photo = StringVar(value="Yes")
        self.var1 = IntVar(value=1)

        # Search variables
        self.var_search_by = StringVar(value="Select")
        self.var_search_text = StringVar()

        # Top Header Frame
        header_frame = Frame(self.root, bg="#1e3a8a", height=60)
        header_frame.pack(fill=X, side=TOP)
        header_frame.pack_propagate(False)

        title_lbl = Label(
            header_frame,
            text="STUDENT MANAGEMENT SYSTEM",
            font=("times new roman", 22, "bold"),
            bg="#1e3a8a",
            fg="white"
        )
        title_lbl.pack(side=LEFT, padx=20, pady=10)

        # Main Workspace Frame
        main_frame = Frame(self.root, bd=0, bg="#f1f5f9")
        main_frame.pack(fill=BOTH, expand=True, padx=15, pady=10)

        # ================= LEFT FRAME: Student Form =================
        left_frame = LabelFrame(
            main_frame,
            text="Student Details & Enrollment",
            font=("times new roman", 12, "bold"),
            bg="white",
            fg="#1e3a8a",
            bd=2,
            relief=RIDGE
        )
        left_frame.place(x=10, y=10, width=710, height=660)

        # Course Information Section
        course_frame = LabelFrame(
            left_frame,
            text="Course Info",
            font=("times new roman", 11, "bold"),
            bg="white",
            fg="#334155",
            bd=1,
            relief=RIDGE
        )
        course_frame.place(x=10, y=10, width=685, height=125)

        # Department
        Label(course_frame, text="Department:", font=("times new roman", 11, "bold"), bg="white").grid(row=0, column=0, padx=10, pady=8, sticky=W)
        self.dep_combo = ttk.Combobox(course_frame, textvariable=self.var_dep, font=("times new roman", 11), state="readonly", width=17)
        self.dep_combo["values"] = ("Select Department", "Computer", "IT", "Civil", "Mech", "Electrical", "Electronics", "Chemical", "Biotech")
        self.dep_combo.current(0)
        self.dep_combo.grid(row=0, column=1, padx=4, pady=8, sticky=W)

        # Course
        Label(course_frame, text="Course:", font=("times new roman", 11, "bold"), bg="white").grid(row=0, column=2, padx=10, pady=8, sticky=W)
        self.cor_combo = ttk.Combobox(course_frame, textvariable=self.var_course, font=("times new roman", 11), state="readonly", width=17)
        self.cor_combo["values"] = ("Select Course", "B.Tech", "M.Tech", "BCA", "MCA", "BBA", "B.Sc")
        self.cor_combo.current(0)
        self.cor_combo.grid(row=0, column=3, padx=4, pady=8, sticky=W)

        # Year
        Label(course_frame, text="Year:", font=("times new roman", 11, "bold"), bg="white").grid(row=1, column=0, padx=10, pady=8, sticky=W)
        self.year_combo = ttk.Combobox(course_frame, textvariable=self.var_year, font=("times new roman", 11), state="readonly", width=17)
        self.year_combo["values"] = ("Select Year", "2022-26", "2023-27", "2024-28", "2025-29", "2026-30")
        self.year_combo.current(0)
        self.year_combo.grid(row=1, column=1, padx=4, pady=8, sticky=W)

        # Semester
        Label(course_frame, text="Semester:", font=("times new roman", 11, "bold"), bg="white").grid(row=1, column=2, padx=10, pady=8, sticky=W)
        self.sem_combo = ttk.Combobox(course_frame, textvariable=self.var_Sem, font=("times new roman", 11), state="readonly", width=17)
        self.sem_combo["values"] = ("Select Semester", "1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th")
        self.sem_combo.current(0)
        self.sem_combo.grid(row=1, column=3, padx=4, pady=8, sticky=W)

        # Class Student Information Section
        class_frame = LabelFrame(
            left_frame,
            text="Class Student Information",
            font=("times new roman", 11, "bold"),
            bg="white",
            fg="#334155",
            bd=1,
            relief=RIDGE
        )
        class_frame.place(x=10, y=145, width=685, height=350)

        # Student ID
        Label(class_frame, text="Student ID:", font=("times new roman", 11, "bold"), bg="white").grid(row=0, column=0, padx=8, pady=6, sticky=W)
        self.id_entry = ttk.Entry(class_frame, textvariable=self.var_id, width=19, font=("times new roman", 11))
        self.id_entry.grid(row=0, column=1, padx=4, pady=6, sticky=W)

        # Student Name
        Label(class_frame, text="Student Name:", font=("times new roman", 11, "bold"), bg="white").grid(row=0, column=2, padx=8, pady=6, sticky=W)
        self.name_entry = ttk.Entry(class_frame, textvariable=self.var_name, width=19, font=("times new roman", 11))
        self.name_entry.grid(row=0, column=3, padx=4, pady=6, sticky=W)

        # Division
        Label(class_frame, text="Division:", font=("times new roman", 11, "bold"), bg="white").grid(row=1, column=0, padx=8, pady=6, sticky=W)
        self.div_combo = ttk.Combobox(class_frame, textvariable=self.var_div, font=("times new roman", 11), state="readonly", width=17)
        self.div_combo["values"] = ("A", "B", "C", "D", "E")
        self.div_combo.current(0)
        self.div_combo.grid(row=1, column=1, padx=4, pady=6, sticky=W)

        # Roll No
        Label(class_frame, text="Roll No:", font=("times new roman", 11, "bold"), bg="white").grid(row=1, column=2, padx=8, pady=6, sticky=W)
        self.roll_entry = ttk.Entry(class_frame, textvariable=self.var_roll, width=19, font=("times new roman", 11))
        self.roll_entry.grid(row=1, column=3, padx=4, pady=6, sticky=W)

        # Gender
        Label(class_frame, text="Gender:", font=("times new roman", 11, "bold"), bg="white").grid(row=2, column=0, padx=8, pady=6, sticky=W)
        self.gender_combo = ttk.Combobox(class_frame, textvariable=self.var_gender, font=("times new roman", 11), state="readonly", width=17)
        self.gender_combo["values"] = ("Male", "Female", "Other")
        self.gender_combo.current(0)
        self.gender_combo.grid(row=2, column=1, padx=4, pady=6, sticky=W)

        # D.O.B
        Label(class_frame, text="D.O.B:", font=("times new roman", 11, "bold"), bg="white").grid(row=2, column=2, padx=8, pady=6, sticky=W)
        self.dob_entry = ttk.Entry(class_frame, textvariable=self.var_dob, width=19, font=("times new roman", 11))
        self.dob_entry.grid(row=2, column=3, padx=4, pady=6, sticky=W)

        # Email
        Label(class_frame, text="Email:", font=("times new roman", 11, "bold"), bg="white").grid(row=3, column=0, padx=8, pady=6, sticky=W)
        self.email_entry = ttk.Entry(class_frame, textvariable=self.var_email, width=19, font=("times new roman", 11))
        self.email_entry.grid(row=3, column=1, padx=4, pady=6, sticky=W)

        # Phone
        Label(class_frame, text="Phone No:", font=("times new roman", 11, "bold"), bg="white").grid(row=3, column=2, padx=8, pady=6, sticky=W)
        self.phone_entry = ttk.Entry(class_frame, textvariable=self.var_phone, width=19, font=("times new roman", 11))
        self.phone_entry.grid(row=3, column=3, padx=4, pady=6, sticky=W)

        # Address
        Label(class_frame, text="Address:", font=("times new roman", 11, "bold"), bg="white").grid(row=4, column=0, padx=8, pady=6, sticky=W)
        self.address_entry = ttk.Entry(class_frame, textvariable=self.var_address, width=19, font=("times new roman", 11))
        self.address_entry.grid(row=4, column=1, padx=4, pady=6, sticky=W)

        # Teacher
        Label(class_frame, text="Teacher/Mentor:", font=("times new roman", 11, "bold"), bg="white").grid(row=4, column=2, padx=8, pady=6, sticky=W)
        self.teacher_entry = ttk.Entry(class_frame, textvariable=self.var_teacher, width=19, font=("times new roman", 11))
        self.teacher_entry.grid(row=4, column=3, padx=4, pady=6, sticky=W)

        # Photo Sample Radio
        Label(class_frame, text="Photo Sample:", font=("times new roman", 11, "bold"), bg="white").grid(row=5, column=0, padx=8, pady=8, sticky=W)
        Radiobutton(class_frame, text="Sample Captured", variable=self.var_photo, value="Yes", bg="white").grid(row=5, column=1, padx=4, pady=8, sticky=W)
        Radiobutton(class_frame, text="No Sample", variable=self.var_photo, value="No", bg="white").grid(row=5, column=2, padx=4, pady=8, sticky=W)

        # CRUD Action Buttons Frame
        btn_frame = Frame(left_frame, bd=1, relief=SOLID, bg="white")
        btn_frame.place(x=10, y=510, width=685, height=45)

        Button(btn_frame, text="Save", command=self.add_data, width=14, font=("times new roman", 11, "bold"), bg="#1d4ed8", fg="white", relief="flat", cursor="hand2").grid(row=0, column=0, padx=6, pady=6)
        Button(btn_frame, text="Update", command=self.update_data, width=14, font=("times new roman", 11, "bold"), bg="#059669", fg="white", relief="flat", cursor="hand2").grid(row=0, column=1, padx=6, pady=6)
        Button(btn_frame, text="Delete", command=self.delete_data, width=14, font=("times new roman", 11, "bold"), bg="#dc2626", fg="white", relief="flat", cursor="hand2").grid(row=0, column=2, padx=6, pady=6)
        Button(btn_frame, text="Reset", command=self.reset_data, width=14, font=("times new roman", 11, "bold"), bg="#475569", fg="white", relief="flat", cursor="hand2").grid(row=0, column=3, padx=6, pady=6)

        # Photo Dataset Capture Buttons Frame
        photo_btn_frame = Frame(left_frame, bd=1, relief=SOLID, bg="white")
        photo_btn_frame.place(x=10, y=565, width=685, height=45)

        Button(photo_btn_frame, text="📷 Take Photo Samples (Webcam)", command=self.generate_dataset, width=32, font=("times new roman", 11, "bold"), bg="#0284c7", fg="white", relief="flat", cursor="hand2").grid(row=0, column=0, padx=8, pady=6)
        Button(photo_btn_frame, text="🔄 Update Photo Samples", command=self.generate_dataset, width=32, font=("times new roman", 11, "bold"), bg="#d97706", fg="white", relief="flat", cursor="hand2").grid(row=0, column=1, padx=8, pady=6)

        # ================= RIGHT FRAME: Search & Table =================
        right_frame = LabelFrame(
            main_frame,
            text="Student Database Records",
            font=("times new roman", 12, "bold"),
            bg="white",
            fg="#1e3a8a",
            bd=2,
            relief=RIDGE
        )
        right_frame.place(x=730, y=10, width=730, height=660)

        # Search Bar
        search_frame = Frame(right_frame, bd=1, relief=SOLID, bg="#f8fafc")
        search_frame.place(x=10, y=10, width=705, height=55)

        Label(search_frame, text="Search By:", font=("times new roman", 11, "bold"), bg="#f8fafc", fg="#1e293b").grid(row=0, column=0, padx=10, pady=12, sticky=W)

        self.search_combo = ttk.Combobox(search_frame, textvariable=self.var_search_by, font=("times new roman", 11), state="readonly", width=14)
        self.search_combo["values"] = ("Select", "Roll_No", "Phone_No", "Student_ID", "Name")
        self.search_combo.current(0)
        self.search_combo.grid(row=0, column=1, padx=4, pady=12, sticky=W)

        self.search_entry = ttk.Entry(search_frame, textvariable=self.var_search_text, width=16, font=("times new roman", 11))
        self.search_entry.grid(row=0, column=2, padx=6, pady=12, sticky=W)

        Button(search_frame, text="Search", command=self.search_data, width=10, font=("times new roman", 10, "bold"), bg="#2563eb", fg="white", relief="flat", cursor="hand2").grid(row=0, column=3, padx=4, pady=12)
        Button(search_frame, text="Show All", command=self.fetch_data, width=10, font=("times new roman", 10, "bold"), bg="#475569", fg="white", relief="flat", cursor="hand2").grid(row=0, column=4, padx=4, pady=12)

        # Table View
        table_container = Frame(right_frame, bd=1, relief=SOLID, bg="white")
        table_container.place(x=10, y=75, width=705, height=545)

        scroll_x = ttk.Scrollbar(table_container, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_container, orient=VERTICAL)

        cols = ("dep", "course", "year", "sem", "id", "name", "div", "roll", "gender", "dob", "email", "phone", "address", "teacher", "photo")
        self.student_table = ttk.Treeview(
            table_container,
            columns=cols,
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set
        )

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.student_table.xview)
        scroll_y.config(command=self.student_table.yview)

        self.student_table.heading("dep", text="Dept")
        self.student_table.heading("course", text="Course")
        self.student_table.heading("year", text="Year")
        self.student_table.heading("sem", text="Sem")
        self.student_table.heading("id", text="ID")
        self.student_table.heading("name", text="Name")
        self.student_table.heading("div", text="Div")
        self.student_table.heading("roll", text="Roll No")
        self.student_table.heading("gender", text="Gender")
        self.student_table.heading("dob", text="D.O.B")
        self.student_table.heading("email", text="Email")
        self.student_table.heading("phone", text="Phone")
        self.student_table.heading("address", text="Address")
        self.student_table.heading("teacher", text="Teacher")
        self.student_table.heading("photo", text="Photo")
        self.student_table["show"] = "headings"

        col_widths = {
            "dep": 80, "course": 80, "year": 70, "sem": 50, "id": 65, "name": 100,
            "div": 45, "roll": 85, "gender": 65, "dob": 80, "email": 120, "phone": 95,
            "address": 100, "teacher": 90, "photo": 65
        }
        for col_name, width in col_widths.items():
            self.student_table.column(col_name, width=width)

        self.student_table.pack(fill=BOTH, expand=True)
        self.student_table.bind("<ButtonRelease-1>", self.get_cursor)

        self.fetch_data()

    # ================= CRUD Functions =================

    def add_data(self):
        if self.var_dep.get() in ("Select Department", "") or not self.var_name.get() or not self.var_id.get():
            messagebox.showerror("Error", "Student ID, Name, and Department are required!", parent=self.root)
            return

        try:
            student_id = int(self.var_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Student ID must be a valid integer!", parent=self.root)
            return

        data = (
            self.var_dep.get(),
            self.var_course.get(),
            self.var_year.get(),
            self.var_Sem.get(),
            student_id,
            self.var_name.get().strip(),
            self.var_div.get(),
            self.var_roll.get().strip(),
            self.var_gender.get(),
            self.var_dob.get(),
            self.var_email.get(),
            self.var_phone.get(),
            self.var_address.get(),
            self.var_teacher.get(),
            self.var_photo.get()
        )

        success, msg = self.db.add_student(data)
        if success:
            self.fetch_data()
            messagebox.showinfo("Success", f"Student '{self.var_name.get()}' registered successfully!", parent=self.root)
        else:
            messagebox.showerror("Error", f"Could not save student: {msg}", parent=self.root)

    def fetch_data(self):
        rows = self.db.get_all_students()
        self.student_table.delete(*self.student_table.get_children())
        for row in rows:
            self.student_table.insert("", END, values=row)

    def get_cursor(self, event=None):
        cursor_focus = self.student_table.focus()
        if not cursor_focus:
            return
        content = self.student_table.item(cursor_focus)
        data = content.get("values", [])
        if len(data) >= 15:
            self.var_dep.set(data[0])
            self.var_course.set(data[1])
            self.var_year.set(data[2])
            self.var_Sem.set(data[3])
            self.var_id.set(str(data[4]))
            self.var_name.set(data[5])
            self.var_div.set(data[6])
            self.var_roll.set(str(data[7]))
            self.var_gender.set(data[8])
            self.var_dob.set(data[9])
            self.var_email.set(data[10])
            self.var_phone.set(str(data[11]))
            self.var_address.set(data[12])
            self.var_teacher.set(data[13])
            self.var_photo.set(data[14])

    def update_data(self):
        if not self.var_id.get():
            messagebox.showerror("Error", "Student ID is required to update details!", parent=self.root)
            return

        try:
            student_id = int(self.var_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Invalid Student ID format!", parent=self.root)
            return

        confirm = messagebox.askyesno("Confirm Update", f"Update details for Student ID {student_id}?", parent=self.root)
        if not confirm:
            return

        data = (
            self.var_dep.get(),
            self.var_course.get(),
            self.var_year.get(),
            self.var_Sem.get(),
            self.var_name.get().strip(),
            self.var_div.get(),
            self.var_roll.get().strip(),
            self.var_gender.get(),
            self.var_dob.get(),
            self.var_email.get(),
            self.var_phone.get(),
            self.var_address.get(),
            self.var_teacher.get(),
            self.var_photo.get()
        )

        success, msg = self.db.update_student(student_id, data)
        if success:
            self.fetch_data()
            messagebox.showinfo("Success", "Student details updated successfully!", parent=self.root)
        else:
            messagebox.showerror("Error", f"Failed to update: {msg}", parent=self.root)

    def delete_data(self):
        if not self.var_id.get():
            messagebox.showerror("Error", "Student ID is required to delete record!", parent=self.root)
            return

        try:
            student_id = int(self.var_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Invalid Student ID!", parent=self.root)
            return

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete Student ID {student_id}?", parent=self.root)
        if not confirm:
            return

        success, msg = self.db.delete_student(student_id)
        if success:
            self.fetch_data()
            self.reset_data()
            messagebox.showinfo("Deleted", "Student record successfully deleted!", parent=self.root)
        else:
            messagebox.showerror("Error", f"Delete failed: {msg}", parent=self.root)

    def reset_data(self):
        self.var_dep.set("Select Department")
        self.var_course.set("Select Course")
        self.var_year.set("Select Year")
        self.var_Sem.set("Select Semester")
        self.var_id.set("")
        self.var_name.set("")
        self.var_div.set("A")
        self.var_roll.set("")
        self.var_gender.set("Male")
        self.var_dob.set("")
        self.var_email.set("")
        self.var_phone.set("")
        self.var_address.set("")
        self.var_teacher.set("")
        self.var_photo.set("Yes")

    def search_data(self):
        field = self.var_search_by.get()
        text = self.var_search_text.get().strip()

        if field == "Select" or not text:
            messagebox.showerror("Search Error", "Please select a field and enter a search query!", parent=self.root)
            return

        rows = self.db.search_students(field, text)
        self.student_table.delete(*self.student_table.get_children())
        if rows:
            for row in rows:
                self.student_table.insert("", END, values=row)
        else:
            messagebox.showinfo("Search Results", f"No records found matching '{text}'.", parent=self.root)

    # ================= Face Dataset Capture =================

    def generate_dataset(self):
        student_id_str = self.var_id.get().strip()
        student_name = self.var_name.get().strip()

        if not student_id_str or not student_name:
            messagebox.showerror("Error", "Student ID and Name are required before taking photo samples!", parent=self.root)
            return

        try:
            student_id = int(student_id_str)
        except ValueError:
            messagebox.showerror("Error", "Student ID must be a numeric integer!", parent=self.root)
            return

        os.makedirs("data", exist_ok=True)
        cascade_path = "haarcascade_frontalface_default.xml"
        if not os.path.exists(cascade_path):
            messagebox.showerror("Error", f"Haar cascade XML '{cascade_path}' not found in folder!", parent=self.root)
            return

        face_classifier = cv2.CascadeClassifier(cascade_path)
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            messagebox.showerror("Error", "Could not access webcam! Please connect a camera.", parent=self.root)
            return

        messagebox.showinfo(
            "Instructions",
            f"Starting face capture for {student_name} (ID: {student_id}).\n\n"
            "Look at the camera. 50 face samples will be captured.\n"
            "Press 'q' or 'ESC' at any time to exit.",
            parent=self.root
        )

        img_id = 0
        target_samples = 50

        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_classifier.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                img_id += 1
                face_crop = gray[y:y+h, x:x+w]
                face_resized = cv2.resize(face_crop, (450, 450))

                file_path = os.path.join("data", f"user.{student_id}.{img_id}.jpg")
                cv2.imwrite(file_path, face_resized)

                # Draw green feedback box on live frame
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(
                    frame,
                    f"Sample: {img_id}/{target_samples}",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )
                break # Capture 1 face per frame

            cv2.imshow("Face Dataset Capture - Press 'q' to stop", frame)

            key = cv2.waitKey(60) & 0xFF
            if key in (ord('q'), ord('Q'), 27, 13) or img_id >= target_samples:
                break

        cap.release()
        cv2.destroyAllWindows()

        if img_id > 0:
            self.db.mark_photo_sample_taken(student_id)
            self.var_photo.set("Yes")
            self.fetch_data()
            messagebox.showinfo(
                "Completed",
                f"Captured {img_id} samples for Student ID {student_id}!\n"
                "Don't forget to run 'Train Data' from the main dashboard to update the model.",
                parent=self.root
            )


if __name__ == "__main__":
    root = Tk()
    obj = student(root)
    root.mainloop()