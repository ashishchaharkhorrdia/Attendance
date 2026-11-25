"""
Automated Verification Suite for Face Recognition & Image Inspection System
Tests all components: DB, Model, Classifier, Image Recognition Engine, and GUI Imports.
"""

import os
import sys
import unittest
import cv2
import numpy as np

class TestFaceRecognitionSuite(unittest.TestCase):
    def test_01_db_manager(self):
        """Test SQLite database initialization and student queries."""
        from db_manager import get_db
        db = get_db()
        self.assertIsNotNone(db)

        students = db.get_all_students()
        self.assertGreaterEqual(len(students), 8, "Expected at least 8 seeded students in database")

        # Test lookup by ID
        s10 = db.get_student_by_id(10)
        self.assertIsNotNone(s10)
        self.assertEqual(s10.get("Name"), "Anuj")
        self.assertEqual(s10.get("Dep"), "Chemical")

        # Test search
        res = db.search_students("Name", "Ashish")
        self.assertGreaterEqual(len(res), 1)

    def test_02_xml_models_exist(self):
        """Verify XML cascade and classifier files exist and are valid."""
        self.assertTrue(os.path.exists("haarcascade_frontalface_default.xml"), "Haar cascade XML missing")
        self.assertTrue(os.path.exists("classifier.xml"), "classifier.xml missing")

        cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
        self.assertFalse(cascade.empty(), "Haar cascade failed to load")

        clf = cv2.face.LBPHFaceRecognizer_create()
        clf.read("classifier.xml")
        self.assertIsNotNone(clf, "LBPH face recognizer failed to load classifier.xml")

    def test_03_lbph_prediction(self):
        """Test face recognition prediction on sample dataset images."""
        from utils import FaceRecognitionEngine
        engine = FaceRecognitionEngine()
        self.assertTrue(engine.is_trained, "Engine should report trained status")

        test_img = "data/user.10.1.jpg"
        self.assertTrue(os.path.exists(test_img), f"Sample image {test_img} not found")

        result = engine.analyze_image(test_img)
        self.assertTrue(result["success"])
        self.assertGreaterEqual(result["total_faces"], 1)

        face = result["faces"][0]
        self.assertEqual(face["predicted_id"], 10, f"Expected user ID 10, got {face['predicted_id']}")
        self.assertGreater(face["confidence"], 75, f"Expected high confidence, got {face['confidence']}%")

    def test_04_metadata_extraction(self):
        """Test image metadata extraction utility."""
        from utils import get_image_metadata
        meta = get_image_metadata("data/user.10.1.jpg")
        self.assertIsNotNone(meta)
        self.assertEqual(meta["width"], 450)
        self.assertEqual(meta["height"], 450)
        self.assertIn("KB", meta["filesize"])

    def test_05_gui_imports(self):
        """Test that all GUI modules can be imported without syntax or dependency errors."""
        import main
        import image_recognition
        import student
        import face_recogniton
        import train
        import Attendence
        import login
        import Devloper
        import help
        import studentside
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
