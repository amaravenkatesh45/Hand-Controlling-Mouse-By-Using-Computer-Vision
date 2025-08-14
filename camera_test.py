import cv2
import time

def test_cameras():
    """Test different camera indices to find working camera"""
    print("🎥 Testing Camera Access...")
    
    for i in range(5):  # Test camera indices 0-4
        print(f"\n📹 Testing Camera {i}...")
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✅ Camera {i} is working!")
                print(f"   Resolution: {frame.shape[1]}x{frame.shape[0]}")
                
                # Show camera feed for 3 seconds
                print("   Showing camera feed for 3 seconds...")
                start_time = time.time()
                
                while time.time() - start_time < 3:
                    ret, frame = cap.read()
                    if ret:
                        cv2.imshow(f'Camera {i} Test', frame)
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break
                
                cv2.destroyAllWindows()
                cap.release()
                return i  # Return working camera index
            else:
                print(f"❌ Camera {i} opened but can't read frames")
        else:
            print(f"❌ Camera {i} not available")
        
        cap.release()
    
    print("\n❌ No working cameras found!")
    return None

def main():
    working_camera = test_cameras()
    
    if working_camera is not None:
        print(f"\n🎉 SUCCESS! Use camera index {working_camera}")
        print(f"\n🚀 To run the hand control app with this camera:")
        print(f"   Modify the code to use cv2.VideoCapture({working_camera})")
    else:
        print("\n🔧 TROUBLESHOOTING:")
        print("1. Close all camera apps (Zoom, Teams, Camera app)")
        print("2. Check Windows camera permissions")
        print("3. Restart your computer")
        print("4. Try running as administrator")

if __name__ == "__main__":
    main()
