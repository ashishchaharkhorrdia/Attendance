# AI Object & Face Recognition Intelligence Suite

An upgraded Computer Vision Suite featuring **Real-Time Object Detection**, **Place / Scene Identification**, **Voice Audio Narration**, **Moving Video Support**, and **Biometric Facial Attendance**.

---

## 🌟 New Features: Object & Place Recognition with Voice & Moving Video

### 1. 🎯 Object Detection & Scene Understanding
- **File**: [`object_detector.py`](file:///home/ashish/Attendence/object_detector.py) & [`object_recognition.py`](file:///home/ashish/Attendence/object_recognition.py)
- **Deep Learning Model**: Utilizes **YOLOv8** (ONNX) running high-speed inference on CPU via OpenCV DNN.
- **80 Object Classes**: Detects everyday objects including persons, cars, chairs, laptops, cell phones, books, backpacks, vehicles, dining tables, couches, and appliances with high-contrast color-coded bounding boxes.

### 2. 📍 Scene & Place Identification
- **Automatic Place Inference**: Evaluates detected objects and environmental contexts to classify the location:
  - **Office / Computer Workstation** (laptop, keyboard, mouse, chair, monitor)
  - **Computer Laboratory** (multiple computing setups, desks, chairs)
  - **Classroom / Lecture Hall** (backpack, books, student chairs)
  - **Library / Study Area** (books, quiet reading tables)
  - **Living Room / Lounge** (sofa, television, remote, indoor plants)
  - **Bedroom** (bed, clock, nightstand)
  - **Kitchen / Dining Hall** (dining tables, food items, appliances)
  - **Street / Roadway** (cars, buses, trucks, traffic lights, pedestrians)
  - **Park / Garden** (benches, trees, green open spaces)

### 3. 🔊 Text-To-Speech (TTS) Voice Narration
- Automatically narrates what place was detected and describes the scene aloud:
  > *"Place identified: Office / Workstation. I detected 1 laptop and 1 person. An indoor office workstation equipped with computing devices and peripherals."*
- Features an **"Auto-Speak Places"** toggle for automatic narration when the scene changes, plus a manual **"🔊 Speak Place & Description"** button.

### 4. 🎥 Moving Video & Live Camera Support
- **Moving Video Files**: Open any video file (`.mp4`, `.avi`, `.mov`, `.mkv`). Play, pause, or seek while objects and places are tracked across moving frames. A sample clip (`demo_moving_video.mp4`) is included.
- **Live Webcam Mode**: Pan and move your camera around the room in real-time. The system detects changing objects, updates the place banner, and speaks out the location as you move!
- **Single Picture Mode**: Browse any picture from disk to get an instant breakdown of objects, location, and voice narration.

---

## 🚀 How to Run

### 1. Open the Central Dashboard
```bash
./run.sh
# or
python3 main.py
```

### 2. Launch Object & Scene Recognizer Directly
```bash
python3 object_recognition.py
```

### 3. Launch Face & Image Inspection Studio
```bash
python3 image_recognition.py
```
