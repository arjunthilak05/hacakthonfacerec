# Firebase-Integrated Face Recognition System

This enhanced version of the real-time face recognition system integrates with **Firebase** to provide cloud-based data storage, real-time analytics, and enhanced user management capabilities.

## 🚀 Features

### Core Face Recognition
- Real-time face detection and recognition
- Multi-person support with confidence scoring
- Training data management
- High-accuracy LBPH algorithm

### Firebase Integration
- **Cloud Storage**: Store recognition images and user data
- **Firestore Database**: Structured data storage for users and events
- **Realtime Database**: Live updates and real-time analytics
- **User Analytics**: Track recognition patterns and system usage
- **Event Logging**: Complete audit trail of all recognition events

## 🔧 Installation

### 1. Install Dependencies
```bash
# Install Firebase-specific requirements
pip install -r requirements_firebase.txt

# Or install core requirements
pip install -r requirements.txt
```

### 2. Firebase Configuration
The system is pre-configured with your Firebase project:
- **Project ID**: `saiuhack`
- **Database**: `saiuhack-default-rtdb.firebaseio.com`
- **Storage**: `saiuhack.firebasestorage.app`

## 📱 Usage

### 1. Capture Face Data (Firebase-Enhanced)
```bash
python src/firebase_face_taker.py
```
**Features:**
- Captures 120 training images
- Stores user data in Firebase
- Tracks training progress
- Real-time user analytics

### 2. Train the Model
```bash
python src/face_trainer.py
```
**Features:**
- Processes training images
- Creates recognition model
- Updates Firebase with training status

### 3. Run Face Recognition (Firebase-Enhanced)
```bash
python src/firebase_face_recognizer.py
```
**Features:**
- Real-time face recognition
- Automatic event logging to Firebase
- Image storage in cloud
- Real-time analytics dashboard

## 🗄️ Firebase Data Structure

### Collections

#### Users Collection
```json
{
  "user_id": "1",
  "name": "John Doe",
  "created_at": "2025-08-29T11:54:55.868Z",
  "last_updated": "2025-08-29T11:54:55.868Z",
  "face_encodings_count": 120,
  "is_active": true
}
```

#### Recognition Events Collection
```json
{
  "user_id": 1,
  "name": "John Doe",
  "confidence": 95.5,
  "timestamp": "2025-08-29T11:58:42.633Z",
  "location": "webcam",
  "event_type": "face_recognition",
  "image_url": "https://storage.googleapis.com/..."
}
```

#### Training Data Collection
```json
{
  "user_id": 1,
  "name": "John Doe",
  "training_images_count": 120,
  "training_date": "2025-08-29T11:58:21.260Z",
  "status": "completed"
}
```

## 📊 Analytics & Monitoring

### Real-Time Dashboard
- Live recognition events
- User activity tracking
- System performance metrics
- Recognition confidence trends

### Data Insights
- Recognition frequency by user
- Time-based activity patterns
- System usage statistics
- Training data quality metrics

## 🔐 Security Features

- **Authentication**: Firebase Auth integration ready
- **Data Privacy**: Configurable data retention policies
- **Access Control**: Role-based permissions support
- **Audit Trail**: Complete event logging

## 🛠️ Configuration

### Firebase Settings
All Firebase configuration is centralized in `src/firebase_integration.py`:

```python
self.firebase_config = {
    "apiKey": "your-api-key",
    "authDomain": "your-domain.firebaseapp.com",
    "databaseURL": "https://your-project.firebaseio.com",
    "projectId": "your-project-id",
    "storageBucket": "your-bucket.appspot.com",
    "messagingSenderId": "your-sender-id",
    "appId": "your-app-id",
    "measurementId": "your-measurement-id"
}
```

### Recognition Settings
```python
# In firebase_face_recognizer.py
self.confidence_threshold = 50.0  # Minimum confidence for recognition
self.recognition_cooldown = 2.0   # Seconds between same person recognition
```

## 📈 Performance Features

- **Cooldown System**: Prevents spam recognition events
- **Image Compression**: Optimized storage and bandwidth
- **Batch Processing**: Efficient data uploads
- **Caching**: Local data caching for performance

## 🔄 Workflow

1. **Setup**: Install dependencies and configure Firebase
2. **Capture**: Use `firebase_face_taker.py` to capture training data
3. **Train**: Run `face_trainer.py` to create recognition model
4. **Recognize**: Use `firebase_face_recognizer.py` for real-time recognition
5. **Monitor**: View analytics and events in Firebase console

## 🚨 Troubleshooting

### Common Issues

#### Firebase Connection Error
```bash
# Check internet connection
ping google.com

# Verify Firebase configuration
python src/firebase_integration.py
```

#### Camera Access Issues
```bash
# Check camera permissions
ls -la /dev/video*

# Test camera with simple script
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera:', cap.isOpened())"
```

#### Model Loading Error
```bash
# Ensure trainer.yml exists
ls -la trainer.yml

# Retrain if needed
python src/face_trainer.py
```

## 📚 API Reference

### FirebaseFaceRecognition Class
```python
# Initialize
firebase = FirebaseFaceRecognition()

# Store user data
firebase.store_user_data(user_id, name)

# Store recognition event
firebase.store_face_recognition_event(user_id, name, confidence, image_data)

# Get analytics
analytics = firebase.get_user_analytics()

# Real-time updates
firebase.get_real_time_updates(callback_function)
```

## 🌟 Advanced Features

### Custom Analytics
```python
# Get user-specific analytics
user_analytics = firebase.get_user_analytics(user_id=1)

# Set up real-time listeners
def handle_recognition(data):
    print(f"New recognition: {data}")

firebase.get_real_time_updates(handle_recognition)
```

### Data Management
```python
# Update user status
firebase.update_user_status(user_id=1, is_active=False)

# Clean up old data
firebase.cleanup_old_data(days_old=30)
```

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review Firebase console logs
3. Check Python error logs
4. Verify Firebase project configuration

## 🔄 Migration from Original System

The Firebase integration is **backward compatible** with the original system:

- Original scripts still work: `face_taker.py`, `face_trainer.py`, `face_recognizer.py`
- New Firebase scripts provide enhanced functionality
- Gradual migration supported
- No data loss during transition

---

**Built with ❤️ using OpenCV, Firebase, and Python**
