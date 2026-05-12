# ============================================================
# main.py - Virtual Mouse Using Hand Gestures (FIXED VERSION)
# ============================================================

import cv2
import pyautogui
import numpy as np
import time
from handtracking import HandDetector
import ctypes
import ctypes.wintypes
import screen_brightness_control as sbc
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# Setup volume control
try:
    devices = AudioUtilities.GetSpeakers()
    interface = devices.activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    vol_range = volume.GetVolumeRange()
    min_vol = vol_range[0]
    max_vol = vol_range[1]
    volume_supported = True
except:
    volume_supported = False
    min_vol, max_vol = -65, 0
    print("Volume control not available on this device")
def force_topmost():
    hwnd = ctypes.windll.user32.FindWindowW(None, "VirtualMouse")
    if hwnd:
        ctypes.windll.user32.SetWindowPos(
            hwnd, -1, 0, 0, 0, 0,
            0x0001 | 0x0002
        )

# ============================================================
# SETTINGS
# ============================================================

CAMERA_ID = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# FIX 1: Reduced margin so finger can reach all screen edges
FRAME_MARGIN = 30           # was 100 — too large, cursor couldn't reach corners

# FIX 2: Increased click distance slightly for easier clicking
CLICK_DISTANCE = 40         # pixels — REDUCED so accidental clicks don't happen

# Smoothing — higher = smoother but slower. 5 is good for laptops
SMOOTHING = 3

# FIX 3: Increased cooldown to prevent accidental rapid clicks
CLICK_COOLDOWN = 0.4        # INCREASED — prevents accidental rapid clicks

# ============================================================
# SETUP
# ============================================================

pyautogui.FAILSAFE = False

screen_width, screen_height = pyautogui.size()
taskbar_height = 48   # Windows taskbar default height in pixels
print(f"Screen size detected: {screen_width} x {screen_height}")

cap = cv2.VideoCapture(CAMERA_ID)
cap.set(3, CAMERA_WIDTH)
cap.set(4, CAMERA_HEIGHT)

detector = HandDetector(max_hands=1, detection_confidence=0.8, tracking_confidence=0.8)

smooth_x, smooth_y = screen_width // 2, screen_height // 2

last_left_click_time = 0
last_right_click_time = 0
last_scroll_time = 0
last_double_click_time = 0
palm_open_start = None
last_vol_brightness_y = None   # Track hand Y for volume/brightness control 
is_dragging = False   
last_volume_time = 0       # Track if currently dragging

current_gesture = "None"
show_camera = True  

prev_index_y = None
scroll_buffer = []          # Stores recent Y positions to smooth scroll direction

print("Virtual Mouse Started! Press 'Q' to quit.")
print("Show your hand to the camera to begin.")
print()
print("GESTURES:")
print("  Index finger only     → Move mouse")
print("  Index + Middle close  → Left Click")
print("  Thumb + Index close   → Right Click")
print("  Index + Middle up     → Scroll (move hand up/down)")

# ============================================================
# MAIN LOOP
# ============================================================
cv2.namedWindow("VirtualMouse", cv2.WINDOW_NORMAL)
cv2.resizeWindow("VirtualMouse", CAMERA_WIDTH, CAMERA_HEIGHT)
cv2.moveWindow("VirtualMouse", 0, 0)  # Start position — top left area
cv2.setWindowProperty("VirtualMouse", cv2.WND_PROP_TOPMOST, 1)
while True:
    success, frame = cap.read()
    if not success:
        print("Error: Could not read from webcam.")
        break

    # Mirror the frame so it feels natural
    frame = cv2.flip(frame, 1)

    # Detect hand and draw landmarks
    frame = detector.find_hands(frame, draw=True)

    # Get all 21 landmark positions
    landmarks = detector.find_landmarks(frame)

    # Draw the active zone rectangle
    cv2.rectangle(
        frame,
        (FRAME_MARGIN, FRAME_MARGIN),
        (CAMERA_WIDTH - FRAME_MARGIN, CAMERA_HEIGHT - FRAME_MARGIN),
        (0, 200, 255),
        2
    )

    if len(landmarks) > 0:

        fingers = detector.fingers_up()
        # fingers = [Thumb, Index, Middle, Ring, Pinky]
        

        index_tip  = landmarks[8]
        middle_tip = landmarks[12]
        thumb_tip  = landmarks[4]

        # ============================================================
        # GESTURE 1: MOVE MOUSE
        # Only Index finger is UP, all others down
        # ============================================================
        if fingers[1] == 1 and fingers[0] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
            current_gesture = "Moving Mouse"
            # Safety — release mouse if was dragging
            if is_dragging:
                pyautogui.mouseUp()
                is_dragging = False

            ix, iy = index_tip[1], index_tip[2]

            # Clamp within active zone
            ix = max(FRAME_MARGIN, min(CAMERA_WIDTH - FRAME_MARGIN, ix))
            iy = max(FRAME_MARGIN, min(CAMERA_HEIGHT - FRAME_MARGIN, iy))

            # Map camera coordinates → full screen coordinates
            target_x = np.interp(ix, [CAMERA_WIDTH * 0.25, CAMERA_WIDTH * 0.75], [0, screen_width])
            target_y = np.interp(iy, [CAMERA_HEIGHT * 0.2, CAMERA_HEIGHT * 0.8], [0, screen_height])

            # Smooth the movement
            smooth_x = smooth_x + (target_x - smooth_x) / SMOOTHING
            smooth_y = smooth_y + (target_y - smooth_y) / SMOOTHING

            # Move system mouse cursor
            pyautogui.moveTo(int(smooth_x), int(smooth_y))

            cv2.circle(frame, (ix, iy), 12, (0, 255, 0), cv2.FILLED)

        # ============================================================
        # GESTURE 2: LEFT CLICK
        # Index + Middle both UP and tips close together
        # ============================================================
        elif fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
            distance, midpoint = detector.get_distance(8, 12)
            if distance is not None:
                cv2.line(frame, (landmarks[8][1], landmarks[8][2]),
                         (landmarks[12][1], landmarks[12][2]), (255, 255, 0), 3)
                cv2.circle(frame, midpoint, 12, (255, 255, 0), cv2.FILLED)
                current_gesture = f"Index+Middle ({int(distance)}px) — bring closer to click"
                if distance < 55:
                    current_time = time.time()
                    if current_time - last_left_click_time > CLICK_COOLDOWN:
                        if current_time - last_double_click_time < 0.6:
                            pyautogui.doubleClick()
                            current_gesture = "DOUBLE CLICK!"
                            last_double_click_time = 0
                        else:
                            pyautogui.click()
                            current_gesture = "LEFT CLICK!"
                            last_double_click_time = current_time
                        last_left_click_time = current_time
                        cv2.circle(frame, midpoint, 20, (0, 255, 0), cv2.FILLED)
            

        # ============================================================
        # GESTURE 3: RIGHT CLICK
        # Thumb + Index UP and tips close together
        # ============================================================
        elif fingers[0] == 1 and fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0:

            distance, midpoint = detector.get_distance(4, 8)

            if distance is not None:
                cv2.line(frame,
                         (landmarks[4][1], landmarks[4][2]),
                         (landmarks[8][1], landmarks[8][2]),
                         (255, 0, 255), 3)
                cv2.circle(frame, midpoint, 12, (255, 0, 255), cv2.FILLED)

                current_gesture = f"Thumb+Index ({int(distance)}px) — bring closer to right click"

                if distance < 45:
                    current_time = time.time()
                    if current_time - last_right_click_time > CLICK_COOLDOWN:
                        pyautogui.rightClick()
                        last_right_click_time = current_time
                        current_gesture = "RIGHT CLICK!"
                        cv2.circle(frame, midpoint, 20, (0, 0, 255), cv2.FILLED)
                        print(f"Right Click at ({int(smooth_x)}, {int(smooth_y)})")
        # ============================================================
        # GESTURE 5: SCREENSHOT
        # All 5 fingers UP (open palm) held for 2 seconds
        # ============================================================
        elif fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 1 and fingers[4] == 1:
            if palm_open_start is None:
                palm_open_start = time.time()

            held_time = time.time() - palm_open_start
            remaining = 2.0 - held_time

            if remaining > 0:
                current_gesture = f"Open Palm — hold for screenshot ({remaining:.1f}s)"
            else:
                # Take screenshot
                screenshot = pyautogui.screenshot()
                filename = f"screenshot_{int(time.time())}.png"
                screenshot.save(filename)
                current_gesture = f"SCREENSHOT SAVED!"
                # Show big message on screen for 2 seconds
                msg_frame = frame.copy()
                cv2.rectangle(msg_frame, (50, 150), (CAMERA_WIDTH - 50, 330), (0, 0, 0), cv2.FILLED)
                cv2.putText(msg_frame, "SCREENSHOT", (80, 230),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                cv2.putText(msg_frame, "SAVED!", (170, 290),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                cv2.putText(msg_frame, filename, (60, 320),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
                cv2.imshow("VirtualMouse", msg_frame)
                cv2.waitKey(2000)   # Show for 2 seconds
                print(f"Screenshot saved: {filename}")
                palm_open_start = None  # Reset so it doesn't keep taking screenshots
                time.sleep(1)           # Wait 1 second before allowing another

        # ============================================================
        # GESTURE 4: SCROLL
        # Index + Middle + Ring fingers UP
        # Uses SCREEN POSITION of index finger — top half = scroll up, bottom half = scroll down
        # Much more reliable than delta movement
        
        
        elif fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 1:
            palm_open_start = None

            iy = index_tip[2]  # Y position of index finger tip

            # Add current Y to buffer (we average last 5 to smooth jitter)
            scroll_buffer.append(iy)
            if len(scroll_buffer) > 5:
                scroll_buffer.pop(0)

            avg_y = sum(scroll_buffer) / len(scroll_buffer)

            # Draw circle on index tip so user can see tracking
            cv2.circle(frame, (index_tip[1], int(avg_y)), 15, (0, 165, 255), cv2.FILLED)

            # Draw a horizontal line at center to show scroll boundary
            cv2.line(frame,
                     (FRAME_MARGIN, CAMERA_HEIGHT // 2),
                     (CAMERA_WIDTH - FRAME_MARGIN, CAMERA_HEIGHT // 2),
                     (0, 165, 255), 1)

            current_time = time.time()
            if current_time - last_scroll_time > 0.05:  # scroll every 0.15 sec

                # Upper 40% of camera = scroll UP fast
                if avg_y < CAMERA_HEIGHT * 0.35:
                    pyautogui.scroll(20)
                    current_gesture = "Scrolling UP ↑↑ (fast)"

                # Upper middle = scroll UP slow
                elif avg_y < CAMERA_HEIGHT * 0.45:
                    pyautogui.scroll(10)
                    current_gesture = "Scrolling UP ↑"

                # Dead zone in middle — no scroll (hand resting zone)
                elif avg_y < CAMERA_HEIGHT * 0.55:
                    current_gesture = "Scroll Mode — Move hand UP or DOWN"

                # Lower middle = scroll DOWN slow
                elif avg_y < CAMERA_HEIGHT * 0.65:
                    pyautogui.scroll(-10)
                    current_gesture = "Scrolling DOWN ↓"

                # Lower 35% = scroll DOWN fast
                else:
                    pyautogui.scroll(-20)
                    current_gesture = "Scrolling DOWN ↓↓ (fast)"

                last_scroll_time = current_time

        # ============================================================
        # GESTURE 6: VOLUME CONTROL
        # Thumb + Pinky UP, others down — move hand up/down
        # ============================================================
        elif fingers[0] == 1 and fingers[4] == 1 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0:
            iy = thumb_tip[2]
            cv2.circle(frame, (thumb_tip[1], iy), 15, (255, 165, 0), cv2.FILLED)
            cv2.circle(frame, (landmarks[20][1], landmarks[20][2]), 15, (255, 165, 0), cv2.FILLED)

            if last_vol_brightness_y is not None:
                delta = last_vol_brightness_y - iy
                if abs(delta) > 1:
                    if volume_supported:
                        current_vol = volume.GetMasterVolumeLevel()
                        new_vol = max(min_vol, min(max_vol, current_vol + delta * 0.5))
                        volume.SetMasterVolumeLevel(new_vol, None)
                        vol_pct = int((new_vol - min_vol) / (max_vol - min_vol) * 100)
                        current_gesture = f"Volume: {vol_pct}% {'↑' if delta > 0 else '↓'}"
                    else:
                        current_time = time.time()
                        if current_time - last_volume_time > 0.15:
                            if delta > 0:
                                pyautogui.press('volumeup')
                                current_gesture = "Volume UP ↑"
                            else:
                                pyautogui.press('volumedown')
                                current_gesture = "Volume DOWN ↓"
                            last_volume_time = current_time
            else:
                current_gesture = "Volume Control — move hand UP/DOWN"
            last_vol_brightness_y = iy

        # ============================================================
        # GESTURE 7: BRIGHTNESS CONTROL
        # Fist (all fingers DOWN) — move hand up/down
        # ============================================================
        elif fingers == [0, 0, 0, 0, 0]:
            iy = landmarks[9][2]   # Use middle of palm
            cv2.circle(frame, (landmarks[9][1], iy), 15, (0, 255, 255), cv2.FILLED)

            if last_vol_brightness_y is not None:
                delta = last_vol_brightness_y - iy   # positive = hand moved UP
                if abs(delta) > 3:
                    try:
                        current_brightness = sbc.get_brightness()[0]
                        new_brightness = max(0, min(100, current_brightness + int(delta * 0.5)))
                        sbc.set_brightness(new_brightness)
                        current_gesture = f"Brightness: {new_brightness}% {'↑' if delta > 0 else '↓'}"
                    except:
                        current_gesture = "Brightness control not supported"
            else:
                current_gesture = "Brightness — move fist UP/DOWN"
            last_vol_brightness_y = iy

        else:
            current_gesture = "No Gesture"
            scroll_buffer.clear()
            palm_open_start = None
            last_vol_brightness_y = None      # Reset timer if hand changes gesture
            

    else:
        current_gesture = "No Hand Detected"
        scroll_buffer.clear()
        # Safety — if hand disappears while dragging, release mouse
        if is_dragging:
            pyautogui.mouseUp()
            is_dragging = False

    # ============================================================
    # Display Info on Screen
    # ============================================================

    # Top bar
    cv2.rectangle(frame, (0, 0), (CAMERA_WIDTH, 60), (0, 0, 0), cv2.FILLED)
    cv2.putText(frame, f"Gesture: {current_gesture}",
                (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 200), 2)

    # Bottom guide
    guide_y = CAMERA_HEIGHT - 110
    cv2.rectangle(frame, (0, guide_y - 10), (CAMERA_WIDTH, CAMERA_HEIGHT), (0, 0, 0), cv2.FILLED)
    guide_lines = [
        "Index only = Move Mouse",
        "Index+Middle close = L-Click  |  Thumb+Index close = R-Click",
        "Index+Middle+Ring UP = Scroll  |  Hand HIGH=Up  Hand LOW=Down  |  Q to Quit"
    ]
    for i, line in enumerate(guide_lines):
        cv2.putText(frame, line, (10, guide_y + i * 25 + 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (200, 200, 200), 1)

    # Show small preview — press H to hide/show camera window
    # Show camera — press H to toggle mini/full
    if show_camera:
        cv2.imshow("VirtualMouse", frame)
    else:
        small = cv2.resize(frame, (160, 120))
        cv2.imshow("VirtualMouse", small)
    force_topmost()
    key = cv2.waitKey(1) & 0xFF
    if key == ord('h') or key == ord('H'):
        show_camera = not show_camera
        if show_camera:
            cv2.setWindowProperty("VirtualMouse", cv2.WND_PROP_TOPMOST, 1)
            cv2.moveWindow("VirtualMouse", 0, 0)
            cv2.resizeWindow("VirtualMouse", CAMERA_WIDTH, CAMERA_HEIGHT)
        else:
            # Mini mode — bottom right corner
            cv2.resizeWindow("VirtualMouse", 160, 120)
            cv2.setWindowProperty("VirtualMouse", cv2.WND_PROP_TOPMOST, 1)
            cv2.moveWindow("VirtualMouse", screen_width - 170, screen_height - taskbar_height - 120 - 48)
    if key == ord('q') or key == ord('Q'):
        print("Exiting. Goodbye!")
        break

# ============================================================
# CLEANUP
# ============================================================
cap.release()
cv2.destroyAllWindows()
print("Done.")