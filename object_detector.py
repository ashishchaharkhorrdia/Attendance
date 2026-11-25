"""
Object Detection, Scene Classification & Voice Narration Engine
Utilizes YOLOv8 (ONNX) via OpenCV DNN for real-time 80-class object detection,
contextual scene/place recognition, and text-to-speech audio announcements.
"""

import os
import sys
import cv2
import numpy as np
import subprocess
import shutil
import threading
import time

COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat", "traffic light",
    "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove", "skateboard", "surfboard",
    "tennis racket", "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
    "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse", "remote", "keyboard", "cell phone",
    "microwave", "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors", "teddy bear",
    "hair drier", "toothbrush"
]

# Distinct colors for object categories
np.random.seed(42)
CLASS_COLORS = [tuple(int(c) for c in np.random.randint(50, 255, size=3)) for _ in range(len(COCO_CLASSES))]

# Contextual Place Rules
PLACE_RULES = [
    {
        "place": "Office / Workstation",
        "category": "Indoor Workspace",
        "required_any": ["laptop", "keyboard", "mouse", "tv"],
        "bonus": ["chair", "cell phone", "book", "cup", "person"],
        "description": "An indoor office workstation equipped with computing devices and peripherals."
    },
    {
        "place": "Computer Laboratory",
        "category": "Educational / Technical",
        "required_all": ["chair"],
        "required_any": ["laptop", "tv", "keyboard"],
        "bonus": ["mouse", "person", "backpack"],
        "min_objects": 3,
        "description": "A computer lab or study hall equipped with multiple computing setups."
    },
    {
        "place": "Classroom / Lecture Hall",
        "category": "Educational",
        "required_any": ["backpack", "book"],
        "bonus": ["person", "chair", "laptop", "clock"],
        "description": "An academic classroom or study space with learning materials."
    },
    {
        "place": "Library / Study Lounge",
        "category": "Educational / Quiet Space",
        "required_any": ["book"],
        "bonus": ["chair", "backpack", "clock", "laptop"],
        "description": "A quiet library or reading area surrounded by books and study materials."
    },
    {
        "place": "Living Room / Lounge",
        "category": "Residential Interior",
        "required_any": ["couch", "tv", "potted plant", "vase"],
        "bonus": ["remote", "chair", "clock"],
        "description": "A residential living room or lounge designed for comfort and entertainment."
    },
    {
        "place": "Bedroom",
        "category": "Residential Interior",
        "required_any": ["bed"],
        "bonus": ["clock", "teddy bear", "chair", "cell phone"],
        "description": "A bedroom or personal resting area with bedding."
    },
    {
        "place": "Kitchen / Food Prep Area",
        "category": "Culinary / Indoor",
        "required_any": ["refrigerator", "microwave", "oven", "sink", "toaster"],
        "bonus": ["bottle", "bowl", "cup", "knife"],
        "description": "A kitchen or food preparation area with appliances and cookware."
    },
    {
        "place": "Dining Room / Cafeteria",
        "category": "Food & Dining",
        "required_any": ["dining table", "pizza", "sandwich", "hot dog", "donut", "cake"],
        "bonus": ["fork", "knife", "spoon", "bowl", "cup", "bottle", "chair"],
        "description": "A dining space or cafeteria set up for eating meals."
    },
    {
        "place": "Street / City Roadway",
        "category": "Outdoor Urban",
        "required_any": ["car", "bus", "truck", "traffic light", "stop sign", "motorcycle", "bicycle"],
        "bonus": ["person", "fire hydrant", "backpack"],
        "description": "An outdoor roadway or street with vehicular traffic."
    },
    {
        "place": "Parking Lot",
        "category": "Outdoor / Vehicular",
        "required_any": ["parking meter"],
        "bonus": ["car", "truck", "motorcycle"],
        "description": "A designated vehicle parking lot or garage."
    },
    {
        "place": "Park / Outdoor Garden",
        "category": "Nature / Outdoor",
        "required_any": ["bench", "frisbee", "kite", "bird", "dog", "horse", "sheep", "cow"],
        "bonus": ["potted plant", "sports ball", "person"],
        "description": "An open outdoor park, garden, or campus green space."
    },
    {
        "place": "Sports Field / Gym",
        "category": "Athletic / Recreation",
        "required_any": ["sports ball", "tennis racket", "baseball bat", "baseball glove", "skateboard", "surfboard", "skis", "snowboard"],
        "bonus": ["person", "bench", "bottle"],
        "description": "A sporting venue, gymnasium, or athletic field."
    },
    {
        "place": "Airport / Transit Station",
        "category": "Transportation",
        "required_any": ["airplane", "train", "suitcase"],
        "bonus": ["backpack", "handbag", "bus", "person"],
        "description": "A transportation hub, airport terminal, or train station."
    }
]


class VoiceAnnouncer:
    """Threaded, non-blocking text-to-speech speaker."""
    _instance = None

    def __init__(self):
        self.is_busy = False
        self.muted = False
        self.last_spoken_text = ""
        self.last_spoken_time = 0

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = VoiceAnnouncer()
        return cls._instance

    def speak(self, text, cooldown=4.0):
        """Speak text in background without freezing the application."""
        if self.muted or not text:
            return

        now = time.time()
        # Cooldown check for repeated phrases
        if text == self.last_spoken_text and (now - self.last_spoken_time) < cooldown:
            return

        self.last_spoken_text = text
        self.last_spoken_time = now

        threading.Thread(target=self._run_speech, args=(text,), daemon=True).start()

    def _run_speech(self, text):
        if self.is_busy:
            return
        self.is_busy = True
        try:
            # 1. Native Linux speech-dispatcher (plays cleanly via PipeWire/PulseAudio)
            if shutil.which("spd-say"):
                subprocess.run(["spd-say", "-r", "5", "-p", "0", text], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return

            # 2. Pyttsx3 fallback
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty('rate', 155)
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"TTS Speech error: {e}")
        finally:
            self.is_busy = False


class ObjectSceneDetector:
    """YOLOv8 based Object & Scene Intelligence Detector."""
    def __init__(self, model_path="yolov8n.onnx"):
        self.model_path = model_path
        self.net = None
        self.is_loaded = False
        self.voice = VoiceAnnouncer.get_instance()
        self.load_model()

    def load_model(self):
        if os.path.exists(self.model_path):
            try:
                self.net = cv2.dnn.readNet(self.model_path)
                # Try setting OpenCV to use optimized CPU threads
                self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
                self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
                self.is_loaded = True
                return True
            except Exception as e:
                print(f"Failed to load ONNX model {self.model_path}: {e}")
                self.is_loaded = False
                return False
        return False

    def detect_and_infer(self, frame_or_path, conf_threshold=0.35, nms_threshold=0.45):
        """
        Analyze an image or video frame:
        - Detects objects with bounding boxes and confidence
        - Classifies the place / scene
        - Synthesizes a natural language description
        """
        if isinstance(frame_or_path, str):
            frame = cv2.imread(frame_or_path)
            source_name = os.path.basename(frame_or_path)
        else:
            frame = frame_or_path
            source_name = "Video Stream"

        if frame is None or not self.is_loaded:
            return {
                "success": False,
                "error": "Frame is empty or model is not loaded",
                "objects": [],
                "place": {"name": "Unknown", "confidence": 0, "description": "Model not loaded."}
            }

        orig_h, orig_w = frame.shape[:2]

        # Preprocess blob for YOLOv8 (640x640, normalized RGB)
        blob = cv2.dnn.blobFromImage(frame, 1/255.0, (640, 640), swapRB=True, crop=False)
        self.net.setInput(blob)
        outputs = self.net.forward() # shape (1, 84, 8400)

        # Transpose to shape (8400, 84)
        predictions = outputs[0].T

        boxes = []
        confidences = []
        class_ids = []

        scale_x = orig_w / 640.0
        scale_y = orig_h / 640.0

        for row in predictions:
            scores = row[4:]
            max_score = float(np.max(scores))
            if max_score >= conf_threshold:
                class_id = int(np.argmax(scores))
                cx, cy, bw, bh = row[0], row[1], row[2], row[3]
                x = int((cx - bw / 2.0) * scale_x)
                y = int((cy - bh / 2.0) * scale_y)
                w = int(bw * scale_x)
                h = int(bh * scale_y)

                boxes.append([x, y, w, h])
                confidences.append(max_score)
                class_ids.append(class_id)

        indices = cv2.dnn.NMSBoxes(boxes, confidences, conf_threshold, nms_threshold)

        detected_objects = []
        counts = {}
        annotated_frame = frame.copy()

        if len(indices) > 0:
            for idx in indices:
                # Handle varying NMSBoxes return format across OpenCV versions
                i = idx[0] if isinstance(idx, (list, tuple, np.ndarray)) else idx
                cid = class_ids[i]
                c_name = COCO_CLASSES[cid]
                conf = confidences[i]
                bx, by, bw, bh = boxes[i]

                # Constrain bounding boxes to frame boundaries
                bx = max(0, bx)
                by = max(0, by)
                bw = min(orig_w - bx, bw)
                bh = min(orig_h - by, bh)

                color = CLASS_COLORS[cid % len(CLASS_COLORS)]
                counts[c_name] = counts.get(c_name, 0) + 1

                detected_objects.append({
                    "name": c_name,
                    "confidence": round(conf * 100, 1),
                    "bbox": (bx, by, bw, bh),
                    "color": color
                })

                # Draw high-contrast bounding box
                cv2.rectangle(annotated_frame, (bx, by), (bx + bw, by + bh), color, 2)

                # Draw label badge
                label = f"{c_name} {int(conf * 100)}%"
                (lw, lh), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
                cv2.rectangle(annotated_frame, (bx, max(0, by - lh - 8)), (bx + lw + 8, by), color, cv2.FILLED)
                cv2.putText(
                    annotated_frame,
                    label,
                    (bx + 4, max(lh + 2, by - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    2
                )

        # Place / Scene Classification Logic
        place_info = self._infer_place(counts, detected_objects)

        # Header Place Banner on Video Frame
        banner_text = f"PLACE: {place_info['name'].upper()} ({place_info['confidence']}%)"
        cv2.rectangle(annotated_frame, (0, 0), (orig_w, 42), (15, 23, 42), cv2.FILLED)
        cv2.putText(
            annotated_frame,
            banner_text,
            (15, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (56, 189, 248),
            2
        )

        objects_sub = f"Objects: {len(detected_objects)} | " + ", ".join([f"{k}:{v}" for k, v in list(counts.items())[:4]])
        cv2.putText(
            annotated_frame,
            objects_sub,
            (15, orig_h - 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (226, 232, 240),
            2
        )

        return {
            "success": True,
            "total_objects": len(detected_objects),
            "objects": detected_objects,
            "counts": counts,
            "place": place_info,
            "annotated_frame": annotated_frame,
            "original_frame": frame,
            "source": source_name,
            "narration_text": place_info["narration"]
        }

    def _infer_place(self, counts, detected_objects):
        """Infers the most probable place based on objects and environmental context."""
        present_set = set(counts.keys())
        best_match = None
        highest_score = 0

        for rule in PLACE_RULES:
            score = 0
            # Check required
            req_any = rule.get("required_any", [])
            req_all = rule.get("required_all", [])
            bonus = rule.get("bonus", [])

            any_hit = any(k in present_set for k in req_any) if req_any else True
            all_hit = all(k in present_set for k in req_all) if req_all else True

            if any_hit and all_hit:
                # Base match score
                score += 50
                # Match count for required items
                for k in req_any:
                    if k in counts:
                        score += 15 * min(counts[k], 3)
                # Bonus items
                for b in bonus:
                    if b in counts:
                        score += 10 * min(counts[b], 2)

                if score > highest_score:
                    highest_score = score
                    best_match = rule

        # Determine place result
        if best_match and highest_score >= 50:
            conf_pct = min(98, max(65, int(highest_score * 0.8)))
            place_name = best_match["place"]
            category = best_match["category"]
            description = best_match["description"]

            # Construct natural narration
            items_str = ", ".join([f"{v} {k}{'s' if v > 1 else ''}" for k, v in list(counts.items())[:3]])
            narration = f"Place identified: {place_name}. I detected {items_str}. {description}"
        elif len(detected_objects) > 0:
            place_name = "General Indoor / Active Scene"
            conf_pct = 50
            category = "Unspecified Space"
            items_str = ", ".join([f"{v} {k}" for k, v in list(counts.items())[:3]])
            description = f"Scene containing {items_str}."
            narration = f"Place detected: General area with {items_str}."
        else:
            place_name = "Undetermined Space"
            conf_pct = 20
            category = "Empty Scene"
            description = "No recognizable everyday objects were detected in the frame."
            narration = "The place could not be determined because no objects were detected."

        return {
            "name": place_name,
            "confidence": conf_pct,
            "category": category,
            "description": description,
            "narration": narration
        }


if __name__ == "__main__":
    detector = ObjectSceneDetector()
    print("Object & Scene Detector loaded:", detector.is_loaded)
    res = detector.detect_and_infer("images/h.jpg")
    print("Found objects:", res["counts"])
    print("Inferred Place:", res["place"])
    detector.voice.speak(res["narration_text"])
