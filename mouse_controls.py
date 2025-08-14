import cv2
import mediapipe as mp
import pyautogui
import numpy as np
from PIL import Image
import os
import datetime
from typing import Optional, Tuple
import streamlit as st

class VirtualMouseController:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.face_mesh = self.mp_face_mesh.FaceMesh(refine_landmarks=True)
        self.screen_width, self.screen_height = pyautogui.size()
        
    def volume_control(self, frame):
        """Hand gesture volume control"""
        frame = cv2.flip(frame, 1)
        frame_height, frame_width, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
                landmarks = hand_landmarks.landmark
                x1 = y1 = x2 = y2 = 0
                
                for id, landmark in enumerate(landmarks):
                    x = int(landmark.x * frame_width)
                    y = int(landmark.y * frame_height)
                    
                    if id == 8:  # Index finger tip
                        cv2.circle(frame, (x, y), 8, (0, 255, 255), -1)
                        x1, y1 = x, y
                    if id == 4:  # Thumb tip
                        cv2.circle(frame, (x, y), 8, (0, 0, 255), -1)
                        x2, y2 = x, y
                
                # Calculate distance between thumb and index finger
                if x1 and x2:
                    distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                    cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                    
                    # Volume control based on distance
                    if distance > 50:
                        cv2.putText(frame, "Volume UP", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        try:
                            pyautogui.press("volumeup")
                        except:
                            pass
                    else:
                        cv2.putText(frame, "Volume DOWN", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                        try:
                            pyautogui.press("volumedown")
                        except:
                            pass
        
        return frame
    
    def virtual_mouse_control(self, frame):
        """Hand tracking mouse control"""
        frame = cv2.flip(frame, 1)
        frame_height, frame_width, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
                landmarks = hand_landmarks.landmark
                index_y = thumb_y = 0
                
                for id, landmark in enumerate(landmarks):
                    x = int(landmark.x * frame_width)
                    y = int(landmark.y * frame_height)
                    
                    if id == 8:  # Index finger tip
                        cv2.circle(frame, (x, y), 10, (0, 255, 255), -1)
                        # Map to screen coordinates
                        screen_x = self.screen_width / frame_width * x
                        screen_y = self.screen_height / frame_height * y
                        try:
                            pyautogui.moveTo(screen_x, screen_y)
                        except:
                            pass
                        index_y = y
                        
                    if id == 4:  # Thumb tip
                        cv2.circle(frame, (x, y), 10, (255, 0, 0), -1)
                        thumb_y = y
                
                # Click detection based on finger distance
                if index_y and thumb_y:
                    distance = abs(index_y - thumb_y)
                    if distance < 30:
                        cv2.putText(frame, "CLICK", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        try:
                            pyautogui.click()
                            pyautogui.sleep(0.3)
                        except:
                            pass
        
        return frame
    
    def eye_controlled_mouse(self, frame):
        """Eye tracking mouse control"""
        frame = cv2.flip(frame, 1)
        frame_height, frame_width, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                landmarks = face_landmarks.landmark
                
                # Eye tracking for mouse movement (using nose tip area)
                for id, landmark in enumerate(landmarks[474:478]):
                    x = int(landmark.x * frame_width)
                    y = int(landmark.y * frame_height)
                    cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
                    
                    if id == 1:  # Specific landmark for tracking
                        screen_x = self.screen_width / frame_width * x
                        screen_y = self.screen_height / frame_height * y
                        try:
                            pyautogui.moveTo(screen_x, screen_y)
                        except:
                            pass
                
                # Blink detection for clicking
                left_eye = [landmarks[145], landmarks[159]]
                for landmark in left_eye:
                    x = int(landmark.x * frame_width)
                    y = int(landmark.y * frame_height)
                    cv2.circle(frame, (x, y), 3, (0, 255, 255), -1)
                
                # Check if eye is closed (blink)
                if (left_eye[0].y - left_eye[1].y) < 0.008:
                    cv2.putText(frame, "BLINK CLICK", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    try:
                        pyautogui.click()
                        pyautogui.sleep(1)
                    except:
                        pass
        
        return frame
    
    def capture_photo(self, frame, save_path: str = "captured_photos") -> Optional[str]:
        """Capture and save photo"""
        if not os.path.exists(save_path):
            os.makedirs(save_path)
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"photo_{timestamp}.jpg"
        filepath = os.path.join(save_path, filename)
        
        # Save the frame
        cv2.imwrite(filepath, frame)
        return filepath
    
    def release_resources(self):
        """Clean up resources"""
        if hasattr(self, 'hands'):
            self.hands.close()
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
