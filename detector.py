import cv2
import time
import serial
import mediapipe as mp

# ————— Configuration —————
ARDUINO_PORT = "/dev/tty.usbmodem11201"  # change to your Arduino port
BAUD = 9600

# motion thresholds
MIN_MOVE = 0.02     # normalized movement in y direction to count as “up/down”
WINDOW_LEN = 10     # number of frames to keep history
PATTERN_LEN = 6     # how many alternations to detect before triggering

# ————— Setup serial —————
ser = serial.Serial(ARDUINO_PORT, BAUD, timeout=1)
time.sleep(2)

# ————— MediaPipe setup —————
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=2,
                       min_detection_confidence=0.7,
                       min_tracking_confidence=0.7)

# ————— State for motion tracking —————
hand_y_hist = {}  # map hand_id -> list of recent y positions
# hand_id we can approximate by index in results (though not stable across frames)

def detect_gesture_motion(y_hist):
    """
    Given a list of recent y positions for one hand, detect if there's
    an alternating up/down pattern (6-7 style). Return True if triggered.
    """
    if len(y_hist) < WINDOW_LEN:
        return False
    # compute differences
    diffs = [y_hist[i+1] - y_hist[i] for i in range(len(y_hist)-1)]
    # sign (+ or -) of diffs
    signs = [1 if d > MIN_MOVE else -1 if d < -MIN_MOVE else 0 for d in diffs]
    # compress zero noise
    filtered = [s for s in signs if s != 0]
    if len(filtered) < PATTERN_LEN:
        return False
    # Count sign changes
    changes = 0
    for i in range(len(filtered)-1):
        if filtered[i] * filtered[i+1] < 0:
            changes += 1
    # if many alternations, it's gesture
    return changes >= (PATTERN_LEN - 1)

# ————— Main loop —————
cap = cv2.VideoCapture(0)

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)

        h, w, _ = frame.shape

        if results.multi_hand_landmarks:
            for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                # choose a landmark to track vertical motion, e.g. wrist (landmark 0)
                y_norm = hand_landmarks.landmark[0].y  # normalized [0,1]

                # maintain history
                if hand_idx not in hand_y_hist:
                    hand_y_hist[hand_idx] = []
                hist = hand_y_hist[hand_idx]
                hist.append(y_norm)
                if len(hist) > WINDOW_LEN:
                    hist.pop(0)

                # draw
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # check gesture
                if detect_gesture_motion(hist):
                    # trigger
                    ser.write(b'G')  # send your code, e.g. 'G' for gesture
                    print("Gesture triggered for hand", hand_idx)
                    # reset history to avoid repeat triggers
                    hand_y_hist[hand_idx] = []

        # show video
        cv2.imshow("Gesture Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
    ser.close()

