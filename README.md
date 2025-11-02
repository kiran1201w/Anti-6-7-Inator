# 🔌 6-7 Gesture Controlled Relay (Mac + Windows)

This project uses **MediaPipe** on your computer to detect the 6-7 hand motion through your webcam, 
and sends a serial signal to the **Arduino**, which then controls a **relay** (or any connected device).

## 🧠 Overview
```
Camera → Python (MediaPipe) → Serial → Arduino → Relay → Device
```
Whenever the Python script detects rapid alternating up/down wrist movement (“6-7” gesture),
it sends `'G'` over serial to the Arduino.  
The Arduino listens for `'G'` and activates the relay for 3 seconds.

## 🖥 Requirements
### For your Computer
- Python 3.9–3.11
- Installed libraries:
  ```bash
  pip install opencv-python mediapipe pyserial
  ```
- A webcam
- Arduino connected via USB

### For the Arduino
- Arduino board (e.g., Mega, Uno)
- Relay module (5V)
- Jumper wires

## ⚙️ Wiring Diagram
| Relay Pin | Connects To |
|------------|-------------|
| VCC | 5V on Arduino |
| GND | GND on Arduino |
| IN | Digital pin 53 |

## 🧩 Step 1: Upload Arduino Code
Upload `gesture_relay.ino` to your Arduino using the Arduino IDE.

## 🐍 Step 2: Run the Python Script
Run `detector.py` on your computer.  
When you move your hand up and down (the “6-7” motion), 
you’ll see “Gesture triggered for hand 0” and the relay will activate.

## 🧰 Troubleshooting
| Issue | Fix |
|-------|-----|
| `SerialException: could not open port` | Check port name and permissions |
| No gesture detected | Adjust `MIN_MOVE` sensitivity or lighting |
| Relay not clicking | Verify wiring, test with `digitalWrite(53, HIGH)` |
| On Windows, `mediapipe` fails | Use Python ≤3.11 or `pip install mediapipe==0.10.8` |

## 📂 Repo Structure
```
6-7-gesture-relay/
├── detector.py
├── arduino/
│   └── gesture_relay.ino
└── README.md
```

