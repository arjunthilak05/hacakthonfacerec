# 🎯 Face Recognition Attendance System

A modern, full-stack face recognition application with React frontend and Python backend for automated attendance tracking.

![Demo](real-time-face-recognition/media/gif.gif)

## ✨ Features

### 📱 Frontend (React)
- **Landing Page**: Role selection with beautiful gradient designs
- **Faculty Portal**: 
  - Professional login interface
  - Dashboard with real-time statistics
  - Live face recognition with camera feed
  - Attendance export (CSV)
- **Student Portal**:
  - 3-step registration process
  - Progressive face training (30 samples)
  - Personal attendance dashboard
  - Registration status tracking

### 🔧 Backend (Python)
- **Real-time Face Recognition**: OpenCV-based with confidence scoring
- **Dynamic Configuration**: JSON-based settings that can be modified at runtime
- **API Endpoints**: RESTful API for frontend integration
- **Fallback Modes**: Demo mode when API is unavailable
- **Auto-training**: Automatic model retraining when new faces are added

### 🎥 Recognition Features
- Live camera feed with overlay detection
- Real-time recognition (2-second intervals)  
- Confidence scoring with visual indicators
- Auto attendance marking for high-confidence detections
- Duplicate prevention (5-minute cooldown)
- CSV export functionality

## 🚀 Quick Start

### Option 1: One-Command Startup (Recommended)
```bash
python start_app.py
```
This will:
- Check all requirements
- Install React dependencies if needed  
- Start both API server and React frontend
- Open your browser automatically

### Option 2: Manual Setup

#### Backend Setup
```bash
cd real-time-face-recognition
pip install -r requirements.txt
python api_server.py
```

#### Frontend Setup (separate terminal)
```bash
npm install
npm start
```

## 📋 Requirements

### Python Dependencies
- flask>=2.0.0
- flask-cors>=3.0.0  
- opencv-python>=4.5.0
- opencv-contrib-python>=4.5.0
- numpy>=1.21.0
- pillow>=8.0.0
- pyyaml>=5.4.0

### Node.js Dependencies
- react>=18.2.0
- react-dom>=18.2.0
- react-router-dom>=6.3.0

## 🏗️ Project Structure

```
face/
├── src/                          # React frontend source
│   ├── components/
│   │   ├── faculty/             # Faculty portal components
│   │   └── student/             # Student registration/dashboard
│   ├── contexts/                # React contexts (Auth, Navigation)
│   └── hooks/                   # Custom hooks (Camera, Recognition)
├── real-time-face-recognition/  # Python backend
│   ├── src/
│   │   ├── settings/            # Dynamic configuration system
│   │   ├── face_recognizer.py   # Core recognition logic
│   │   ├── face_taker.py        # Image capture for training
│   │   └── face_trainer.py      # Model training
│   ├── api_server.py            # Flask API server
│   └── images/                  # Training images storage
├── start_app.py                 # One-command startup script
└── README.md                    # This file
```

## ⚙️ Configuration

All settings are stored in `real-time-face-recognition/config.json` and can be modified:

```json
{
    "camera": {
        "index": 0,
        "width": 640,
        "height": 480,
        "fps": 30
    },
    "face_detection": {
        "scale_factor": 1.3,
        "min_neighbors": 5,
        "confidence_threshold": 100
    },
    "training": {
        "samples_needed": 30,
        "auto_retrain": true
    },
    "recognition": {
        "recognition_interval": 2000,
        "attendance_threshold": 70,
        "duplicate_prevention": 300
    }
}
```

## 📖 Usage Guide

### For Faculty
1. Visit http://localhost:3000
2. Click "Faculty Portal"  
3. Login with: `admin` / `admin`
4. Use dashboard to:
   - Start face recognition
   - View real-time attendance
   - Export CSV reports

### For Students  
1. Visit http://localhost:3000
2. Click "Student Registration"
3. Complete 3-step registration:
   - Enter personal details
   - Allow camera access
   - Complete face training (30 samples)
4. View your attendance dashboard

## 🔌 API Endpoints

- `GET /api/status` - System status
- `POST /api/recognize` - Face recognition
- `POST /api/student/register` - Student registration  
- `POST /api/student/face-sample` - Save training samples
- `POST /api/train` - Train recognition model
- `GET/POST /api/attendance` - Attendance records
- `POST /api/faculty/login` - Faculty authentication

## 🎨 UI Features

- **Responsive Design**: Mobile-friendly interface
- **Progressive Web App**: Works offline with service worker
- **Real-time Updates**: Live camera feed and statistics
- **Touch Optimized**: Works great on tablets and phones
- **Accessibility**: WCAG compliant with proper ARIA labels
- **Error Handling**: Graceful fallbacks and user feedback

## 🔧 Troubleshooting

### Camera Issues
- Ensure camera permissions are granted
- Check if camera is being used by another application
- Try different camera indices in settings (0, 1, 2, etc.)

### Recognition Issues  
- Ensure good lighting conditions
- Face should be clearly visible and centered
- Train with multiple angles and expressions
- Retrain model if recognition accuracy is poor

### Performance Issues
- Reduce camera resolution in settings
- Increase recognition interval
- Close other applications using camera/CPU

## 🚧 Development

### Adding New Features
1. Backend: Add endpoints in `api_server.py`
2. Frontend: Create components in `src/components/`
3. Update configuration in `src/settings/settings.py`

### Custom Training
```bash
cd real-time-face-recognition
python src/face_taker.py    # Capture training images
python src/face_trainer.py  # Train the model
python src/face_recognizer.py  # Test recognition
```

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section above
2. Review the console logs for error messages  
3. Ensure all requirements are properly installed
4. Try the demo mode if API is not working

---

Made with ❤️ using React, Python, OpenCV, and Flask