# 🖱️ Virtual & Hand Controlled Mouse Web App

A modern web application built with Streamlit that provides AI-powered gesture and eye tracking controls for computer interaction.

## ✨ Features

- **🎛️ Volume Control**: Control system volume using hand gestures
- **🖱️ Virtual Mouse**: Hand tracking mouse cursor control
- **👁️ Eye Control**: Eye movement and blink-based mouse control
- **📸 Photo Capture**: Webcam photo capture with database storage
- **📊 Analytics**: Usage statistics and session tracking
- **🗄️ Database**: SQLite database for session and photo management

## 🚀 Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

3. **Open Browser**: The app will automatically open at `http://localhost:8501`

## 📋 Requirements

- Python 3.7+
- Webcam/Camera access
- Windows/Mac/Linux

## 🎯 Usage Instructions

### Volume Control
- Spread thumb and index finger apart for volume up
- Bring fingers close together for volume down

### Virtual Mouse
- Point with index finger to move cursor
- Pinch thumb and index finger to click

### Eye Control
- Look where you want the cursor to move
- Blink left eye to click

### Photo Capture
- Click "Start Camera" and then "Capture Photo"
- Photos are saved in `captured_photos/` folder

## 🛠️ Technologies Used

- **Streamlit**: Web application framework
- **OpenCV**: Computer vision processing
- **MediaPipe**: Hand and face tracking
- **SQLite**: Database for session tracking
- **Plotly**: Interactive analytics charts
- **PyAutoGUI**: System control integration

## 📊 Features Overview

The web app includes:
- Real-time camera feed processing
- Session tracking and analytics
- Photo management system
- Settings configuration
- Beautiful, responsive UI

## 🔧 Troubleshooting

- **Camera not working**: Check camera permissions
- **Hand tracking issues**: Ensure good lighting
- **Performance issues**: Close other camera applications

## 📈 Analytics

Track your usage with built-in analytics:
- Session duration by feature type
- Daily usage patterns
- Photo capture statistics
- Performance metrics