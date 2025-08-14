import streamlit as st
import cv2
import numpy as np
from PIL import Image
import os
import time
from database import DatabaseManager
from mouse_controls import VirtualMouseController
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Virtual & Hand Controlled Mouse",
    page_icon="🖱️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database and controller
@st.cache_resource
def init_components():
    db = DatabaseManager()
    controller = VirtualMouseController()
    return db, controller

db, controller = init_components()

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.5rem;
    }
    .status-active {
        color: #28a745;
        font-weight: bold;
    }
    .status-inactive {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("🖱️ Navigation")
page = st.sidebar.selectbox(
    "Choose a feature:",
    ["🏠 Home", "🎛️ Volume Control", "🖱️ Virtual Mouse", "👁️ Eye Control", "📸 Photo Capture", "📊 Analytics", "⚙️ Settings"]
)

# Initialize session state
if 'camera_active' not in st.session_state:
    st.session_state.camera_active = False
if 'current_session_id' not in st.session_state:
    st.session_state.current_session_id = None
if 'frame_count' not in st.session_state:
    st.session_state.frame_count = 0

def start_session(session_type):
    """Start a new session"""
    if st.session_state.current_session_id is None:
        st.session_state.current_session_id = db.start_session(session_type)
        st.success(f"Started {session_type} session!")

def end_session():
    """End current session"""
    if st.session_state.current_session_id is not None:
        db.end_session(st.session_state.current_session_id)
        st.session_state.current_session_id = None
        st.success("Session ended!")

def process_camera_feed(processing_function, session_type):
    """Generic function to process camera feed"""
    if not st.session_state.camera_active:
        if st.button(f"▶️ Start {session_type}", key=f"start_{session_type}"):
            st.session_state.camera_active = True
            start_session(session_type)
            st.rerun()
    else:
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button(f"⏹️ Stop {session_type}", key=f"stop_{session_type}"):
                st.session_state.camera_active = False
                end_session()
                st.rerun()
        
        # Camera feed
        camera_placeholder = st.empty()
        status_placeholder = st.empty()
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            st.error("❌ Cannot access camera. Please check your camera permissions.")
            return
        
        try:
            while st.session_state.camera_active:
                ret, frame = cap.read()
                if not ret:
                    st.error("❌ Failed to capture frame")
                    break
                
                # Process frame based on the selected function
                processed_frame = processing_function(frame)
                
                # Convert BGR to RGB for Streamlit
                rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                
                # Display frame
                camera_placeholder.image(rgb_frame, channels="RGB", use_column_width=True)
                
                # Update status
                st.session_state.frame_count += 1
                status_placeholder.info(f"🔴 Live - Frame: {st.session_state.frame_count}")
                
                time.sleep(0.1)  # Control frame rate
                
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
        finally:
            cap.release()

# HOME PAGE
if page == "🏠 Home":
    st.markdown('<h1 class="main-header">🖱️ Virtual & Hand Controlled Mouse</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; font-size: 1.2rem; margin-bottom: 2rem;">
        Experience the future of computer interaction with AI-powered gesture and eye tracking controls!
    </div>
    """, unsafe_allow_html=True)
    
    # Feature cards
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>🎛️ Volume Control</h3>
            <p>Control your system volume using hand gestures. Pinch your fingers to adjust volume levels intuitively.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>👁️ Eye Control</h3>
            <p>Move your cursor with eye movements and click by blinking. Perfect for hands-free navigation.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>🖱️ Virtual Mouse</h3>
            <p>Use hand tracking to control your mouse cursor. Point with your index finger and pinch to click.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <h3>📸 Photo Capture</h3>
            <p>Capture photos using your webcam with automatic saving and database logging.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick stats
    st.markdown("## 📊 Quick Stats")
    stats = db.get_session_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_sessions = sum([data['count'] for data in stats['session_stats'].values()])
        st.metric("Total Sessions", total_sessions)
    with col2:
        st.metric("Photos Captured", stats['total_photos'])
    with col3:
        if stats['session_stats']:
            avg_duration = np.mean([data['avg_duration'] for data in stats['session_stats'].values()])
            st.metric("Avg Session Duration", f"{avg_duration:.1f}s")
        else:
            st.metric("Avg Session Duration", "0s")
    with col4:
        st.metric("Features Available", "4")

# VOLUME CONTROL PAGE
elif page == "🎛️ Volume Control":
    st.title("🎛️ Hand Gesture Volume Control")
    st.markdown("Control your system volume by adjusting the distance between your thumb and index finger.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 📋 Instructions:")
        st.markdown("""
        - **Volume Up**: Spread your thumb and index finger apart
        - **Volume Down**: Bring your thumb and index finger close together
        - **Exit**: Press ESC or click Stop button
        """)
    
    with col2:
        st.markdown("### 🎯 Tips:")
        st.markdown("""
        - Ensure good lighting
        - Keep hand visible to camera
        - Make clear gestures
        """)
    
    process_camera_feed(controller.volume_control, "Volume Control")

# VIRTUAL MOUSE PAGE
elif page == "🖱️ Virtual Mouse":
    st.title("🖱️ Hand Tracking Mouse Control")
    st.markdown("Control your mouse cursor using hand gestures and finger movements.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 📋 Instructions:")
        st.markdown("""
        - **Move Cursor**: Point with your index finger
        - **Click**: Bring thumb and index finger close together
        - **Exit**: Press ESC or click Stop button
        """)
    
    with col2:
        st.markdown("### 🎯 Tips:")
        st.markdown("""
        - Keep hand steady for precise control
        - Use smooth movements
        - Maintain good lighting
        """)
    
    process_camera_feed(controller.virtual_mouse_control, "Virtual Mouse")

# EYE CONTROL PAGE
elif page == "👁️ Eye Control":
    st.title("👁️ Eye-Controlled Mouse")
    st.markdown("Control your mouse cursor with eye movements and click by blinking.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 📋 Instructions:")
        st.markdown("""
        - **Move Cursor**: Look at where you want the cursor to go
        - **Click**: Blink your left eye
        - **Exit**: Press ESC or click Stop button
        """)
    
    with col2:
        st.markdown("### 🎯 Tips:")
        st.markdown("""
        - Sit at comfortable distance from camera
        - Ensure your face is well-lit
        - Avoid rapid eye movements
        """)
    
    process_camera_feed(controller.eye_controlled_mouse, "Eye Control")

# PHOTO CAPTURE PAGE
elif page == "📸 Photo Capture":
    st.title("📸 Photo Capture")
    st.markdown("Capture photos using your webcam with automatic saving.")
    
    if not st.session_state.camera_active:
        if st.button("📷 Start Camera", key="start_photo"):
            st.session_state.camera_active = True
            start_session("Photo Capture")
            st.rerun()
    else:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("⏹️ Stop Camera", key="stop_photo"):
                st.session_state.camera_active = False
                end_session()
                st.rerun()
        
        with col2:
            capture_photo = st.button("📸 Capture Photo", key="capture_now")
        
        # Camera feed
        camera_placeholder = st.empty()
        status_placeholder = st.empty()
        
        cap = cv2.VideoCapture(0)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                
                if capture_photo:
                    # Save photo
                    filepath = controller.capture_photo(frame)
                    if filepath:
                        file_size = os.path.getsize(filepath)
                        db.save_photo(os.path.basename(filepath), file_size, st.session_state.current_session_id)
                        st.success(f"📸 Photo saved: {os.path.basename(filepath)}")
                
                # Display frame
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                camera_placeholder.image(rgb_frame, channels="RGB", use_column_width=True)
                status_placeholder.info("🔴 Camera Active - Ready to capture!")
            
            cap.release()
    
    # Recent photos
    st.markdown("### 📷 Recent Photos")
    photos = db.get_photos(10)
    if photos:
        for photo in photos:
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.text(photo['filename'])
            with col2:
                st.text(f"{photo['file_size']} bytes")
            with col3:
                st.text(photo['capture_time'][:19])
    else:
        st.info("No photos captured yet.")

# ANALYTICS PAGE
elif page == "📊 Analytics":
    st.title("📊 Usage Analytics")
    
    # Get session data
    sessions = db.get_sessions(100)
    stats = db.get_session_stats()
    
    if sessions:
        # Convert to DataFrame
        df = pd.DataFrame(sessions)
        df['start_time'] = pd.to_datetime(df['start_time'])
        
        # Session type distribution
        st.markdown("### 📈 Session Distribution")
        session_counts = df['session_type'].value_counts()
        fig_pie = px.pie(values=session_counts.values, names=session_counts.index, 
                        title="Sessions by Type")
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # Sessions over time
        st.markdown("### 📅 Sessions Over Time")
        df['date'] = df['start_time'].dt.date
        daily_sessions = df.groupby(['date', 'session_type']).size().reset_index(name='count')
        fig_line = px.line(daily_sessions, x='date', y='count', color='session_type',
                          title="Daily Session Count by Type")
        st.plotly_chart(fig_line, use_container_width=True)
        
        # Duration analysis
        completed_sessions = df[df['status'] == 'completed']
        if not completed_sessions.empty:
            st.markdown("### ⏱️ Session Duration Analysis")
            fig_box = px.box(completed_sessions, x='session_type', y='duration_seconds',
                           title="Session Duration Distribution")
            st.plotly_chart(fig_box, use_container_width=True)
        
        # Recent sessions table
        st.markdown("### 📋 Recent Sessions")
        st.dataframe(df[['session_type', 'start_time', 'duration_seconds', 'status']].head(10))
        
    else:
        st.info("No session data available yet. Start using the features to see analytics!")

# SETTINGS PAGE
elif page == "⚙️ Settings":
    st.title("⚙️ Settings")
    
    # Camera settings
    st.markdown("### 📹 Camera Settings")
    camera_index = st.selectbox("Camera Index", [0, 1, 2], 
                               help="Select camera if you have multiple cameras")
    
    # Detection sensitivity
    st.markdown("### 🎯 Detection Sensitivity")
    detection_confidence = st.slider("Detection Confidence", 0.1, 1.0, 0.7, 0.1)
    tracking_confidence = st.slider("Tracking Confidence", 0.1, 1.0, 0.5, 0.1)
    
    # Database management
    st.markdown("### 🗄️ Database Management")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 View Database Stats"):
            stats = db.get_session_stats()
            st.json(stats)
    
    with col2:
        if st.button("🗑️ Clear Old Sessions"):
            # This would need implementation in DatabaseManager
            st.warning("Feature coming soon!")
    
    # Save settings
    if st.button("💾 Save Settings"):
        db.save_setting("camera_index", str(camera_index))
        db.save_setting("detection_confidence", str(detection_confidence))
        db.save_setting("tracking_confidence", str(tracking_confidence))
        st.success("Settings saved!")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; margin-top: 2rem;">
    🖱️ Virtual & Hand Controlled Mouse | Built with Streamlit, OpenCV, and MediaPipe
</div>
""", unsafe_allow_html=True)