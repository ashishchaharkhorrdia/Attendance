"""
Object & Scene Recognition Studio
Supports Picture Analysis, Moving Video Playback, and Live Webcam Stream.
Identifies objects, classifies the place / scene, tells a detailed story about the image,
and speaks aloud which place it is using Text-to-Speech narration.
"""

import os
import sys
import cv2
import time
import threading
from PIL import Image, ImageTk
from datetime import datetime

from tkinter import (
    Tk, Toplevel, Frame, Label, LabelFrame, Button, Entry, Text, Checkbutton,
    Scrollbar, Canvas, ttk, filedialog, messagebox, StringVar, BooleanVar, IntVar,
    HORIZONTAL, VERTICAL, RIGHT, LEFT, BOTH, X, Y, TOP, BOTTOM, W, E, END, SOLID
)

from object_detector import ObjectSceneDetector, VoiceAnnouncer, COCO_CLASSES
from utils import get_image_metadata, open_path


class ObjectRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Object & Scene Recognition Studio")
        
        # Responsive geometry
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1420, int(screen_w * 0.96))
        win_h = min(870, int(screen_h * 0.92))
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.minsize(1050, 700)
        self.root.configure(bg="#0b132b")

        # Engine
        self.detector = ObjectSceneDetector()
        self.voice = VoiceAnnouncer.get_instance()

        # State
        self.current_source_type = "image"  # 'image', 'video', 'webcam'
        self.current_file_path = None
        self.current_result = None
        self.photo_reference = None
        
        # Video / Camera Stream State
        self.video_cap = None
        self.is_playing = False
        self.stream_thread = None
        self.auto_speak_scenes = BooleanVar(value=True)
        self.voice_muted = BooleanVar(value=False)
        self.last_announced_place = ""

        self._build_ui()

    def _build_ui(self):
        # ----------------- Top Header Bar -----------------
        header = Frame(self.root, bg="#1c2541", height=70)
        header.pack(fill=X, side=TOP)
        header.pack_propagate(False)

        title_box = Frame(header, bg="#1c2541")
        title_box.pack(side=LEFT, padx=20, pady=10)

        Label(
            title_box,
            text="AI OBJECT RECOGNITION & SCENE NARRATOR",
            font=("Helvetica", 19, "bold"),
            bg="#1c2541",
            fg="#6fffe9"
        ).pack(anchor=W)

        Label(
            title_box,
            text="Real-Time Object Detection • Place Classification • Moving Video • Voice Narration",
            font=("Helvetica", 10),
            bg="#1c2541",
            fg="#cbd5e1"
        ).pack(anchor=W)

        # Status & Audio Badges
        badge_box = Frame(header, bg="#1c2541")
        badge_box.pack(side=RIGHT, padx=20, pady=12)

        model_stat = "YOLOv8 ONNX: READY" if self.detector.is_loaded else "MODEL: NOT FOUND"
        stat_col = "#4ade80" if self.detector.is_loaded else "#f87171"
        Label(
            badge_box,
            text=f"● {model_stat}",
            font=("Helvetica", 10, "bold"),
            bg="#1c2541",
            fg=stat_col
        ).pack(anchor=E)

        # ----------------- Main Split Container -----------------
        main_container = Frame(self.root, bg="#0b132b")
        main_container.pack(fill=BOTH, expand=True, padx=15, pady=10)

        # LEFT COLUMN: Visualizer & Controls
        left_col = Frame(main_container, bg="#0b132b")
        left_col.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 10))

        # Mode Selection Toolbar
        toolbar = Frame(left_col, bg="#1c2541", bd=1, relief=SOLID)
        toolbar.pack(fill=X, pady=(0, 8))

        Button(
            toolbar,
            text="🖼️ Select Picture",
            command=self.select_picture_file,
            font=("Helvetica", 11, "bold"),
            bg="#3a86ff",
            fg="white",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        ).pack(side=LEFT, padx=6, pady=6)

        Button(
            toolbar,
            text="🎬 Open Moving Video",
            command=self.select_video_file,
            font=("Helvetica", 11, "bold"),
            bg="#8338ec",
            fg="white",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        ).pack(side=LEFT, padx=4, pady=6)

        Button(
            toolbar,
            text="📹 Live Webcam",
            command=self.start_webcam_stream,
            font=("Helvetica", 11, "bold"),
            bg="#06d6a0",
            fg="black",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        ).pack(side=LEFT, padx=4, pady=6)

        Button(
            toolbar,
            text="🧪 Quick Sample",
            command=self.load_sample,
            font=("Helvetica", 10, "bold"),
            bg="#ffb703",
            fg="black",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2"
        ).pack(side=LEFT, padx=4, pady=6)

        # Audio mute toggle
        Checkbutton(
            toolbar,
            text="Auto-Speak Places",
            variable=self.auto_speak_scenes,
            font=("Helvetica", 10),
            bg="#1c2541",
            fg="#e0e1dd",
            selectcolor="#0b132b",
            activebackground="#1c2541",
            activeforeground="#6fffe9"
        ).pack(side=RIGHT, padx=10, pady=6)

        # Video Canvas Frame
        canvas_card = LabelFrame(
            left_col,
            text=" Visual Feed & Object Tracking ",
            font=("Helvetica", 11, "bold"),
            bg="#1c2541",
            fg="#e0e1dd",
            bd=1,
            relief=SOLID
        )
        canvas_card.pack(fill=BOTH, expand=True)

        self.canvas = Canvas(canvas_card, bg="#050a14", highlightthickness=0)
        self.canvas.pack(fill=BOTH, expand=True, padx=6, pady=6)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        # Video Playback Controls Bar
        self.playback_bar = Frame(left_col, bg="#1c2541", height=42)
        self.playback_bar.pack(fill=X, pady=(6, 0))

        self.btn_play_pause = Button(
            self.playback_bar,
            text="▶ Play",
            command=self.toggle_play_pause,
            font=("Helvetica", 10, "bold"),
            bg="#3a86ff",
            fg="white",
            relief="flat",
            padx=10,
            pady=2,
            cursor="hand2",
            state="disabled"
        )
        self.btn_play_pause.pack(side=LEFT, padx=6, pady=4)

        self.btn_stop = Button(
            self.playback_bar,
            text="⏹ Stop",
            command=self.stop_stream,
            font=("Helvetica", 10, "bold"),
            bg="#ef233c",
            fg="white",
            relief="flat",
            padx=10,
            pady=2,
            cursor="hand2",
            state="disabled"
        )
        self.btn_stop.pack(side=LEFT, padx=4, pady=4)

        self.stream_lbl = Label(
            self.playback_bar,
            text="Mode: Idle (Select a picture, video, or webcam)",
            font=("Helvetica", 10),
            bg="#1c2541",
            fg="#94a3b8"
        )
        self.stream_lbl.pack(side=LEFT, padx=15, pady=4)

        # RIGHT COLUMN: Place Information & Scene Breakdown
        right_col = Frame(main_container, bg="#0b132b", width=520)
        right_col.pack(side=RIGHT, fill=BOTH, expand=False, padx=(10, 0))

        # 1. Place Classification Card (Highlighted!)
        self.place_card = LabelFrame(
            right_col,
            text="  📍 Place & Scene Identification  ",
            font=("Helvetica", 12, "bold"),
            bg="#1c2541",
            fg="#38bdf8",
            bd=2,
            relief=SOLID
        )
        self.place_card.pack(fill=X, pady=(0, 10))

        self.lbl_place_name = Label(
            self.place_card,
            text="AWAITING INPUT...",
            font=("Helvetica", 16, "bold"),
            bg="#1c2541",
            fg="#f8fafc"
        )
        self.lbl_place_name.pack(anchor=W, padx=15, pady=(10, 2))

        self.lbl_place_category = Label(
            self.place_card,
            text="Category: None  |  Confidence: 0%",
            font=("Helvetica", 10, "italic"),
            bg="#1c2541",
            fg="#94a3b8"
        )
        self.lbl_place_category.pack(anchor=W, padx=15, pady=(0, 8))

        # Voice Speech Button
        btn_speak = Button(
            self.place_card,
            text="🔊 Speak Place & Description",
            command=self.manual_speak_place,
            font=("Helvetica", 11, "bold"),
            bg="#06d6a0",
            fg="black",
            relief="flat",
            padx=15,
            pady=6,
            cursor="hand2"
        )
        btn_speak.pack(fill=X, padx=15, pady=(0, 12))

        # 2. Scene Description & Story Box
        desc_card = LabelFrame(
            right_col,
            text="  📝 Scene Understanding & Story  ",
            font=("Helvetica", 11, "bold"),
            bg="#1c2541",
            fg="#a78bfa",
            bd=1,
            relief=SOLID
        )
        desc_card.pack(fill=X, pady=(0, 10))

        self.txt_description = Text(
            desc_card,
            bg="#0f172a",
            fg="#e2e8f0",
            font=("Helvetica", 10),
            height=4,
            wrap="word",
            relief="flat",
            bd=5
        )
        self.txt_description.pack(fill=BOTH, padx=10, pady=8)
        self.txt_description.insert(END, "Provide an image or start video to analyze scene details.")
        self.txt_description.config(state="disabled")

        # 3. Detected Objects Table
        obj_card = LabelFrame(
            right_col,
            text="  🔍 Detected Objects Breakdown  ",
            font=("Helvetica", 11, "bold"),
            bg="#1c2541",
            fg="#4ade80",
            bd=1,
            relief=SOLID
        )
        obj_card.pack(fill=BOTH, expand=True)

        tree_frame = Frame(obj_card, bg="#1c2541")
        tree_frame.pack(fill=BOTH, expand=True, padx=8, pady=8)

        scroll_y = Scrollbar(tree_frame, orient=VERTICAL)
        cols = ("object", "count", "confidence")
        self.obj_tree = ttk.Treeview(
            tree_frame,
            columns=cols,
            show="headings",
            yscrollcommand=scroll_y.set,
            height=8
        )
        scroll_y.config(command=self.obj_tree.yview)
        scroll_y.pack(side=RIGHT, fill=Y)
        self.obj_tree.pack(fill=BOTH, expand=True)

        self.obj_tree.heading("object", text="Object Name")
        self.obj_tree.heading("count", text="Count")
        self.obj_tree.heading("confidence", text="Avg Confidence")

        self.obj_tree.column("object", width=160)
        self.obj_tree.column("count", width=70, anchor="center")
        self.obj_tree.column("confidence", width=110, anchor="center")

        # Bottom Bar
        bottom_bar = Frame(self.root, bg="#1c2541", height=45)
        bottom_bar.pack(fill=X, side=BOTTOM)
        bottom_bar.pack_propagate(False)

        self.status_lbl = Label(
            bottom_bar,
            text="Ready. Select a picture, open a moving video file, or start the live camera.",
            font=("Helvetica", 10),
            bg="#1c2541",
            fg="#94a3b8"
        )
        self.status_lbl.pack(side=LEFT, padx=20)

        Button(
            bottom_bar,
            text="📥 Export Scene Report",
            command=self.export_scene_report,
            font=("Helvetica", 10, "bold"),
            bg="#3a86ff",
            fg="white",
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2"
        ).pack(side=RIGHT, padx=12)

        Button(
            bottom_bar,
            text="Close Studio",
            command=self._on_close,
            font=("Helvetica", 10),
            bg="#475569",
            fg="white",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        ).pack(side=RIGHT, padx=6)

    def _show_placeholder(self):
        self.canvas.delete("all")
        w = max(400, self.canvas.winfo_width())
        h = max(300, self.canvas.winfo_height())
        self.canvas.create_text(
            w // 2, h // 2 - 20,
            text="🎥 Video / Picture Feed",
            font=("Helvetica", 16, "bold"),
            fill="#475569"
        )
        self.canvas.create_text(
            w // 2, h // 2 + 15,
            text="Click 'Select Picture', 'Open Moving Video', or 'Live Webcam' above.",
            font=("Helvetica", 11),
            fill="#64748b"
        )

    def _on_canvas_resize(self, event):
        if self.current_result and "annotated_frame" in self.current_result:
            self._render_frame(self.current_result["annotated_frame"])
        elif not self.is_playing:
            self._show_placeholder()

    # ---------------- Picture Mode ----------------

    def select_picture_file(self):
        self.stop_stream()
        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.webp *.bmp *.tif"),
            ("All files", "*.*")
        ]
        chosen = filedialog.askopenfilename(
            title="Select Picture to Identify Objects & Place",
            initialdir=os.getcwd(),
            filetypes=filetypes
        )
        if chosen:
            self.analyze_single_image(chosen)

    def load_sample(self):
        self.stop_stream()
        candidates = [
            "images/h.jpg", "images/student.png", "images/exit.jpg", "demo_moving_video.mp4"
        ]
        existing = [c for c in candidates if os.path.exists(c)]
        if not existing:
            messagebox.showinfo("Quick Sample", "No sample files found in workspace.")
            return

        import random
        chosen = random.choice(existing)
        if chosen.endswith(".mp4"):
            self.load_video_stream(chosen)
        else:
            self.analyze_single_image(chosen)

    def analyze_single_image(self, image_path):
        self.current_source_type = "image"
        self.current_file_path = image_path
        self.stream_lbl.config(text=f"Mode: Picture Analysis ({os.path.basename(image_path)})")
        self.btn_play_pause.config(state="disabled")
        self.btn_stop.config(state="disabled")

        frame = cv2.imread(image_path)
        if frame is None:
            messagebox.showerror("Error", f"Failed to load image: {image_path}")
            return

        self.current_result = self.detector.detect_and_infer(frame)
        self._update_ui_with_results(self.current_result)

        # Speak place if auto-speak enabled
        if self.auto_speak_scenes.get():
            narration = self.current_result["narration_text"]
            self.voice.speak(narration)

    # ---------------- Moving Video File & Webcam ----------------

    def select_video_file(self):
        self.stop_stream()
        filetypes = [
            ("Video files", "*.mp4 *.avi *.mov *.mkv *.webm"),
            ("All files", "*.*")
        ]
        chosen = filedialog.askopenfilename(
            title="Select Moving Video File",
            initialdir=os.getcwd(),
            filetypes=filetypes
        )
        if chosen:
            self.load_video_stream(chosen)

    def start_webcam_stream(self):
        self.stop_stream()
        self.load_video_stream(0)

    def load_video_stream(self, source):
        self.stop_stream()
        self.video_cap = cv2.VideoCapture(source)
        if not self.video_cap.isOpened():
            src_str = "Webcam" if source == 0 else os.path.basename(str(source))
            messagebox.showerror("Error", f"Could not open video source: {src_str}")
            return

        self.current_source_type = "webcam" if source == 0 else "video"
        self.current_file_path = str(source)
        self.is_playing = True

        src_title = "Live Camera" if source == 0 else f"Video: {os.path.basename(str(source))}"
        self.stream_lbl.config(text=f"Mode: {src_title} (Streaming)")
        self.btn_play_pause.config(state="normal", text="⏸ Pause")
        self.btn_stop.config(state="normal")

        # Launch streaming loop in separate thread
        self.stream_thread = threading.Thread(target=self._stream_loop, daemon=True)
        self.stream_thread.start()

    def _stream_loop(self):
        frame_interval = 0.033 # ~30 FPS
        while self.is_playing and self.video_cap is not None:
            t_start = time.time()
            ret, frame = self.video_cap.read()
            if not ret or frame is None:
                # If video file reached end, loop it
                if self.current_source_type == "video":
                    self.video_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    break

            # Analyze frame with YOLOv8
            result = self.detector.detect_and_infer(frame, conf_threshold=0.35)
            self.current_result = result

            # Schedule UI update on main thread
            self.root.after(0, lambda r=result: self._update_ui_with_results(r))

            # Auto-speak if place changed
            place_name = result["place"]["name"]
            if self.auto_speak_scenes.get() and place_name != "Undetermined Space":
                if place_name != self.last_announced_place:
                    self.last_announced_place = place_name
                    self.voice.speak(f"Now in: {place_name}. {result['narration_text']}", cooldown=6.0)

            elapsed = time.time() - t_start
            sleep_time = max(0.005, frame_interval - elapsed)
            time.sleep(sleep_time)

    def toggle_play_pause(self):
        if not self.video_cap:
            return
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.btn_play_pause.config(text="⏸ Pause")
            self.stream_thread = threading.Thread(target=self._stream_loop, daemon=True)
            self.stream_thread.start()
        else:
            self.btn_play_pause.config(text="▶ Play")

    def stop_stream(self):
        self.is_playing = False
        if self.video_cap is not None:
            try:
                self.video_cap.release()
            except Exception:
                pass
            self.video_cap = None
        self.btn_play_pause.config(state="disabled", text="▶ Play")
        self.btn_stop.config(state="disabled")
        self.stream_lbl.config(text="Mode: Stopped / Idle")

    # ---------------- UI Updating & Rendering ----------------

    def _update_ui_with_results(self, result):
        if not result or not result.get("success"):
            return

        place = result.get("place", {})
        counts = result.get("counts", {})
        objects = result.get("objects", [])

        # Update Place Card
        self.lbl_place_name.config(text=f"📍 {place.get('name', 'Unknown')}")
        self.lbl_place_category.config(
            text=f"Category: {place.get('category', 'General')}  |  Confidence: {place.get('confidence', 0)}%"
        )

        # Update Description Box
        self.txt_description.config(state="normal")
        self.txt_description.delete("1.0", END)
        self.txt_description.insert(END, result.get("narration_text", ""))
        self.txt_description.config(state="disabled")

        # Update Objects Treeview
        for item in self.obj_tree.get_children():
            self.obj_tree.delete(item)

        # Calculate average confidence per object class
        class_confs = {}
        for obj in objects:
            name = obj["name"]
            class_confs.setdefault(name, []).append(obj["confidence"])

        for name, count in sorted(counts.items(), key=lambda x: x[1], reverse=True):
            avg_conf = sum(class_confs[name]) / len(class_confs[name])
            self.obj_tree.insert("", END, values=(name.capitalize(), count, f"{avg_conf:.1f}%"))

        # Render visual frame
        self._render_frame(result["annotated_frame"])

    def _render_frame(self, frame):
        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()
        if canvas_w < 50 or canvas_h < 50:
            return

        h, w = frame.shape[:2]
        scale = min(canvas_w / w, canvas_h / h)
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))

        resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
        rgb_frame = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_frame)

        self.photo_reference = ImageTk.PhotoImage(pil_img)
        self.canvas.delete("all")
        x_center = canvas_w // 2
        y_center = canvas_h // 2
        self.canvas.create_image(x_center, y_center, image=self.photo_reference, anchor="center")

    def manual_speak_place(self):
        if not self.current_result:
            messagebox.showinfo("Voice Narration", "No image or video analyzed yet.")
            return
        narration = self.current_result.get("narration_text", "")
        self.voice.speak(narration, cooldown=1.0)

    def export_scene_report(self):
        if not self.current_result:
            messagebox.showinfo("Export", "No detection results available to export.")
            return

        place = self.current_result.get("place", {})
        counts = self.current_result.get("counts", {})
        objects = self.current_result.get("objects", [])

        report = [
            "================================================================",
            "        AI OBJECT RECOGNITION & SCENE ANALYSIS REPORT           ",
            "================================================================",
            f"Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Source:       {self.current_result.get('source', 'N/A')}",
            "----------------------------------------------------------------",
            "PLACE & SCENE CLASSIFICATION:",
            "----------------------------------------------------------------",
            f"Identified Place: {place.get('name')}",
            f"Category:         {place.get('category')}",
            f"Match Confidence: {place.get('confidence')}%",
            f"Description:      {place.get('description')}",
            f"Narration:        {self.current_result.get('narration_text')}",
            "----------------------------------------------------------------",
            f"DETECTED OBJECTS (Total: {len(objects)}):",
            "----------------------------------------------------------------"
        ]

        for name, count in counts.items():
            report.append(f"  • {name.capitalize()}: {count} instance(s)")

        report.append("\nDetailed Bounding Boxes:")
        for i, obj in enumerate(objects):
            b = obj["bbox"]
            report.append(f"  [{i+1}] {obj['name']}: {obj['confidence']}% at X={b[0]}, Y={b[1]}, W={b[2]}, H={b[3]}")

        report.append("\n======================= END OF REPORT ==========================\n")

        save_path = filedialog.asksaveasfilename(
            title="Save Scene Report",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if save_path:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write("\n".join(report))
            messagebox.showinfo("Export Saved", f"Scene report saved successfully to:\n{save_path}")

    def _on_close(self):
        self.stop_stream()
        self.root.destroy()


def main():
    root = Tk()
    app = ObjectRecognitionApp(root)
    root.protocol("WM_DELETE_WINDOW", app._on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
