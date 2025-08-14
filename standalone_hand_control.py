import tkinter as tk
from tkinter import messagebox, ttk
import cv2
import numpy as np
import pyautogui
from PIL import Image, ImageTk
import threading
import time
import os
from database import DatabaseManager

class HandControlledMouseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🖱️ Virtual & Hand Controlled Mouse System")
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
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = tk.Label(
            self.root, 
            text="🖱️ Virtual & Hand Controlled Mouse System",
            font=("Arial", 20, "bold"),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=20)
        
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
        
        # Create buttons with enhanced styling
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
        
        # Instructions frame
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
            height=10,
            width=80,
            font=("Arial", 10),
            bg='#34495e',
            fg='white',
            wrap=tk.WORD
        )
        instructions_text.pack(fill='both', expand=True, pady=5)
        
        # Add instructions
        instructions_content = """
🎛️ VOLUME CONTROL:
• Spread thumb and index finger apart → Volume UP
• Bring thumb and index finger close → Volume DOWN
• Press ESC to exit

🖱️ VIRTUAL MOUSE:
• Point with index finger → Move cursor
• Bring thumb and index finger close → Click
• Press ESC to exit

👁️ EYE CONTROL:
• Look where you want cursor to move
• Blink left eye → Click
• Press ESC to exit

📸 PHOTO CAPTURE:
• Takes instant photo from camera
• Saves to 'captured_photos' folder

⚠️ IMPORTANT NOTES:
• Ensure good lighting for better tracking
• Keep camera at eye level
• Make clear, deliberate gestures
• Press ESC or click 'Stop All' to exit any mode
• Move mouse to top-left corner to trigger failsafe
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
            
    def toggle_volume_control(self):
        """Toggle volume control mode"""
        if not self.camera_active:
            self.start_camera_mode("Volume Control", self.volume_control_loop)
        else:
            self.stop_all()
            
    def toggle_virtual_mouse(self):
        """Toggle virtual mouse mode"""
        if not self.camera_active:
            self.start_camera_mode("Virtual Mouse", self.virtual_mouse_loop)
        else:
            self.stop_all()
            
    def toggle_eye_control(self):
        """Toggle eye control mode"""
        if not self.camera_active:
            self.start_camera_mode("Eye Control", self.eye_control_loop)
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
            
    def volume_control_loop(self):
        """Volume control using hand gestures (simplified without MediaPipe)"""
        self.update_status("Volume Control Active - Use U/D keys", '#3498db')
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            
            # Add instructions overlay
            cv2.putText(frame, "Volume Control Mode", (10, 30), 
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
                    cv2.putText(frame, "Volume UP!", (10, 160), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                except:
                    pass
            elif key == ord('d') or key == ord('D'):
                try:
                    pyautogui.press('volumedown')
                    cv2.putText(frame, "Volume DOWN!", (10, 160), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                except:
                    pass
                    
        self.stop_all()
        
    def virtual_mouse_loop(self):
        """Virtual mouse control (simplified without MediaPipe)"""
        self.update_status("Virtual Mouse Active - Use mouse normally", '#e74c3c')
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            
            # Add instructions overlay
            cv2.putText(frame, "Virtual Mouse Mode", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, "MediaPipe required for hand tracking", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.putText(frame, "Install: pip install mediapipe", (10, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            cv2.putText(frame, "Press ESC to exit", (10, 130), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            cv2.imshow('Virtual Mouse', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
                
        self.stop_all()
        
    def eye_control_loop(self):
        """Eye control (simplified without MediaPipe)"""
        self.update_status("Eye Control Active - MediaPipe needed", '#9b59b6')
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            
            # Add instructions overlay
            cv2.putText(frame, "Eye Control Mode", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, "MediaPipe required for face tracking", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.putText(frame, "Install: pip install mediapipe", (10, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            cv2.putText(frame, "Press ESC to exit", (10, 130), 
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
                # Create photos directory
                if not os.path.exists("captured_photos"):
                    os.makedirs("captured_photos")
                    
                # Save photo
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"photo_{timestamp}.jpg"
                filepath = os.path.join("captured_photos", filename)
                
                cv2.imwrite(filepath, frame)
                
                # Save to database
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
    app = HandControlledMouseApp(root)
    
    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Center the window
    root.eval('tk::PlaceWindow . center')
    
    # Start the application
    root.mainloop()

if __name__ == "__main__":
    main()
