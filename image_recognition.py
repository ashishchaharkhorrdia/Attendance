"""
Advanced Image Recognition & Inspection Studio
Enables single-image analysis, multiple-face recognition, metadata inspection,
profile retrieval, report export, and batch processing.
"""

import os
import sys
import glob
import cv2
import numpy as np
from datetime import datetime
from PIL import Image, ImageTk

from tkinter import (
    Tk, Toplevel, Frame, Label, LabelFrame, Button, Entry, Text,
    Scrollbar, Canvas, ttk, filedialog, messagebox, StringVar, IntVar,
    HORIZONTAL, VERTICAL, RIGHT, LEFT, BOTH, X, Y, TOP, BOTTOM, W, E, END, SOLID
)

from db_manager import get_db
from utils import FaceRecognitionEngine, get_image_metadata, open_path


class ImageRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Image & Face Recognition Studio")
        
        # Responsive geometry
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1400, int(screen_w * 0.95))
        win_h = min(850, int(screen_h * 0.90))
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.minsize(1050, 680)
        self.root.configure(bg="#0d1b2a")

        self.db = get_db()
        self.engine = FaceRecognitionEngine()

        # State
        self.current_image_path = None
        self.analysis_result = None
        self.current_face_index = 0
        self.photo_reference = None
        self.crop_reference = None
        self.show_annotations = True

        self._build_ui()

    def _build_ui(self):
        # ----------------- Top Header -----------------
        header_frame = Frame(self.root, bg="#1b263b", height=70)
        header_frame.pack(fill=X, side=TOP)
        header_frame.pack_propagate(False)

        title_lbl = Label(
            header_frame,
            text="AI IMAGE & FACE RECOGNITION SYSTEM",
            font=("Helvetica", 20, "bold"),
            bg="#1b263b",
            fg="#e0e1dd"
        )
        title_lbl.pack(side=LEFT, padx=25, pady=15)

        model_status = "Model: READY (LBPH)" if self.engine.is_trained else "Model: NOT TRAINED"
        status_color = "#4ade80" if self.engine.is_trained else "#f87171"
        self.status_badge = Label(
            header_frame,
            text=f"● {model_status}",
            font=("Helvetica", 11, "bold"),
            bg="#1b263b",
            fg=status_color
        )
        self.status_badge.pack(side=RIGHT, padx=25)

        # ----------------- Main Split Container -----------------
        main_container = Frame(self.root, bg="#0d1b2a")
        main_container.pack(fill=BOTH, expand=True, padx=15, pady=12)

        # LEFT COLUMN: Image Display & Controls
        left_col = Frame(main_container, bg="#0d1b2a", width=680)
        left_col.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 10))

        # Toolbar Frame
        toolbar = Frame(left_col, bg="#1b263b", bd=1, relief=SOLID)
        toolbar.pack(fill=X, pady=(0, 8))

        btn_select = Button(
            toolbar,
            text="📂 Browse Image",
            command=self.select_image_file,
            font=("Helvetica", 11, "bold"),
            bg="#0077b6",
            fg="white",
            activebackground="#023e8a",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )
        btn_select.pack(side=LEFT, padx=8, pady=6)

        btn_sample = Button(
            toolbar,
            text="🧪 Quick Sample",
            command=self.load_quick_sample,
            font=("Helvetica", 11, "bold"),
            bg="#2a9d8f",
            fg="white",
            activebackground="#1d7065",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )
        btn_sample.pack(side=LEFT, padx=4, pady=6)

        btn_webcam = Button(
            toolbar,
            text="📷 Capture Webcam",
            command=self.capture_from_camera,
            font=("Helvetica", 11, "bold"),
            bg="#e76f51",
            fg="white",
            activebackground="#b24930",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )
        btn_webcam.pack(side=LEFT, padx=4, pady=6)

        btn_batch = Button(
            toolbar,
            text="📚 Batch Folder",
            command=self.open_batch_dialog,
            font=("Helvetica", 11, "bold"),
            bg="#7209b7",
            fg="white",
            activebackground="#560bad",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )
        btn_batch.pack(side=LEFT, padx=4, pady=6)

        self.btn_toggle_annot = Button(
            toolbar,
            text="👁️ Toggle Boxes",
            command=self.toggle_annotations,
            font=("Helvetica", 10),
            bg="#415a77",
            fg="white",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2"
        )
        self.btn_toggle_annot.pack(side=RIGHT, padx=8, pady=6)

        # Image Canvas Frame
        canvas_card = LabelFrame(
            left_col,
            text=" Image Visualizer ",
            font=("Helvetica", 11, "bold"),
            bg="#1b263b",
            fg="#e0e1dd",
            bd=1,
            relief=SOLID
        )
        canvas_card.pack(fill=BOTH, expand=True)

        self.canvas = Canvas(canvas_card, bg="#111827", highlightthickness=0)
        self.canvas.pack(fill=BOTH, expand=True, padx=6, pady=6)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        # Initial Welcome Canvas Banner
        self._show_placeholder_canvas()

        # Face selector bar (if multi-face)
        self.face_selector_frame = Frame(left_col, bg="#1b263b")
        self.face_selector_frame.pack(fill=X, pady=(6, 0))
        self.face_selector_lbl = Label(
            self.face_selector_frame,
            text="No image loaded yet.",
            font=("Helvetica", 10),
            bg="#1b263b",
            fg="#94a3b8"
        )
        self.face_selector_lbl.pack(side=LEFT, padx=10, pady=4)

        # RIGHT COLUMN: Inspection & Details Notebook
        right_col = Frame(main_container, bg="#0d1b2a", width=550)
        right_col.pack(side=RIGHT, fill=BOTH, expand=False, padx=(10, 0))

        # Notebook tabs
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background="#0d1b2a", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1b263b", foreground="#e0e1dd", font=("Helvetica", 11, "bold"), padding=[14, 6])
        style.map("TNotebook.Tab", background=[("selected", "#0077b6")], foreground=[("selected", "white")])

        self.notebook = ttk.Notebook(right_col)
        self.notebook.pack(fill=BOTH, expand=True)

        # Tab 1: Recognized Person & Image Details
        tab_details = Frame(self.notebook, bg="#1b263b")
        self.notebook.add(tab_details, text="  👤 Details & Profile  ")
        self._build_details_tab(tab_details)

        # Tab 2: Recognition History
        tab_history = Frame(self.notebook, bg="#1b263b")
        self.notebook.add(tab_history, text="  📜 Recognition History  ")
        self._build_history_tab(tab_history)

        # Bottom Action Bar
        bottom_bar = Frame(self.root, bg="#1b263b", height=50)
        bottom_bar.pack(fill=X, side=BOTTOM)
        bottom_bar.pack_propagate(False)

        self.status_text = Label(
            bottom_bar,
            text="Ready. Select an image or click 'Quick Sample' to test recognition.",
            font=("Helvetica", 10),
            bg="#1b263b",
            fg="#94a3b8"
        )
        self.status_text.pack(side=LEFT, padx=20)

        btn_export = Button(
            bottom_bar,
            text="📥 Export Report",
            command=self.export_report,
            font=("Helvetica", 10, "bold"),
            bg="#2a9d8f",
            fg="white",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2"
        )
        btn_export.pack(side=RIGHT, padx=12)

        btn_close = Button(
            bottom_bar,
            text="Close Studio",
            command=self.root.destroy,
            font=("Helvetica", 10),
            bg="#475569",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2"
        )
        btn_close.pack(side=RIGHT, padx=6)

    def _build_details_tab(self, parent):
        scroll_canvas = Canvas(parent, bg="#1b263b", highlightthickness=0)
        scrollbar = Scrollbar(parent, orient=VERTICAL, command=scroll_canvas.yview)
        scrollable_frame = Frame(scroll_canvas, bg="#1b263b")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))
        )
        scroll_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        scroll_canvas.configure(yscrollcommand=scrollbar.set)

        scroll_canvas.pack(side=LEFT, fill=BOTH, expand=True, padx=6, pady=6)
        scrollbar.pack(side=RIGHT, fill=Y, pady=6)

        # 1. Verification Banner
        self.verdict_frame = Frame(scrollable_frame, bg="#334155", bd=1, relief=SOLID)
        self.verdict_frame.pack(fill=X, padx=10, pady=(6, 10))

        self.verdict_title = Label(
            self.verdict_frame,
            text="WAITING FOR IMAGE...",
            font=("Helvetica", 14, "bold"),
            bg="#334155",
            fg="#94a3b8"
        )
        self.verdict_title.pack(anchor=W, padx=12, pady=(8, 2))

        self.verdict_subtitle = Label(
            self.verdict_frame,
            text="Select an image to detect faces and extract details.",
            font=("Helvetica", 10),
            bg="#334155",
            fg="#cbd5e1"
        )
        self.verdict_subtitle.pack(anchor=W, padx=12, pady=(0, 8))

        # Face thumbnail preview card
        thumb_card = Frame(scrollable_frame, bg="#1b263b")
        thumb_card.pack(fill=X, padx=10, pady=4)

        self.face_crop_lbl = Label(thumb_card, text="[Face Preview]", bg="#0f172a", fg="#64748b", width=16, height=8)
        self.face_crop_lbl.pack(side=LEFT, padx=(0, 15))

        self.quick_metrics_lbl = Label(
            thumb_card,
            text="Face Crop: N/A\nConfidence: N/A\nMatch Score: N/A\nBounding Box: N/A",
            font=("Courier", 10),
            bg="#1b263b",
            fg="#e2e8f0",
            justify=LEFT
        )
        self.quick_metrics_lbl.pack(side=LEFT, fill=BOTH, expand=True)

        # 2. Identified Person Information Frame
        person_group = LabelFrame(
            scrollable_frame,
            text="  👤 Registered Person Profile  ",
            font=("Helvetica", 11, "bold"),
            bg="#1b263b",
            fg="#38bdf8",
            bd=1,
            relief=SOLID
        )
        person_group.pack(fill=X, padx=10, pady=8)

        self.person_fields = {}
        fields = [
            ("Full Name:", "Name"),
            ("Student ID:", "Student_id"),
            ("Roll Number:", "Roll"),
            ("Department:", "Dep"),
            ("Course:", "course"),
            ("Year & Sem:", "Year_Sem"),
            ("Division:", "Division"),
            ("Gender:", "Gender"),
            ("Date of Birth:", "DOB"),
            ("Email Address:", "Email"),
            ("Phone Number:", "Phone"),
            ("Address:", "Address"),
            ("Mentor/Teacher:", "Teacher"),
            ("Photo Status:", "PhotoSample"),
        ]

        grid_frame = Frame(person_group, bg="#1b263b")
        grid_frame.pack(fill=X, padx=10, pady=8)

        for i, (label_text, key) in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2

            l = Label(grid_frame, text=label_text, font=("Helvetica", 9, "bold"), bg="#1b263b", fg="#94a3b8", anchor=W)
            l.grid(row=row, column=col, sticky=W, padx=(4, 6), pady=3)

            val = Label(grid_frame, text="—", font=("Helvetica", 10), bg="#1b263b", fg="#f8fafc", anchor=W)
            val.grid(row=row, column=col+1, sticky=W, padx=(0, 14), pady=3)
            self.person_fields[key] = val

        # 3. Image Technical Metadata Frame
        meta_group = LabelFrame(
            scrollable_frame,
            text="  📸 Image Technical Metadata  ",
            font=("Helvetica", 11, "bold"),
            bg="#1b263b",
            fg="#a78bfa",
            bd=1,
            relief=SOLID
        )
        meta_group.pack(fill=X, padx=10, pady=8)

        self.meta_fields = {}
        meta_keys = [
            ("File Name:", "filename"),
            ("Resolution:", "resolution"),
            ("Megapixels:", "megapixels"),
            ("Format:", "format"),
            ("File Size:", "filesize"),
            ("Color Mode:", "mode"),
            ("Faces Detected:", "faces_detected"),
            ("Last Modified:", "modified")
        ]

        m_grid = Frame(meta_group, bg="#1b263b")
        m_grid.pack(fill=X, padx=10, pady=8)

        for i, (label_text, key) in enumerate(meta_keys):
            row = i // 2
            col = (i % 2) * 2

            l = Label(m_grid, text=label_text, font=("Helvetica", 9, "bold"), bg="#1b263b", fg="#94a3b8", anchor=W)
            l.grid(row=row, column=col, sticky=W, padx=(4, 6), pady=3)

            val = Label(m_grid, text="—", font=("Helvetica", 9), bg="#1b263b", fg="#f8fafc", anchor=W)
            val.grid(row=row, column=col+1, sticky=W, padx=(0, 14), pady=3)
            self.meta_fields[key] = val

    def _build_history_tab(self, parent):
        top_bar = Frame(parent, bg="#1b263b")
        top_bar.pack(fill=X, padx=10, pady=8)

        btn_refresh = Button(
            top_bar,
            text="🔄 Refresh History",
            command=self.load_history_table,
            font=("Helvetica", 10),
            bg="#0077b6",
            fg="white",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        )
        btn_refresh.pack(side=LEFT)

        tree_frame = Frame(parent, bg="#1b263b")
        tree_frame.pack(fill=BOTH, expand=True, padx=10, pady=(0, 10))

        scroll_y = Scrollbar(tree_frame, orient=VERTICAL)
        scroll_x = Scrollbar(tree_frame, orient=HORIZONTAL)

        cols = ("id", "time", "name", "id_roll", "conf", "status", "source")
        self.history_tree = ttk.Treeview(
            tree_frame,
            columns=cols,
            show="headings",
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set
        )

        scroll_y.config(command=self.history_tree.yview)
        scroll_x.config(command=self.history_tree.xview)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.pack(side=BOTTOM, fill=X)
        self.history_tree.pack(fill=BOTH, expand=True)

        self.history_tree.heading("id", text="#")
        self.history_tree.heading("time", text="Timestamp")
        self.history_tree.heading("name", text="Recognized Person")
        self.history_tree.heading("id_roll", text="ID / Roll")
        self.history_tree.heading("conf", text="Confidence")
        self.history_tree.heading("status", text="Verdict")
        self.history_tree.heading("source", text="Image Source")

        self.history_tree.column("id", width=40, anchor="center")
        self.history_tree.column("time", width=130)
        self.history_tree.column("name", width=120)
        self.history_tree.column("id_roll", width=110)
        self.history_tree.column("conf", width=80, anchor="center")
        self.history_tree.column("status", width=90, anchor="center")
        self.history_tree.column("source", width=180)

        self.load_history_table()

    def _show_placeholder_canvas(self):
        self.canvas.delete("all")
        w = max(400, self.canvas.winfo_width())
        h = max(300, self.canvas.winfo_height())
        self.canvas.create_text(
            w // 2, h // 2 - 20,
            text="🖼️ No Image Selected",
            font=("Helvetica", 16, "bold"),
            fill="#475569"
        )
        self.canvas.create_text(
            w // 2, h // 2 + 15,
            text="Click 'Browse Image' or 'Quick Sample' to start.",
            font=("Helvetica", 11),
            fill="#64748b"
        )

    def _on_canvas_resize(self, event):
        if self.analysis_result and "annotated_image" in self.analysis_result:
            self.render_image_on_canvas()
        else:
            self._show_placeholder_canvas()

    # ---------------- Image Loading & Recognition ----------------

    def select_image_file(self):
        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.webp *.bmp *.tif"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("PNG files", "*.png"),
            ("All files", "*.*")
        ]
        chosen = filedialog.askopenfilename(
            title="Select Image to Recognize",
            initialdir=os.getcwd(),
            filetypes=filetypes
        )
        if chosen:
            self.process_image(chosen)

    def load_quick_sample(self):
        """Picks a sample image from existing dataset or attendance photos."""
        sample_candidates = glob.glob("data/*.jpg") + glob.glob("attendance_photos/*/*.jpg") + glob.glob("images/*.jpg")
        if not sample_candidates:
            messagebox.showinfo("Quick Sample", "No sample images found in data/ or attendance_photos/ folders.")
            return

        import random
        sample_file = random.choice(sample_candidates)
        self.process_image(sample_file)

    def capture_from_camera(self):
        """Captures a single frame from webcam and feeds to image recognizer."""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            messagebox.showerror("Webcam Error", "Could not access webcam device.")
            return

        ret, frame = cap.read()
        cap.release()

        if not ret or frame is None:
            messagebox.showerror("Capture Error", "Failed to capture image from camera.")
            return

        os.makedirs("captured_samples", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        saved_path = os.path.join("captured_samples", f"capture_{timestamp}.jpg")
        cv2.imwrite(saved_path, frame)
        self.process_image(saved_path)

    def toggle_annotations(self):
        self.show_annotations = not self.show_annotations
        self.btn_toggle_annot.config(text="👁️ Hide Boxes" if self.show_annotations else "👁️ Show Boxes")
        self.render_image_on_canvas()

    def process_image(self, image_path):
        self.current_image_path = image_path
        self.status_text.config(text=f"Analyzing {os.path.basename(image_path)}...")
        self.root.update_idletasks()

        # 1. Metadata
        meta = get_image_metadata(image_path)
        if not meta:
            messagebox.showerror("Error", f"Failed to load image from {image_path}")
            return

        # 2. Face Detection & Recognition
        self.analysis_result = self.engine.analyze_image(image_path, confidence_threshold=65)
        self.current_face_index = 0

        # Update metadata UI
        self.meta_fields["filename"].config(text=meta["filename"])
        self.meta_fields["resolution"].config(text=meta["resolution"])
        self.meta_fields["megapixels"].config(text=meta["megapixels"])
        self.meta_fields["format"].config(text=meta["format"])
        self.meta_fields["filesize"].config(text=meta["filesize"])
        self.meta_fields["mode"].config(text=meta["mode"])
        self.meta_fields["faces_detected"].config(text=str(self.analysis_result["total_faces"]))
        self.meta_fields["modified"].config(text=meta["modified"])

        # Update face selector bar
        for widget in self.face_selector_frame.winfo_children():
            widget.destroy()

        faces = self.analysis_result.get("faces", [])
        if len(faces) == 0:
            Label(
                self.face_selector_frame,
                text="⚠️ No clear human face detected in this image.",
                font=("Helvetica", 10, "bold"),
                bg="#1b263b",
                fg="#f87171"
            ).pack(side=LEFT, padx=10, pady=4)
            self._display_no_face_result()
        elif len(faces) == 1:
            Label(
                self.face_selector_frame,
                text="Detected 1 face in image.",
                font=("Helvetica", 10),
                bg="#1b263b",
                fg="#4ade80"
            ).pack(side=LEFT, padx=10, pady=4)
            self._display_face_details(0)
        else:
            Label(
                self.face_selector_frame,
                text=f"Found {len(faces)} faces: Select ->",
                font=("Helvetica", 10, "bold"),
                bg="#1b263b",
                fg="#38bdf8"
            ).pack(side=LEFT, padx=(10, 6), pady=4)

            for i in range(len(faces)):
                b = Button(
                    self.face_selector_frame,
                    text=f"Face #{i+1}",
                    command=lambda idx=i: self._display_face_details(idx),
                    font=("Helvetica", 9, "bold"),
                    bg="#0284c7" if i == 0 else "#334155",
                    fg="white",
                    relief="flat",
                    padx=8,
                    pady=2,
                    cursor="hand2"
                )
                b.pack(side=LEFT, padx=3, pady=4)
            self._display_face_details(0)

        # Render image
        self.render_image_on_canvas()

        # Log into history
        self._log_analysis_history()
        self.status_text.config(text=f"Analysis complete for {meta['filename']}.")

    def _display_no_face_result(self):
        self.verdict_frame.config(bg="#7f1d1d")
        self.verdict_title.config(text="NO FACE DETECTED", bg="#7f1d1d", fg="#fecaca")
        self.verdict_subtitle.config(
            text="The image was processed but no face could be isolated. Try a clearer portrait photo.",
            bg="#7f1d1d",
            fg="#fee2e2"
        )
        self.face_crop_lbl.config(image="", text="No Face", bg="#1e293b", fg="#64748b")
        self.quick_metrics_lbl.config(text="Status: No Face Found\nConfidence: 0%\nBounding Box: None")
        for key in self.person_fields:
            self.person_fields[key].config(text="N/A")

    def _display_face_details(self, face_idx):
        self.current_face_index = face_idx
        faces = self.analysis_result.get("faces", [])
        if face_idx >= len(faces):
            return

        face = faces[face_idx]
        is_rec = face.get("is_recognized", False)
        pred_id = face.get("predicted_id")
        confidence = face.get("confidence", 0)
        dist = face.get("distance", 999)
        bbox = face.get("bbox", (0, 0, 0, 0))

        # Show face thumbnail
        crop = face.get("face_crop")
        if crop is not None and crop.size > 0:
            try:
                rgb_crop = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
                pil_crop = Image.fromarray(rgb_crop).resize((110, 110), Image.Resampling.LANCZOS)
                self.crop_reference = ImageTk.PhotoImage(pil_crop)
                self.face_crop_lbl.config(image=self.crop_reference, text="")
            except Exception:
                self.face_crop_lbl.config(image="", text="[Face Crop]")

        # Update metrics label
        metrics_text = (
            f"Face #{face_idx+1} of {len(faces)}\n"
            f"Confidence: {confidence}% (Distance: {dist:.1f})\n"
            f"Position: X={bbox[0]}, Y={bbox[1]}, W={bbox[2]}, H={bbox[3]}\n"
            f"Classification: {'VERIFIED MATCH' if is_rec else 'UNRECOGNIZED'}"
        )
        self.quick_metrics_lbl.config(text=metrics_text)

        # Lookup in Database
        student_data = None
        if pred_id is not None:
            student_data = self.db.get_student_by_id(pred_id)

        if is_rec and student_data:
            self.verdict_frame.config(bg="#065f46") # Emerald green
            self.verdict_title.config(
                text=f"MATCH FOUND: {student_data.get('Name', 'Unknown').upper()}",
                bg="#065f46",
                fg="#a7f3d0"
            )
            self.verdict_subtitle.config(
                text=f"Student ID #{pred_id} verified with {confidence}% confidence score.",
                bg="#065f46",
                fg="#d1fae5"
            )

            # Populate profile fields
            self.person_fields["Name"].config(text=student_data.get("Name", "—"))
            self.person_fields["Student_id"].config(text=str(student_data.get("Student_id", "—")))
            self.person_fields["Roll"].config(text=student_data.get("Roll", "—"))
            self.person_fields["Dep"].config(text=student_data.get("Dep", "—"))
            self.person_fields["course"].config(text=student_data.get("course", "—"))
            self.person_fields["Year_Sem"].config(
                text=f"{student_data.get('Year', '')} / {student_data.get('Semester', '')}"
            )
            self.person_fields["Division"].config(text=student_data.get("Division", "—"))
            self.person_fields["Gender"].config(text=student_data.get("Gender", "—"))
            self.person_fields["DOB"].config(text=student_data.get("DOB", "—"))
            self.person_fields["Email"].config(text=student_data.get("Email", "—"))
            self.person_fields["Phone"].config(text=student_data.get("Phone", "—"))
            self.person_fields["Address"].config(text=student_data.get("Address", "—"))
            self.person_fields["Teacher"].config(text=student_data.get("Teacher", "—"))
            self.person_fields["PhotoSample"].config(text=student_data.get("PhotoSample", "Yes"))

        else:
            self.verdict_frame.config(bg="#9a3412") # Orange / Red
            self.verdict_title.config(
                text="UNRECOGNIZED PERSON",
                bg="#9a3412",
                fg="#ffedd5"
            )
            self.verdict_subtitle.config(
                text=f"Face detected (confidence: {confidence}%), but does not match any registered student.",
                bg="#9a3412",
                fg="#fed7aa"
            )
            for key in self.person_fields:
                self.person_fields[key].config(text="Unknown / Unregistered")

    def render_image_on_canvas(self):
        if not self.analysis_result:
            return

        img_to_render = (
            self.analysis_result["annotated_image"]
            if self.show_annotations
            else self.analysis_result["original_image"]
        )

        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()
        if canvas_w < 50 or canvas_h < 50:
            return

        h, w = img_to_render.shape[:2]
        scale = min(canvas_w / w, canvas_h / h)
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))

        resized = cv2.resize(img_to_render, (new_w, new_h), interpolation=cv2.INTER_AREA)
        rgb_img = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_img)

        self.photo_reference = ImageTk.PhotoImage(pil_img)
        self.canvas.delete("all")
        x_center = canvas_w // 2
        y_center = canvas_h // 2
        self.canvas.create_image(x_center, y_center, image=self.photo_reference, anchor="center")

    def _log_analysis_history(self):
        if not self.analysis_result:
            return
        faces = self.analysis_result.get("faces", [])
        source_name = os.path.basename(self.current_image_path) if self.current_image_path else "Capture"

        if not faces:
            self.db.log_recognition(
                image_source=source_name,
                student_id=None,
                name="No Face",
                roll="-",
                department="-",
                confidence=0.0,
                status="No Face Detected",
                faces_count=0
            )
        else:
            for face in faces:
                pred_id = face.get("predicted_id")
                is_rec = face.get("is_recognized", False)
                conf = face.get("confidence", 0)
                student = self.db.get_student_by_id(pred_id) if pred_id else None

                name = student.get("Name", "Unknown") if student else "Unknown"
                roll = student.get("Roll", "-") if student else "-"
                dep = student.get("Dep", "-") if student else "-"
                status = "Recognized" if is_rec else "Unknown"

                self.db.log_recognition(
                    image_source=source_name,
                    student_id=pred_id,
                    name=name,
                    roll=roll,
                    department=dep,
                    confidence=float(conf),
                    status=status,
                    faces_count=len(faces)
                )

        self.load_history_table()

    def load_history_table(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        history_rows = self.db.get_recognition_history(limit=50)
        for row in history_rows:
            # (id, timestamp, image_source, student_id, name, roll, department, confidence, status, faces_count, notes)
            hid = row[0]
            ts = row[1]
            src = row[2]
            sid = row[3]
            name = row[4]
            roll = row[5]
            conf = f"{row[7]:.1f}%" if row[7] is not None else "-"
            status = row[8]
            id_roll = f"{sid or '-'}/{roll or '-'}"

            self.history_tree.insert("", END, values=(hid, ts, name, id_roll, conf, status, src))

    # ---------------- Export & Batch Processing ----------------

    def export_report(self):
        if not self.analysis_result:
            messagebox.showinfo("Export", "No image analyzed yet to export.")
            return

        meta = get_image_metadata(self.current_image_path) if self.current_image_path else {}
        faces = self.analysis_result.get("faces", [])

        report_lines = [
            "================================================================",
            "           AI IMAGE RECOGNITION & INSPECTION REPORT             ",
            "================================================================",
            f"Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"File Name:    {meta.get('filename', 'N/A')}",
            f"File Path:    {meta.get('filepath', 'N/A')}",
            f"Resolution:   {meta.get('resolution', 'N/A')} ({meta.get('megapixels', 'N/A')})",
            f"File Size:    {meta.get('filesize', 'N/A')}",
            f"Format:       {meta.get('format', 'N/A')}",
            f"Color Mode:   {meta.get('mode', 'N/A')}",
            f"Total Faces:  {len(faces)}",
            "----------------------------------------------------------------",
            "DETECTION & RECOGNITION RESULTS:",
            "----------------------------------------------------------------"
        ]

        for i, face in enumerate(faces):
            pred_id = face.get("predicted_id")
            conf = face.get("confidence", 0)
            bbox = face.get("bbox", (0, 0, 0, 0))
            is_rec = face.get("is_recognized", False)
            student = self.db.get_student_by_id(pred_id) if pred_id else None

            report_lines.append(f"\nFace #{i+1}:")
            report_lines.append(f"  - Position (Bounding Box): X={bbox[0]}, Y={bbox[1]}, W={bbox[2]}, H={bbox[3]}")
            report_lines.append(f"  - Match Confidence:        {conf}%")
            report_lines.append(f"  - Recognition Status:      {'VERIFIED' if is_rec else 'UNRECOGNIZED'}")

            if student:
                report_lines.append(f"  - Name:                    {student.get('Name')}")
                report_lines.append(f"  - Student ID:              {student.get('Student_id')}")
                report_lines.append(f"  - Roll Number:             {student.get('Roll')}")
                report_lines.append(f"  - Department:              {student.get('Dep')}")
                report_lines.append(f"  - Course & Year:           {student.get('course')} ({student.get('Year')})")
                report_lines.append(f"  - Division & Semester:     Div {student.get('Division')}, Sem {student.get('Semester')}")
                report_lines.append(f"  - Email & Phone:           {student.get('Email')} | {student.get('Phone')}")
                report_lines.append(f"  - Address:                 {student.get('Address')}")
                report_lines.append(f"  - Mentor/Teacher:          {student.get('Teacher')}")
            else:
                report_lines.append("  - Profile Details:         No registered matching student found.")

        report_lines.append("\n======================= END OF REPORT ==========================\n")
        report_text = "\n".join(report_lines)

        save_path = filedialog.asksaveasfilename(
            title="Save Recognition Report",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if save_path:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(report_text)
            messagebox.showinfo("Export Saved", f"Report saved successfully to:\n{save_path}")

    def open_batch_dialog(self):
        """Allows selecting a folder to batch process images."""
        folder = filedialog.askdirectory(title="Select Folder of Images for Batch Recognition")
        if not folder:
            return

        extensions = ("*.jpg", "*.jpeg", "*.png", "*.webp", "*.bmp")
        image_files = []
        for ext in extensions:
            image_files.extend(glob.glob(os.path.join(folder, ext)))

        if not image_files:
            messagebox.showinfo("Batch Recognition", f"No supported image files found in:\n{folder}")
            return

        # Show batch progress window
        batch_win = Toplevel(self.root)
        batch_win.title("Batch Recognition Processing")
        batch_win.geometry("600x400")
        batch_win.configure(bg="#0d1b2a")

        Label(
            batch_win,
            text=f"Batch Processing {len(image_files)} Images...",
            font=("Helvetica", 14, "bold"),
            bg="#0d1b2a",
            fg="#e0e1dd"
        ).pack(pady=15)

        progress = ttk.Progressbar(batch_win, orient=HORIZONTAL, length=500, mode='determinate')
        progress.pack(pady=10)

        log_box = Text(batch_win, bg="#1b263b", fg="#e0e1dd", font=("Courier", 9), height=12)
        log_box.pack(fill=BOTH, expand=True, padx=15, pady=10)

        batch_win.update()

        recognized_count = 0
        unknown_count = 0

        for i, img_path in enumerate(image_files):
            filename = os.path.basename(img_path)
            res = self.engine.analyze_image(img_path, confidence_threshold=65)
            faces = res.get("faces", [])

            rec_names = []
            for face in faces:
                pid = face.get("predicted_id")
                if pid:
                    st = self.db.get_student_by_id(pid)
                    if st:
                        rec_names.append(f"{st.get('Name')}({face.get('confidence')}%)")
                        recognized_count += 1
                    else:
                        rec_names.append(f"ID:{pid}")
                        recognized_count += 1
                else:
                    rec_names.append("Unknown")
                    unknown_count += 1

            faces_summary = ", ".join(rec_names) if rec_names else "No Face"
            log_box.insert(END, f"[{i+1}/{len(image_files)}] {filename}: {faces_summary}\n")
            log_box.see(END)
            progress['value'] = ((i + 1) / len(image_files)) * 100
            batch_win.update()

        log_box.insert(
            END,
            f"\nFinished processing {len(image_files)} images!\n"
            f"Recognized: {recognized_count} faces, Unknown: {unknown_count} faces\n"
        )
        log_box.see(END)
        self.load_history_table()


def main():
    root = Tk()
    app = ImageRecognitionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
