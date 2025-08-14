import cv2
import sys

def test_camera():
    print("Testing camera access...")
    
    # Try to open camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("ERROR: Cannot access camera!")
        return False
    
    print("Camera opened successfully!")
    
    # Test reading a frame
    ret, frame = cap.read()
    if ret:
        print(f"Frame captured successfully! Size: {frame.shape}")
        
        # Show camera feed for 5 seconds
        print("Showing camera feed for 5 seconds... Press 'q' to quit early")
        
        start_time = cv2.getTickCount()
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Add text overlay
            cv2.putText(frame, "Camera Test - Press 'q' to quit", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow('Camera Test', frame)
            
            # Check for quit key or timeout
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
                
            # Auto-quit after 5 seconds
            elapsed = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
            if elapsed > 5:
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print("Camera test completed successfully!")
        return True
    else:
        print("ERROR: Cannot read from camera!")
        cap.release()
        return False

if __name__ == "__main__":
    try:
        success = test_camera()
        if success:
            print("\n✅ Camera is working! You can now run the main application.")
        else:
            print("\n❌ Camera test failed. Please check your camera connection.")
    except Exception as e:
        print(f"\n❌ Error during camera test: {e}")
        print("Make sure OpenCV is properly installed: pip install opencv-python")
