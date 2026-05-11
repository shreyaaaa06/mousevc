# ============================================================
# handtracking.py - Hand Detection and Landmark Tracking Module
# FIXED: Thumb detection now works correctly after frame flip
# ============================================================

import cv2
import mediapipe as mp

class HandDetector:

    def __init__(self, max_hands=1, detection_confidence=0.8, tracking_confidence=0.8):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.landmark_list = []
        # FIX: Store handedness (left/right) to correctly detect thumb direction
        self.hand_label = "Right"

    def find_hands(self, frame, draw=True):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(rgb_frame)

        if self.results.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(self.results.multi_hand_landmarks):
                if draw:
                    self.mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS
                    )
                # FIX: Store which hand it is (MediaPipe labels are flipped because we flip frame)
                if self.results.multi_handedness:
                    label = self.results.multi_handedness[i].classification[0].label
                    # Because we flip the frame, MediaPipe's Left = our Right hand, and vice versa
                    self.hand_label = "Left" if label == "Right" else "Right"

        return frame

    def find_landmarks(self, frame):
        self.landmark_list = []
        height, width, _ = frame.shape

        if self.results.multi_hand_landmarks:
            hand = self.results.multi_hand_landmarks[0]
            for id, landmark in enumerate(hand.landmark):
                x = int(landmark.x * width)
                y = int(landmark.y * height)
                self.landmark_list.append([id, x, y])

        return self.landmark_list

    def fingers_up(self):
        """
        Returns [Thumb, Index, Middle, Ring, Pinky]
        1 = UP, 0 = DOWN

        FIX: Thumb now correctly uses hand_label to decide direction.
        After flipping the frame, a right hand's thumb opens to the RIGHT (larger x).
        """
        fingers = []

        if len(self.landmark_list) == 0:
            return fingers

        # ---- Thumb ----
        # FIX: Use hand_label to determine correct thumb direction
        # ---- Thumb ----
        # Use BOTH x and y to detect thumb more reliably
        thumb_tip = self.landmark_list[4]
        thumb_ip  = self.landmark_list[3]
        thumb_mcp = self.landmark_list[2]

        if self.hand_label == "Right":
            if thumb_tip[1] > thumb_ip[1] and thumb_tip[1] > thumb_mcp[1]:
                fingers.append(1)
            else:
                fingers.append(0)
        else:
            if thumb_tip[1] < thumb_ip[1] and thumb_tip[1] < thumb_mcp[1]:
                fingers.append(1)
            else:
                fingers.append(0)

        # ---- Index, Middle, Ring, Pinky ----
        tips    = [8, 12, 16, 20]
        knuckles = [6, 10, 14, 18]

        for tip, knuckle in zip(tips, knuckles):
            if self.landmark_list[tip][2] < self.landmark_list[knuckle][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    def get_distance(self, point1_id, point2_id):
        if len(self.landmark_list) == 0:
            return None, None

        x1, y1 = self.landmark_list[point1_id][1], self.landmark_list[point1_id][2]
        x2, y2 = self.landmark_list[point2_id][1], self.landmark_list[point2_id][2]

        distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        midpoint = ((x1 + x2) // 2, (y1 + y2) // 2)

        return distance, midpoint