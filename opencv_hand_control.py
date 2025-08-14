import tkinter as tk
from tkinter import messagebox
import cv2
import numpy as np
import pyautogui
import threading
import time
import os
from database import DatabaseManager

class OpenCVHandControlApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🖱️ OpenCV Hand Controlled Mouse System")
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
        
        self.screen_width, self.screen_height = pyautogui.size()
        
        # OpenCV setup for hand detection
        self.setup_opencv_detection()
        
        self.setup_ui()
        
    def setup_opencv_detection(self):
        """Setup OpenCV for basic hand/skin detection"""
        # Create background subtractor
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(detectShadows=True)
        
        # HSV range for skin color detection
        self.lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        self.upper_skin = np.array([20, 255, 255], dtype=np.uint8)
        
        # Previous mouse position for smoothing
        self.prev_x = self.screen_width // 2
        self.prev_y = self.screen_height // 2
        
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = tk.Label(
            self.root, 
            text="🖱️ OpenCV Hand Controlled Mouse System",
            font=("Arial", 18, "bold"),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # Info label
        info_label = tk.Label(
            self.root,
            text="✨ Using OpenCV for basic hand detection (No MediaPipe required)",
            font=("Arial", 12),
            bg='#2c3e50',
            fg='#27ae60'
        )
        info_label.pack()
        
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
        
        button_style = {
            'font': ('Arial', 12, 'bold'),
            'width': 20,
            'height': 2,
            'relief': 'raised',
            'bd': 3
        }
        
        # Hand Mouse Control Button
        self.hand_mouse_btn = tk.Button(
            button_frame,
            text="✋ Hand Mouse Control",
            command=self.toggle_hand_mouse,
            bg='#e74c3c',
            fg='white',
            **button_style
        )
        self.hand_mouse_btn.grid(row=0, column=0, padx=10, pady=5)
        
        # Volume Control Button
        self.volume_btn = tk.Button(
            button_frame,
            text="🎛️ Gesture Volume",
            command=self.toggle_volume_control,
            bg='#3498db',
            fg='white',
            **button_style
        )
        self.volume_btn.grid(row=0, column=1, padx=10, pady=5)
        
        # Motion Detection Button
        self.motion_btn = tk.Button(
            button_frame,
            text="🏃 Motion Control",
            command=self.toggle_motion_control,
            bg='#9b59b6',
            fg='white',
            **button_style
        )
        self.motion_btn.grid(row=1, column=0, padx=10, pady=5)
        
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
        
        # Instructions
        self.add_instructions()
        
    def add_instructions(self):
        """Add instructions panel"""
        instructions_frame = tk.Frame(self.root, bg='#2c3e50')
        instructions_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        instructions_label = tk.Label(
            instructions_frame,
            text="Instructions:",
            font=("Arial", 14, "bold"),
            bg='#2c3e50',
            fg='white'
        )
        instructions_label.pack(anchor='w')
        
        instructions_text = tk.Text(
            instructions_frame,
            height=8,
            width=80,
            font=("Arial", 10),
            bg='#34495e',
            fg='white',
            wrap=tk.WORD
        )
        instructions_text.pack(fill='both', expand=True, pady=5)
        
        instructions_content = """
✋ HAND MOUSE CONTROL:
• Move your hand to control the cursor
• Make a fist to click
• Uses skin color detection for tracking

🎛️ GESTURE VOLUME:
• Wave hand up/down for volume control
• Large movements = volume changes
• Press 'U'/'D' keys as backup

🏃 MOTION CONTROL:
• Uses motion detection for cursor control
• Move objects in front of camera
• Click when motion stops

📸 PHOTO CAPTURE:
• Takes instant photo from camera
• Saves to 'captured_photos' folder

⚠️ TIPS:
• Ensure good lighting
• Wear contrasting colors to background
• Keep hand visible to camera
• Press ESC to exit any mode
        """
        
        instructions_text.insert(tk.END, instructions_content)
        instructions_text.config(state=tk.DISABLED)
        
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
            
    def toggle_hand_mouse(self):
        """Toggle hand mouse control"""
        if not self.camera_active:
            self.start_camera_mode("Hand Mouse", self.hand_mouse_loop)
        else:
            self.stop_all()
            
    def toggle_volume_control(self):
        """Toggle volume control"""
        if not self.camera_active:
            self.start_camera_mode("Volume Control", self.volume_control_loop)
        else:
            self.stop_all()
            
    def toggle_motion_control(self):
        """Toggle motion control"""
        if not self.camera_active:
            self.start_camera_mode("Motion Control", self.motion_control_loop)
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
            
    def detect_hand_contour(self, frame):
        """Detect hand using skin color and contour detection"""
        # Convert to HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask for skin color
        mask = cv2.inRange(hsv, self.lower_skin, self.upper_skin)
        
        # Apply morphological operations
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Find the largest contour (assuming it's the hand)
            largest_contour = max(contours, key=cv2.contourArea)
            
            if cv2.contourArea(largest_contour) > 1000:  # Minimum area threshold
                return largest_contour, mask
                
        return None, mask
        
    def hand_mouse_loop(self):
        """Hand mouse control using OpenCV"""
        click_threshold = 2000  # Area threshold for click detection
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            frame_height, frame_width = frame.shape[:2]
            
            # Detect hand
            hand_contour, mask = self.detect_hand_contour(frame)
            
            if hand_contour is not None:
                # Draw contour
                cv2.drawContours(frame, [hand_contour], -1, (0, 255, 0), 2)
                
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(hand_contour)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                
                # Calculate center of hand
                center_x = x + w // 2
                center_y = y + h // 2
                cv2.circle(frame, (center_x, center_y), 5, (0, 0, 255), -1)
                
                # Map to screen coordinates with smoothing
                screen_x = int(self.screen_width * center_x / frame_width)
                screen_y = int(self.screen_height * center_y / frame_height)
                
                # Smooth movement
                smooth_x = int(0.7 * self.prev_x + 0.3 * screen_x)
                smooth_y = int(0.7 * self.prev_y + 0.3 * screen_y)
                
                try:
                    pyautogui.moveTo(smooth_x, smooth_y)
                    self.prev_x, self.prev_y = smooth_x, smooth_y
                except:
                    pass
                
                # Click detection based on contour area (closed fist = smaller area)
                area = cv2.contourArea(hand_contour)
                if area < click_threshold:
                    cv2.putText(frame, "CLICK!", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    try:
                        pyautogui.click()
                        time.sleep(0.5)  # Prevent multiple clicks
                    except:
                        pass
                
                # Display area for debugging
                cv2.putText(frame, f"Area: {int(area)}", (10, frame_height - 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Instructions overlay
            cv2.putText(frame, "Hand Mouse Control - Move hand to control cursor", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "Make fist to click - Press ESC to exit", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow("Hand Mouse Control", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
                
        self.stop_all()
        
    def volume_control_loop(self):
        """Volume control using motion detection"""
        prev_frame = None
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            
            if prev_frame is None:
                prev_frame = gray
                continue
                
            # Calculate frame difference
            frame_diff = cv2.absdiff(prev_frame, gray)
            thresh = cv2.threshold(frame_diff, 30, 255, cv2.THRESH_BINARY)[1]
            
            # Find contours of motion
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            total_motion = sum(cv2.contourArea(c) for c in contours)
            
            # Volume control based on motion intensity
            if total_motion > 5000:  # High motion threshold
                cv2.putText(frame, "Volume UP!", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                try:
                    pyautogui.press('volumeup')
                    time.sleep(0.5)
                except:
                    pass
            elif total_motion > 1000:  # Low motion threshold
                cv2.putText(frame, "Volume DOWN!", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                try:
                    pyautogui.press('volumedown')
                    time.sleep(0.5)
                except:
                    pass
            
            # Draw motion areas
            for contour in contours:
                if cv2.contourArea(contour) > 500:
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Instructions overlay
            cv2.putText(frame, "Gesture Volume Control - Move hands for volume", 
                       (10, frame.shape[0] - 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Motion: {int(total_motion)} - Press ESC to exit", 
                       (10, frame.shape[0] - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow("Volume Control", frame)
            prev_frame = gray
            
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
        
    def motion_control_loop(self):
        """Motion-based cursor control"""
        prev_frame = None
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            
            if prev_frame is None:
                prev_frame = gray
                continue
                
            # Calculate frame difference
            frame_diff = cv2.absdiff(prev_frame, gray)
            thresh = cv2.threshold(frame_diff, 30, 255, cv2.THRESH_BINARY)[1]
            
            # Find contours
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Find largest motion area
                largest_contour = max(contours, key=cv2.contourArea)
                
                if cv2.contourArea(largest_contour) > 1000:
                    # Get center of motion
                    M = cv2.moments(largest_contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        
                        # Map to screen coordinates
                        screen_x = int(self.screen_width * cx / frame.shape[1])
                        screen_y = int(self.screen_height * cy / frame.shape[0])
                        
                        try:
                            pyautogui.moveTo(screen_x, screen_y)
                        except:
                            pass
                        
                        # Draw motion center
                        cv2.circle(frame, (cx, cy), 10, (0, 0, 255), -1)
                        cv2.drawContours(frame, [largest_contour], -1, (0, 255, 0), 2)
            
            # Instructions overlay
            cv2.putText(frame, "Motion Control - Move objects to control cursor", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "Press ESC to exit", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow("Motion Control", frame)
            prev_frame = gray
            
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
        self.root.destroy()

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = OpenCVHandControlApp(root)
    
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.eval('tk::PlaceWindow . center')
    
    root.mainloop()

if __name__ == "__main__":
    main()
