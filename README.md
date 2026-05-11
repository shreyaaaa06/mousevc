# 🖱️ Virtual Mouse Using Hand Gestures

> Control your computer mouse **without touching it** — just use your hand in front of the webcam!

This is a Python desktop project that uses your laptop's webcam to detect hand gestures in real time and translate them into mouse actions like moving, clicking, and scrolling.

---

## 📁 Project Structure

```
VirtualMouse/
│
├── main.py            ← Main program (run this!)
├── handtracking.py    ← Hand detection logic using MediaPipe
├── requirements.txt   ← List of Python libraries needed
└── README.md          ← This file (setup guide)
```

---

## 🛠️ Technologies Used

| Tool | What it does |
|------|-------------|
| **Python** | Main programming language |
| **OpenCV** | Opens webcam and shows video |
| **MediaPipe** | Detects 21 hand landmarks |
| **PyAutoGUI** | Controls the actual system mouse |
| **NumPy** | Math for coordinate mapping |

---

## 🖐️ Hand Gestures Explained

| Gesture | What happens |
|---------|-------------|
| ☝️ Only **Index finger** up | Mouse **moves** on screen |
| ✌️ **Index + Middle** finger tips come **close** | **Left Click** |
| 👌 **Thumb + Index** finger tips come **close** | **Right Click** |
| 🤟 **Index + Middle + Ring** fingers up | **Scroll** (up or down) |

---

## 🚀 How to Set Up and Run (Step by Step)

### Step 1: Make sure Python is installed

Open Command Prompt or VS Code Terminal and type:

```bash
python --version
```

You should see something like `Python 3.9.0` or higher.  
If not, download Python from: https://www.python.org/downloads/

---

### Step 2: Download or Create the Project Folder

Create a folder called `VirtualMouse` and place these files inside it:
- `main.py`
- `handtracking.py`
- `requirements.txt`
- `README.md`

---

### Step 3: Open the Project in VS Code

1. Open **VS Code**
2. Click **File → Open Folder**
3. Select your `VirtualMouse` folder
4. Open the **Terminal** inside VS Code: press **Ctrl + `** (backtick key)

---

### Step 4: (Optional but Recommended) Create a Virtual Environment

This keeps your project libraries separate from other Python projects.

```bash
python -m venv venv
```

Then activate it:

- **Windows:**
  ```bash
  venv\Scripts\activate
  ```

- **Mac/Linux:**
  ```bash
  source venv/bin/activate
  ```

You'll see `(venv)` at the start of your terminal — that means it's active.

---

### Step 5: Install Required Libraries

```bash
pip install -r requirements.txt
```

Or install one by one:

```bash
pip install opencv-python
pip install mediapipe
pip install pyautogui
pip install numpy
```

This may take 1-3 minutes. Wait for it to finish.

---

### Step 6: Run the Program!

```bash
python main.py
```

A window will open showing your webcam. Show your hand and start controlling the mouse! 🎉

**Press `Q` to quit.**

---

## 🔧 Troubleshooting

### ❌ Webcam not opening?
- Make sure no other app (like Zoom, Teams) is using your camera.
- Try changing `CAMERA_ID = 0` to `CAMERA_ID = 1` in `main.py`.

### ❌ mediapipe install fails?
- Try: `pip install mediapipe==0.10.9`
- Make sure your Python is 3.8–3.11 (mediapipe doesn't support 3.12 yet).

### ❌ Mouse movement is too fast or slow?
- Change `SMOOTHING = 7` to a higher number (smoother) or lower (faster).

### ❌ Click not triggering?
- Bring your fingers closer together.
- Change `CLICK_DISTANCE = 40` to a higher number like `50` or `60`.

### ❌ Program crashes on Mac?
- On Mac, PyAutoGUI needs accessibility permission.
- Go to **System Preferences → Security & Privacy → Accessibility** and allow Terminal/VS Code.

---

## 🧠 How the Code Works (Simple Explanation)

```
Webcam Frame
    ↓
OpenCV reads the image
    ↓
MediaPipe finds 21 hand landmarks (x, y positions)
    ↓
We check which fingers are UP or DOWN
    ↓
Based on finger pattern → decide gesture
    ↓
PyAutoGUI moves/clicks/scrolls the real mouse
    ↓
Show updated frame in window
    ↓
Repeat (30+ times per second)
```

### What are the 21 Landmarks?

```
        8   12  16  20
        |   |   |   |
        7   11  15  19
        |   |   |   |
        6   10  14  18
        |   |   |   |
    4   5   9   13  17
    |   |
    3   |
    |   |
    2   0 (Wrist)
    |
    1
```

- `0` = Wrist
- `4` = Thumb tip
- `8` = Index finger tip ← most important for mouse!
- `12` = Middle finger tip
- `16` = Ring finger tip
- `20` = Pinky tip

---

## 📌 Key Concepts for Presentation

1. **MediaPipe** uses a machine learning model trained on thousands of hand images.
2. It outputs **21 3D points** for each hand, 30+ times per second.
3. We convert normalized coordinates (0 to 1) to actual screen pixels using `numpy.interp()`.
4. **Smoothing** prevents shaky mouse by blending old and new positions.
5. **Cooldown** prevents accidental double-clicks.

---

## 👨‍💻 Author

Made for Engineering Mini/Final Year Project  
Technology: Python + OpenCV + MediaPipe + PyAutoGUI

---

## 📜 License

Free to use for educational purposes.