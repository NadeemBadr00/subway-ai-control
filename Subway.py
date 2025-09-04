import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import time

# --- إعدادات التحكم ---
ACTION_COOLDOWN = 0.5  # فترة الانتظار بين كل أمر تحكم (بالثانية)
STARTUP_DELAY = 5      # فترة تأخير عند بدء التشغيل لإتاحة الوقت للتبديل إلى النافذة المستهدفة
CONFIRMATION_DELAY = 0.1 # فترة التأكد من ثبات عدد الأصابع قبل تنفيذ الأمر

# --- تهيئة مكتبات MediaPipe (المستخدمة فقط) ---
mp_selfie_segmentation = mp.solutions.selfie_segmentation
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# --- دالة لحساب عدد الأصابع المرفوعة ---
def count_fingers(hand_landmarks, handedness):
    finger_tips_ids = [4, 8, 12, 16, 20]
    fingers_up = []
    
    # حالة خاصة للإبهام (تعتمد على اتجاه اليد)
    if handedness == "Right":
        if hand_landmarks.landmark[finger_tips_ids[0]].x < hand_landmarks.landmark[finger_tips_ids[0] - 1].x:
            fingers_up.append(1)
        else:
            fingers_up.append(0)
    elif handedness == "Left":
        if hand_landmarks.landmark[finger_tips_ids[0]].x > hand_landmarks.landmark[finger_tips_ids[0] - 1].x:
            fingers_up.append(1)
        else:
            fingers_up.append(0)
            
    # باقي الأصابع (من السبابة إلى الخنصر)
    for i in range(1, 5):
        if hand_landmarks.landmark[finger_tips_ids[i]].y < hand_landmarks.landmark[finger_tips_ids[i] - 2].y:
            fingers_up.append(1)
        else:
            fingers_up.append(0)
            
    return sum(fingers_up)

# --- تحميل الصور (صورة الخلفية فقط) ---
print("جاري تحميل صورة الخلفية...")
try:
    background_image = cv2.imread("background.png")
    if background_image is None: raise FileNotFoundError("لم يتم العثور على ملف 'background.png'")
    print("تم تحميل الخلفية بنجاح.")
except FileNotFoundError as e:
    print(f"خطأ فادح: {e}. تأكد من وجود ملف 'background.png' في نفس المجلد.")
    exit()

# --- إعداد الكاميرا ---
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("خطأ فادح: لا يمكن فتح الكاميرا.")
    exit()

# --- متغيرات التحكم ---
last_left_action_time = 0
last_right_action_time = 0
show_visuals = True # لإظهار وإخفاء معالم اليد
pending_actions = {
    "Left": {"fingers": 0, "time": 0},
    "Right": {"fingers": 0, "time": 0}
}
# --- قاموس لربط الحركات بالنصوص ---
action_map_right = {2: ">> Yameen", 3: ">> Yameen", 5: "^^ Aala"}
action_map_left = {2: "<< Yasar", 3: "<< Yasar", 5: "vv Asfal"}


print(f"لديك {STARTUP_DELAY} ثوانٍ لجعل النافذة المطلوبة نشطة...")
time.sleep(STARTUP_DELAY)
print("انطلق! التحكم الآن فعال.")

# --- إعداد نماذج MediaPipe ---
with mp_selfie_segmentation.SelfieSegmentation(model_selection=0) as selfie_segmentation, \
     mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.7) as hands:

    while cap.isOpened():
        success, image = cap.read()
        if not success: continue

        image = cv2.flip(image, 1)
        h, w, _ = image.shape
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # --- 1. إزالة الخلفية ---
        seg_results = selfie_segmentation.process(rgb_image)
        condition = np.stack((seg_results.segmentation_mask,) * 3, axis=-1) > 0.6
        resized_background = cv2.resize(background_image, (w, h))
        output_image = np.where(condition, image, resized_background)

        # --- 2. التحكم باليد ---
        hand_results = hands.process(rgb_image)
        current_time = time.time()
        detected_hands = []
        if hand_results.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(hand_results.multi_hand_landmarks):
                try:
                    handedness = hand_results.multi_handedness[i].classification[0].label
                    detected_hands.append(handedness)
                    total_fingers = count_fingers(hand_landmarks, handedness)

                    if pending_actions[handedness]["fingers"] != total_fingers:
                        pending_actions[handedness] = {"fingers": total_fingers, "time": current_time}

                    if (current_time - pending_actions[handedness]["time"] > CONFIRMATION_DELAY):
                        confirmed_fingers = pending_actions[handedness]["fingers"]
                        
                        # --- إظهار العلامة على اليد ---
                        action_text = ""
                        if handedness == "Right": action_text = action_map_right.get(confirmed_fingers, "")
                        else: action_text = action_map_left.get(confirmed_fingers, "")
                        
                        if action_text:
                            wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
                            text_x = int(wrist.x * w) - 40
                            text_y = int(wrist.y * h) + 40
                            cv2.putText(output_image, action_text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 3, cv2.LINE_AA)

                        # --- تنفيذ الأمر ---
                        action_taken = False
                        if handedness == "Right" and current_time - last_right_action_time > ACTION_COOLDOWN:
                            if confirmed_fingers in [2, 3]: pyautogui.press('right'); action_taken = True
                            elif confirmed_fingers == 5: pyautogui.press('up'); action_taken = True
                            if action_taken: last_right_action_time = current_time; pending_actions[handedness]["fingers"] = 0

                        elif handedness == "Left" and current_time - last_left_action_time > ACTION_COOLDOWN:
                            if confirmed_fingers in [2, 3]: pyautogui.press('left'); action_taken = True
                            elif confirmed_fingers == 5: pyautogui.press('down'); action_taken = True
                            if action_taken: last_left_action_time = current_time; pending_actions[handedness]["fingers"] = 0

                    if show_visuals:
                        mp_drawing.draw_landmarks(output_image, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                except Exception as e:
                    print(f"!! حدث خطأ أثناء معالجة اليد: {e}")
        
        if "Left" not in detected_hands: pending_actions["Left"]["fingers"] = 0
        if "Right" not in detected_hands: pending_actions["Right"]["fingers"] = 0

        # --- 3. رسم لوحة التعليمات ---
        overlay = output_image.copy()
        cv2.rectangle(overlay, (5, 5), (350, 155), (0, 0, 0), -1)
        alpha = 0.6
        cv2.addWeighted(overlay, alpha, output_image, 1 - alpha, 0, output_image)
        
        cv2.putText(output_image, "Instructions:", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(output_image, "Right Hand (2,3 Fingers): Right", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (50, 200, 255), 2)
        cv2.putText(output_image, "Right Hand (5 Fingers): Up", (10, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (50, 200, 255), 2)
        cv2.putText(output_image, "Left Hand (2,3 Fingers): Left", (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 50), 2)
        cv2.putText(output_image, "Left Hand (5 Fingers): Down", (10, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 50), 2)

        # عرض الصورة النهائية
        cv2.imshow('Gesture Control', output_image)
        
        key = cv2.waitKey(5) & 0xFF
        if key == 27: break # الخروج عند الضغط على 'ESC'
        elif key == ord('v'): show_visuals = not show_visuals # إخفاء/إظهار معالم اليد

cap.release()
cv2.destroyAllWindows()
print("تم إغلاق البرنامج بنجاح.")
