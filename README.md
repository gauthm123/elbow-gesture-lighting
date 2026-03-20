# 💡 Elbow Gesture Activated Lighting System

> A real-time computer vision system that detects elbow joint angles via webcam and controls RGB LEDs through an Arduino Nano — built as a BCA final year project at Nilgiri College of Arts and Science (Autonomous), March 2024.

---

## 🎯 How It Works

The system uses **MediaPipe** + **OpenCV** to detect body pose landmarks in real time. It calculates the angle at the elbow joint (shoulder → elbow → wrist) and maps it to one of three LED colors:

| Elbow Angle       | LED Color  |
|-------------------|------------|
| < 100° (Low)      | 🟢 Green   |
| 100° – 160° (Mid) | 🔵 Blue    |
| > 160° (High)     | 🔴 Red     |

The angle is sent via **Serial communication** to an **Arduino Nano**, which drives the corresponding LED.

---

## 🗂️ Project Structure

```
elbow_gesture_project/
│
├── elbowled.py          # Main script — runs pose detection & LED control
├── PoseModule.py        # Custom pose detection class (MediaPipe wrapper)
├── SerialModule.py      # Serial communication handler for Arduino
├── requirements.txt     # Python dependencies
│
└── ElbowLED/
    └── ElbowLED.ino     # Arduino Nano sketch
```

---

## 🛠️ Hardware Requirements

| Component        | Qty |
|------------------|-----|
| Arduino Nano     | 1   |
| Red LED          | 1   |
| Green LED        | 1   |
| Blue LED         | 1   |
| 220Ω Resistors   | 3   |
| USB Cable (Mini) | 1   |
| Webcam           | 1   |
| Jumper Wires     | –   |

### Wiring

```
Red LED   → Arduino Pin 11 → 220Ω resistor → GND
Green LED → Arduino Pin 12 → 220Ω resistor → GND
Blue LED  → Arduino Pin 13 → 220Ω resistor → GND
```

---

## 💻 Software Requirements

- Python 3.8 – 3.11
- Arduino IDE

---

## 🚀 Setup & Run

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/elbow-gesture-lighting.git
cd elbow-gesture-lighting
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Upload Arduino code

- Open `ElbowLED/ElbowLED.ino` in Arduino IDE
- Select **Board**: Arduino Nano
- Select the correct **COM port**
- Click **Upload**

### 4. Configure and run

Open `elbowled.py` and set:

```python
USE_ARDUINO = True        # Set True if Arduino is connected
ARDUINO_PORT = 'COM5'    # Change to your Arduino's port
USE_WEBCAM = True         # True for webcam, False for video file
```

Then run:

```bash
python elbowled.py
```

### 5. Demo mode (no Arduino needed)

Just set `USE_ARDUINO = False` in `elbowled.py` — the system will show the angle detection and LED color feedback on screen only.

---

## 📸 Screenshots

| Angle Detection | Blue LED (Medium) | Red LED (High) |
|---|---|---|
| OpenCV + MediaPipe pose overlay | Arduino circuit glowing blue | Arduino circuit glowing red |

---

## 🔧 Key Libraries

| Library      | Purpose                                  |
|--------------|------------------------------------------|
| OpenCV       | Video capture and image processing       |
| MediaPipe    | Real-time human pose estimation          |
| NumPy        | Angle interpolation and math             |
| PySerial     | Serial communication with Arduino        |

---

## 🔮 Future Enhancements

- Add IMU sensors for 3D angle detection
- Wireless communication (Bluetooth / Wi-Fi)
- Support for both arms simultaneously
- Mobile app integration
- Use in physical therapy / rehabilitation

---

## 👤 Author

**Gautham Ragunath**  
Register No: 2122J0922  
Bachelor of Computer Applications  
Nilgiri College of Arts and Science (Autonomous), Thaloor  
March 2024

**Guide:** Mr. Michael Raj S, MCA., M.Phil., (Ph.D.,)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
