"""
Utility helpers for Face & Image Recognition System
- Cross-platform file/folder opener
- Image metadata extraction
- Face detection and recognition helper routines
"""

import os
import sys
import subprocess
import cv2
import numpy as np
from PIL import Image
from datetime import datetime

def open_path(path):
    """Open a file or directory using the OS default program (cross-platform)."""
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)
        
    try:
        if sys.platform.startswith('darwin'):
            subprocess.run(['open', path], check=False)
        elif sys.platform.startswith('win'):
            os.startfile(path)
        else:
            # Linux / Unix
            subprocess.run(['xdg-open', path], check=False)
        return True
    except Exception as e:
        print(f"Failed to open path {path}: {e}")
        return False

def get_image_metadata(image_path):
    """
    Extract comprehensive metadata about an image file.
    Returns a dict with dimensions, size, format, color mode, etc.
    """
    if not os.path.exists(image_path):
        return None

    stat = os.stat(image_path)
    file_size_bytes = stat.st_size
    if file_size_bytes < 1024:
        size_str = f"{file_size_bytes} B"
    elif file_size_bytes < 1024 * 1024:
        size_str = f"{file_size_bytes / 1024:.1f} KB"
    else:
        size_str = f"{file_size_bytes / (1024 * 1024):.2f} MB"

    mod_time = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")

    try:
        with Image.open(image_path) as img:
            width, height = img.size
            format_name = img.format or os.path.splitext(image_path)[1].upper().replace(".", "")
            mode = img.mode
            mp = (width * height) / 1_000_000
    except Exception:
        # Fallback using OpenCV
        cv_img = cv2.imread(image_path)
        if cv_img is not None:
            height, width = cv_img.shape[:2]
            mode = "BGR" if len(cv_img.shape) == 3 else "Grayscale"
            format_name = os.path.splitext(image_path)[1].upper().replace(".", "")
            mp = (width * height) / 1_000_000
        else:
            return None

    return {
        "filename": os.path.basename(image_path),
        "filepath": os.path.abspath(image_path),
        "width": width,
        "height": height,
        "resolution": f"{width} × {height}",
        "megapixels": f"{mp:.2f} MP",
        "format": format_name,
        "mode": mode,
        "filesize": size_str,
        "size_bytes": file_size_bytes,
        "modified": mod_time
    }

class FaceRecognitionEngine:
    """Core Face Recognition Engine utilizing Haar Cascade + LBPH recognizer."""
    def __init__(self, classifier_path="classifier.xml", cascade_path="haarcascade_frontalface_default.xml"):
        self.classifier_path = classifier_path
        self.cascade_path = cascade_path
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        self.clf = None
        self.is_trained = False
        self.load_model()

    def load_model(self):
        """Loads the trained LBPH model if it exists."""
        if os.path.exists(self.classifier_path):
            try:
                self.clf = cv2.face.LBPHFaceRecognizer_create()
                self.clf.read(self.classifier_path)
                self.is_trained = True
                return True
            except Exception as e:
                print(f"Error loading classifier: {e}")
                self.is_trained = False
                return False
        return False

    def analyze_image(self, image_path_or_array, confidence_threshold=70):
        """
        Analyze an image (path or numpy array):
        - Detects all faces
        - Recognizes each face using the LBPH classifier
        - Returns a detailed analysis dictionary
        """
        if isinstance(image_path_or_array, str):
            img = cv2.imread(image_path_or_array)
            source_path = image_path_or_array
        else:
            img = image_path_or_array
            source_path = "Memory / Live Frame"

        if img is None:
            return {"success": False, "error": "Could not read image"}

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        detected_faces = []
        annotated_img = img.copy()

        # If no face is detected by Haar Cascade, test if the whole image itself is a cropped face!
        if len(faces) == 0:
            h, w = gray.shape
            # If aspect ratio is somewhat square or portrait, try whole image
            if self.is_trained and self.clf is not None:
                try:
                    face_resized = cv2.resize(gray, (450, 450))
                    pred_id, dist = self.clf.predict(face_resized)
                    match_pct = max(0, min(100, int(100 * (1 - dist / 300))))
                    if dist <= 120:  # Valid face match
                        faces = [(0, 0, w, h)]
                except Exception:
                    pass

        for (x, y, w, h) in faces:
            face_crop = gray[y:y+h, x:x+w]
            face_color_crop = img[y:y+h, x:x+w]

            pred_id = None
            distance = 999.0
            confidence = 0
            is_recognized = False

            if self.is_trained and self.clf is not None:
                try:
                    resized_face = cv2.resize(face_crop, (450, 450))
                    pred_id, distance = self.clf.predict(resized_face)
                    # Convert LBPH distance to match percentage
                    confidence = max(0, min(100, int(100 * (1 - distance / 300))))
                    if confidence >= confidence_threshold:
                        is_recognized = True
                except Exception as e:
                    print(f"Prediction error: {e}")

            # Draw annotations on image
            if is_recognized:
                box_color = (0, 200, 0) # Green
                label_text = f"ID:{pred_id} ({confidence}%)"
            else:
                box_color = (0, 69, 255) # Orange/Red
                label_text = f"Unknown ({confidence}%)"

            # Draw high-visibility rectangle and header banner
            cv2.rectangle(annotated_img, (x, y), (x+w, y+h), box_color, 2)
            cv2.rectangle(annotated_img, (x, max(0, y - 28)), (x + w, y), box_color, cv2.FILLED)
            cv2.putText(
                annotated_img,
                label_text,
                (x + 6, max(15, y - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2
            )

            detected_faces.append({
                "bbox": (int(x), int(y), int(w), int(h)),
                "predicted_id": pred_id if is_recognized else None,
                "raw_id": pred_id,
                "distance": round(float(distance), 2),
                "confidence": confidence,
                "is_recognized": is_recognized,
                "face_crop": face_color_crop
            })

        return {
            "success": True,
            "total_faces": len(detected_faces),
            "faces": detected_faces,
            "annotated_image": annotated_img,
            "original_image": img,
            "source": source_path
        }
