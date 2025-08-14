import tkinter as tk
from tkinter import messagebox
import cv2
import pyautogui
import threading
import time
import os
from database import DatabaseManager

# Try to import MediaPipe, fall back to basic mode if not available
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

class FullHandControlledMouseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🖱️ Full Hand Controlled Mouse System")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')
        
        # Initialize database
        self.db = DatabaseManager()
        
        # Control variables
        self.camera_active = False
        self.current_mode = None
        self.current_session_id = None
        self.cap = None
        
        # PyAutoGUI settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        
        # Initialize MediaPipe if available
        if MEDIAPIPE_AVAILABLE:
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
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_text = "🖱️ Full Hand Controlled Mouse System"
        if not MEDIAPIPE_AVAILABLE:
            title_text += " (Basic Mode)"
            
        title_label = tk.Label(
            self.root, 
            text=title_text,
            font=("Arial", 18, "bold"),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # MediaPipe status
        if not MEDIAPIPE_AVAILABLE:
            warning_label = tk.Label(
                self.root,
                text="⚠️ MediaPipe not installed - Limited functionality",
                font=("Arial", 12, "bold"),
                bg='#2c3e50',
                fg='#e74c3c'
            )
            warning_label.pack()
            
            install_label = tk.Label(
                self.root,
                text="Run: pip install mediapipe",
                font=("Arial", 10),
                bg='#2c3e50',
                fg='#f39c12'
            )
            install_label.pack(pady=5)
        
        # Status frame
        status_frame = tk.Frame(self.root, bg='#2c3e50')
        status_frame.pack(pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="Status: Ready",
            font=("Arial", 12),
            bg='#2c3e50',
            fg='#27ae60'
        )
        self.status_label.pack()
        
        # Control buttons frame
        button_frame = tk.Frame(self.root, bg='#2c3e50')
        button_frame.pack(pady=20)
        
        # Create buttons
        button_style = {
            'font': ('Arial', 12, 'bold'),
            'width': 20,
            'height': 2,
            'relief': 'raised',
            'bd': 3
        }
        
        # Volume Control Button
        self.volume_btn = tk.Button(
            button_frame,
            text="🎛️ Volume Control",
            command=self.toggle_volume_control,
            bg='#3498db',
            fg='white',
            **button_style
        )
        self.volume_btn.grid(row=0, column=0, padx=10, pady=5)
        
        # Virtual Mouse Button
        self.mouse_btn = tk.Button(
            button_frame,
            text="🖱️ Virtual Mouse",
            command=self.toggle_virtual_mouse,
            bg='#e74c3c',
            fg='white',
            **button_style
        )
        self.mouse_btn.grid(row=0, column=1, padx=10, pady=5)
        
        # Eye Control Button
        self.eye_btn = tk.Button(
            button_frame,
            text="👁️ Eye Control",
            command=self.toggle_eye_control,
            bg='#9b59b6',
            fg='white',
            **button_style
        )
        self.eye_btn.grid(row=1, column=0, padx=10, pady=5)
        
        # Photo Capture Button
        self.photo_btn = tk.Button(
            button_frame,
            text="📸 Capture Photo",
            command=self.capture_photo,
            bg='#f39c12',
            fg='white',
            **button_style
        )
        self.photo_btn.grid(row=1, column=1, padx=10, pady=5)
        
        # Stop button
        self.stop_btn = tk.Button(
            button_frame,
            text="⏹️ Stop All",
            command=self.stop_all,
            bg='#95a5a6',
            fg='white',
            **button_style
        )
        self.stop_btn.grid(row=2, column=0, columnspan=2, pady=10)
        
    def update_status(self, message, color='#27ae60'):
        """Update status label"""
        self.status_label.config(text=f"Status: {message}", fg=color)
        self.root.update()
        
    def start_session(self, session_type):
        """Start a new session"""
        if self.current_session_id is None:
            self.current_session_id = self.db.start_session(session_type)
            
    def end_session(self):
        """End current session"""
        if self.current_session_id is not None:
            self.db.end_session(self.current_session_id)
            self.current_session_id = None
            
    def toggle_volume_control(self):
        """Toggle volume control mode"""
        if not self.camera_active:
            if MEDIAPIPE_AVAILABLE:
                self.start_camera_mode("Volume Control", self.volume_control_loop_full)
            else:
                self.start_camera_mode("Volume Control", self.volume_control_loop_basic)
        else:
            self.stop_all()
            
    def toggle_virtual_mouse(self):
        """Toggle virtual mouse mode"""
        if not self.camera_active:
            if MEDIAPIPE_AVAILABLE:
                self.start_camera_mode("Virtual Mouse", self.virtual_mouse_loop_full)
            else:
                self.start_camera_mode("Virtual Mouse", self.virtual_mouse_loop_basic)
        else:
            self.stop_all()
            
    def toggle_eye_control(self):
        """Toggle eye control mode"""
        if not self.camera_active:
            if MEDIAPIPE_AVAILABLE:
                self.start_camera_mode("Eye Control", self.eye_control_loop_full)
            else:
                self.start_camera_mode("Eye Control", self.eye_control_loop_basic)
        else:
            self.stop_all()
            
    def start_camera_mode(self, mode_name, loop_function):
        """Start camera in specified mode"""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Cannot access camera!")
                return
                
            self.camera_active = True
            self.current_mode = mode_name
            self.start_session(mode_name)
            self.update_status(f"{mode_name} Active", '#e74c3c')
            
            # Start the camera loop in a separate thread
            self.camera_thread = threading.Thread(target=loop_function, daemon=True)
            self.camera_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start camera: {str(e)}")
            
    def volume_control_loop_full(self):
        """Full volume control with MediaPipe hand tracking"""
        x1 = y1 = x2 = y2 = 0
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            frame_height, frame_width, _ = frame.shape
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                    
                    landmarks = hand_landmarks.landmark
                    for id, landmark in enumerate(landmarks):
                        x = int(landmark.x * frame_width)
                        y = int(landmark.y * frame_height)
                        
                        if id == 8:  # Index finger tip
                            cv2.circle(frame, (x, y), 8, (0, 255, 255), -1)
                            x1, y1 = x, y
                        if id == 4:  # Thumb tip
                            cv2.circle(frame, (x, y), 8, (0, 0, 255), -1)
                            x2, y2 = x, y
                    
                    # Calculate distance and control volume
                    if x1 and x2:
                        distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
                        cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                        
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
            
            cv2.putText(frame, "Hand Volume Control - Press ESC to exit", (10, frame_height - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("Hand Volume Control", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
                
        self.stop_all()
        
    def volume_control_loop_basic(self):
        """Basic volume control without MediaPipe"""
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            
            cv2.putText(frame, "Volume Control Mode (Basic)", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, "Press 'U' for Volume Up", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'D' for Volume Down", (10, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "Press ESC to exit", (10, 130), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            cv2.imshow('Volume Control', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
            elif key == ord('u') or key == ord('U'):
                try:
                    pyautogui.press('volumeup')
                except:
                    pass
            elif key == ord('d') or key == ord('D'):
                try:
                    pyautogui.press('volumedown')
                except:
                    pass
                    
        self.stop_all()
        
    def virtual_mouse_loop_full(self):
        """Full virtual mouse with MediaPipe hand tracking"""
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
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
                    
                    # Click detection
                    if index_y and thumb_y:
                        distance = abs(index_y - thumb_y)
                        if distance < 30:
                            cv2.putText(frame, "CLICK", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                            try:
                                pyautogui.click()
                                time.sleep(0.3)
                            except:
                                pass
            
            cv2.putText(frame, "Virtual Mouse Control - Press ESC to exit", (10, frame_height - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("Virtual Mouse Control", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
                
        self.stop_all()
        
    def virtual_mouse_loop_basic(self):
        """Basic virtual mouse without MediaPipe"""
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            
            cv2.putText(frame, "Virtual Mouse Mode (Basic)", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, "MediaPipe required for hand tracking", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.putText(frame, "Press ESC to exit", (10, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            cv2.imshow('Virtual Mouse', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
                
        self.stop_all()
        
    def eye_control_loop_full(self):
        """Full eye control with MediaPipe face tracking"""
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            frame_height, frame_width, _ = frame.shape
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_frame)
            
            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    landmarks = face_landmarks.landmark
                    
                    # Eye tracking for mouse movement
                    for id, landmark in enumerate(landmarks[474:478]):
                        x = int(landmark.x * frame_width)
                        y = int(landmark.y * frame_height)
                        cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
                        
                        if id == 1:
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
                    
                    if (left_eye[0].y - left_eye[1].y) < 0.008:
                        cv2.putText(frame, "BLINK CLICK", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        try:
                            pyautogui.click()
                            time.sleep(1)
                        except:
                            pass
            
            cv2.putText(frame, "Eye Control - Press ESC to exit", (10, frame_height - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("Eye Control", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
                
        self.stop_all()
        
    def eye_control_loop_basic(self):
        """Basic eye control without MediaPipe"""
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            
            cv2.putText(frame, "Eye Control Mode (Basic)", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, "MediaPipe required for face tracking", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.putText(frame, "Press ESC to exit", (10, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            cv2.imshow('Eye Control', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
                
        self.stop_all()
        
    def capture_photo(self):
        """Capture a single photo"""
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                messagebox.showerror("Error", "Cannot access camera!")
                return
                
            ret, frame = cap.read()
            if ret:
                if not os.path.exists("captured_photos"):
                    os.makedirs("captured_photos")
                    
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"photo_{timestamp}.jpg"
                filepath = os.path.join("captured_photos", filename)
                
                cv2.imwrite(filepath, frame)
                
                file_size = os.path.getsize(filepath)
                self.db.save_photo(filename, file_size)
                
                messagebox.showinfo("Success", f"Photo saved: {filename}")
                self.update_status(f"Photo captured: {filename}", '#f39c12')
            else:
                messagebox.showerror("Error", "Failed to capture photo!")
                
            cap.release()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture photo: {str(e)}")
            
    def stop_all(self):
        """Stop all camera operations"""
        self.camera_active = False
        
        if self.cap:
            self.cap.release()
            
        cv2.destroyAllWindows()
        self.end_session()
        self.update_status("Ready", '#27ae60')
        self.current_mode = None
        
    def on_closing(self):
        """Handle window closing"""
        self.stop_all()
        if MEDIAPIPE_AVAILABLE:
            if hasattr(self, 'hands'):
                self.hands.close()
            if hasattr(self, 'face_mesh'):
                self.face_mesh.close()
        self.root.destroy()

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = FullHandControlledMouseApp(root)
    
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.eval('tk::PlaceWindow . center')
    
    root.mainloop()

if __name__ == "__main__":
    main()
