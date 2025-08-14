import tkinter as tk
from tkinter import messagebox
import pyautogui
import time
import threading
from database import DatabaseManager

class BasicMouseControlApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🖱️ Basic Mouse Control System")
        self.root.geometry("600x400")
        self.root.configure(bg='#2c3e50')
        
        # Initialize database
        try:
            self.db = DatabaseManager()
        except:
            self.db = None
            print("Warning: Database not available")
        
        # Control variables
        self.control_active = False
        self.current_session_id = None
        
        # PyAutoGUI settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = tk.Label(
            self.root, 
            text="🖱️ Basic Mouse Control System",
            font=("Arial", 18, "bold"),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # Info label
        info_label = tk.Label(
            self.root,
            text="This is a basic version without camera/OpenCV dependencies",
            font=("Arial", 10),
            bg='#2c3e50',
            fg='#bdc3c7'
        )
        info_label.pack(pady=5)
        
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
        
        # Button style
        button_style = {
            'font': ('Arial', 12, 'bold'),
            'width': 20,
            'height': 2,
            'relief': 'raised',
            'bd': 3
        }
        
        # Keyboard Mouse Control Button
        self.keyboard_btn = tk.Button(
            button_frame,
            text="⌨️ Keyboard Mouse Control",
            command=self.toggle_keyboard_control,
            bg='#3498db',
            fg='white',
            **button_style
        )
        self.keyboard_btn.grid(row=0, column=0, padx=10, pady=5)
        
        # Auto Click Button
        self.auto_click_btn = tk.Button(
            button_frame,
            text="🖱️ Auto Click Demo",
            command=self.demo_auto_click,
            bg='#e74c3c',
            fg='white',
            **button_style
        )
        self.auto_click_btn.grid(row=0, column=1, padx=10, pady=5)
        
        # Stop All Button
        self.stop_btn = tk.Button(
            button_frame,
            text="⏹️ Stop All",
            command=self.stop_all,
            bg='#95a5a6',
            fg='white',
            **button_style
        )
        self.stop_btn.grid(row=1, column=0, columnspan=2, pady=10)
        
        # Instructions
        instructions = tk.Text(
            self.root,
            height=8,
            width=70,
            bg='#34495e',
            fg='white',
            font=('Arial', 10),
            wrap=tk.WORD
        )
        instructions.pack(pady=20)
        
        instructions.insert(tk.END, """Instructions:

🖱️ Keyboard Mouse Control:
- Use WASD keys to move mouse cursor
- Press SPACE to click
- Press ESC to stop

🖱️ Auto Click Demo:
- Demonstrates automatic mouse clicking
- Moves cursor in a pattern and clicks

⚠️ Note: This is a basic version without camera tracking.
For full hand/eye tracking features, you need:
1. Python 3.8-3.11 (not 3.13)
2. MediaPipe installed
3. OpenCV working properly""")
        
        instructions.config(state=tk.DISABLED)
        
    def update_status(self, message, color='#27ae60'):
        """Update status label"""
        self.status_label.config(text=f"Status: {message}", fg=color)
        
    def start_session(self, session_type):
        """Start a new session"""
        if self.db and self.current_session_id is None:
            try:
                self.current_session_id = self.db.start_session(session_type)
                self.update_status(f"Started {session_type} session!", '#f39c12')
            except:
                pass
                
    def end_session(self):
        """End current session"""
        if self.db and self.current_session_id is not None:
            try:
                self.db.end_session(self.current_session_id)
                self.current_session_id = None
                self.update_status("Session ended!", '#27ae60')
            except:
                pass
                
    def toggle_keyboard_control(self):
        """Toggle keyboard-based mouse control"""
        if not self.control_active:
            self.control_active = True
            self.start_session("Keyboard Control")
            self.keyboard_btn.config(text="⏹️ Stop Keyboard Control", bg='#e74c3c')
            self.update_status("Keyboard control active - Use WASD + SPACE", '#f39c12')
            
            # Start keyboard control in separate thread
            threading.Thread(target=self.keyboard_control_loop, daemon=True).start()
        else:
            self.stop_all()
            
    def keyboard_control_loop(self):
        """Keyboard-based mouse control loop"""
        import keyboard
        
        try:
            self.update_status("Use WASD to move, SPACE to click, ESC to stop", '#f39c12')
            
            while self.control_active:
                try:
                    if keyboard.is_pressed('w'):
                        pyautogui.move(0, -10)
                    elif keyboard.is_pressed('s'):
                        pyautogui.move(0, 10)
                    elif keyboard.is_pressed('a'):
                        pyautogui.move(-10, 0)
                    elif keyboard.is_pressed('d'):
                        pyautogui.move(10, 0)
                    elif keyboard.is_pressed('space'):
                        pyautogui.click()
                        time.sleep(0.3)  # Prevent rapid clicking
                    elif keyboard.is_pressed('esc'):
                        break
                        
                    time.sleep(0.05)  # Small delay to prevent excessive CPU usage
                except:
                    break
                    
        except ImportError:
            messagebox.showerror("Error", "Keyboard module not installed!\nRun: pip install keyboard")
        except Exception as e:
            messagebox.showerror("Error", f"Keyboard control error: {str(e)}")
        finally:
            self.stop_all()
            
    def demo_auto_click(self):
        """Demonstrate automatic mouse clicking"""
        if not self.control_active:
            self.control_active = True
            self.start_session("Auto Click Demo")
            self.auto_click_btn.config(text="⏹️ Stop Demo", bg='#e74c3c')
            self.update_status("Auto click demo running...", '#f39c12')
            
            # Start demo in separate thread
            threading.Thread(target=self.auto_click_loop, daemon=True).start()
        else:
            self.stop_all()
            
    def auto_click_loop(self):
        """Auto click demonstration loop"""
        try:
            # Get current mouse position
            start_x, start_y = pyautogui.position()
            
            # Demo pattern: move in a square and click at corners
            positions = [
                (start_x + 100, start_y),
                (start_x + 100, start_y + 100),
                (start_x, start_y + 100),
                (start_x, start_y)
            ]
            
            step = 0
            while self.control_active:
                pos = positions[step % len(positions)]
                
                # Move to position
                pyautogui.moveTo(pos[0], pos[1], duration=1)
                self.update_status(f"Moving to position {step + 1}/4", '#f39c12')
                
                if not self.control_active:
                    break
                    
                # Click
                pyautogui.click()
                self.update_status(f"Clicked at position {step + 1}/4", '#27ae60')
                
                step += 1
                time.sleep(1)
                
                if step >= 8:  # Stop after 2 complete cycles
                    break
                    
        except Exception as e:
            messagebox.showerror("Error", f"Auto click error: {str(e)}")
        finally:
            self.stop_all()
            
    def stop_all(self):
        """Stop all operations"""
        self.control_active = False
        self.end_session()
        self.update_status("Ready", '#27ae60')
        
        # Reset button states
        self.keyboard_btn.config(text="⌨️ Keyboard Mouse Control", bg='#3498db')
        self.auto_click_btn.config(text="🖱️ Auto Click Demo", bg='#e74c3c')
        
    def on_closing(self):
        """Handle window closing"""
        self.stop_all()
        self.root.destroy()

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = BasicMouseControlApp(root)
    
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.eval('tk::PlaceWindow . center')
    
    root.mainloop()

if __name__ == "__main__":
    main()
