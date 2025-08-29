import warnings
warnings.filterwarnings('ignore', category=UserWarning)

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import json
import os
import logging
from datetime import datetime
import base64
from PIL import Image
import io
from src.settings.settings import CAMERA, FACE_DETECTION, PATHS, TRAINING

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='../build', static_url_path='')
CORS(app)

# Global variables for face recognition
recognizer = None
face_cascade = None
names_data = {}

def initialize_recognition_system():
    """Initialize the face recognition system"""
    global recognizer, face_cascade, names_data
    
    try:
        # Load face recognizer
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        if os.path.exists(PATHS['trainer_file']):
            recognizer.read(PATHS['trainer_file'])
            logger.info("Face recognizer model loaded successfully")
        else:
            logger.warning("No trained model found")
        
        # Load face cascade
        face_cascade = cv2.CascadeClassifier(PATHS['cascade_file'])
        if face_cascade.empty():
            logger.error("Failed to load face cascade classifier")
            return False
            
        # Load names
        load_names()
        
        return True
    except Exception as e:
        logger.error(f"Error initializing recognition system: {e}")
        return False

def load_names():
    """Load names from JSON file"""
    global names_data
    try:
        if os.path.exists(PATHS['names_file']):
            with open(PATHS['names_file'], 'r') as f:
                content = f.read().strip()
                if content:
                    names_data = json.loads(content)
                    logger.info(f"Loaded {len(names_data)} names")
        else:
            names_data = {}
    except Exception as e:
        logger.error(f"Error loading names: {e}")
        names_data = {}

def save_names():
    """Save names to JSON file"""
    global names_data
    try:
        with open(PATHS['names_file'], 'w') as f:
            json.dump(names_data, f, indent=4, ensure_ascii=False)
        logger.info("Names saved successfully")
    except Exception as e:
        logger.error(f"Error saving names: {e}")

@app.route('/')
def serve():
    """Serve the React app"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/status')
def get_status():
    """Get system status"""
    return jsonify({
        'status': 'online',
        'recognition_ready': recognizer is not None and face_cascade is not None,
        'total_faces': len(names_data),
        'camera_settings': CAMERA,
        'face_detection_settings': FACE_DETECTION
    })

@app.route('/api/settings', methods=['GET', 'POST'])
def handle_settings():
    """Get or update system settings"""
    if request.method == 'GET':
        return jsonify({
            'camera': CAMERA,
            'face_detection': FACE_DETECTION,
            'training': TRAINING,
            'paths': PATHS
        })
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            # Update settings (in a real app, you'd save these to a config file)
            if 'camera' in data:
                CAMERA.update(data['camera'])
            if 'face_detection' in data:
                FACE_DETECTION.update(data['face_detection'])
            if 'training' in data:
                TRAINING.update(data['training'])
                
            return jsonify({'message': 'Settings updated successfully'})
        except Exception as e:
            return jsonify({'error': str(e)}), 400

@app.route('/api/recognize', methods=['POST'])
def recognize_faces():
    """Recognize faces in uploaded image"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        if not recognizer or not face_cascade:
            return jsonify({'error': 'Recognition system not initialized'}), 503
            
        # Read image
        image_file = request.files['image']
        image_data = image_file.read()
        
        # Convert to OpenCV format
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({'error': 'Invalid image format'}), 400
            
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=FACE_DETECTION['scale_factor'],
            minNeighbors=FACE_DETECTION['min_neighbors'],
            minSize=FACE_DETECTION['min_size']
        )
        
        recognized_faces = []
        
        for (x, y, w, h) in faces:
            # Recognize face
            face_roi = gray[y:y+h, x:x+w]
            id, confidence = recognizer.predict(face_roi)
            
            # Convert confidence to percentage (lower is better)
            confidence_percentage = max(0, 100 - confidence)
            
            if confidence <= 100:  # Threshold for recognition
                name = names_data.get(str(id), "Unknown")
                # If name is still Unknown, check if we can find it in student records
                if name == "Unknown" or name == f"Unknown (ID: {id})":
                    try:
                        students_file = 'students.json'
                        if os.path.exists(students_file):
                            with open(students_file, 'r') as f:
                                students = json.load(f)
                                for student in students:
                                    if student.get('id') == id:
                                        name = student.get('name', 'Unknown')
                                        # Update names_data for future use
                                        names_data[str(id)] = name
                                        save_names()
                                        break
                    except Exception as e:
                        logger.error(f"Error loading student data: {e}")
                
                # Only add if we have a valid name (not Unknown)
                if name and name != "Unknown":
                    recognized_faces.append({
                        'id': int(id),
                        'name': name,  # Use exact name from registration
                        'confidence': round(confidence_percentage, 1),
                        'x': int(x),
                        'y': int(y),
                        'width': int(w),
                        'height': int(h)
                    })
        
        return jsonify({
            'faces': recognized_faces,
            'total_detected': len(faces),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Recognition error: {e}")
        return jsonify({'error': 'Recognition failed'}), 500

@app.route('/api/student/register', methods=['POST'])
def register_student():
    """Register a new student"""
    try:
        data = request.get_json()
        
        required_fields = ['name', 'studentId', 'email']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Generate new face ID
        face_id = get_next_face_id()
        
        # Save student name mapping with exact name from registration
        names_data[str(face_id)] = data['name']  # Use exact name as provided
        save_names()
        
        # Also save full student data for reference
        students_file = 'students.json'
        try:
            if os.path.exists(students_file):
                with open(students_file, 'r') as f:
                    students = json.load(f)
            else:
                students = []
        except:
            students = []
        
        student_data = {
            'id': face_id,
            'name': data['name'],  # Exact name from form
            'studentId': data['studentId'],
            'email': data['email'],
            'class': data.get('class', ''),
            'department': data.get('department', ''),
            'registrationDate': datetime.now().isoformat()
        }
        
        students.append(student_data)
        
        with open(students_file, 'w') as f:
            json.dump(students, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Registered new student: {data['name']} (ID: {face_id})")
        return jsonify(student_data)
        
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({'error': 'Registration failed'}), 500

def get_next_face_id():
    """Get the next available face ID"""
    try:
        if not os.path.exists(PATHS['image_dir']):
            os.makedirs(PATHS['image_dir'])
            return 1
            
        user_ids = []
        for filename in os.listdir(PATHS['image_dir']):
            if filename.startswith('Users-'):
                try:
                    number = int(filename.split('-')[1])
                    user_ids.append(number)
                except (IndexError, ValueError):
                    continue
                    
        return max(user_ids + [0]) + 1
    except Exception as e:
        logger.error(f"Error getting face ID: {e}")
        return len(names_data) + 1

@app.route('/api/student/face-sample', methods=['POST'])
def save_face_sample():
    """Save face training sample"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        student_id = request.form.get('studentId')
        sample_number = request.form.get('sampleNumber', '1')
        student_name = request.form.get('studentName', '')
        
        if not student_id:
            return jsonify({'error': 'Student ID required'}), 400
        
        # Get face ID for this student - look up by student ID first
        face_id = None
        try:
            students_file = 'students.json'
            if os.path.exists(students_file):
                with open(students_file, 'r') as f:
                    students = json.load(f)
                    for student in students:
                        if str(student.get('studentId')) == str(student_id):
                            face_id = student.get('id')
                            # Update names_data with exact name
                            if student_name:
                                names_data[str(face_id)] = student_name
                            else:
                                names_data[str(face_id)] = student.get('name')
                            save_names()
                            break
        except Exception as e:
            logger.error(f"Error loading students: {e}")
        
        if not face_id:
            face_id = get_next_face_id()
            if student_name:
                names_data[str(face_id)] = student_name
                save_names()
        
        # Save image
        image_file = request.files['image']
        filename = f"Users-{face_id}-{sample_number}.jpg"
        filepath = os.path.join(PATHS['image_dir'], filename)
        
        # Process and save image
        image_data = image_file.read()
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is not None:
            # Convert to grayscale and detect face
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
            
            if len(faces) > 0:
                # Save the largest face
                (x, y, w, h) = max(faces, key=lambda face: face[2] * face[3])
                face_img = gray[y:y+h, x:x+w]
                cv2.imwrite(filepath, face_img)
                
                return jsonify({
                    'message': 'Face sample saved',
                    'filename': filename,
                    'face_detected': True,
                    'student_name': names_data.get(str(face_id), 'Unknown')
                })
            else:
                return jsonify({
                    'message': 'No face detected in sample',
                    'face_detected': False
                }), 400
        else:
            return jsonify({'error': 'Invalid image format'}), 400
            
    except Exception as e:
        logger.error(f"Face sample save error: {e}")
        return jsonify({'error': 'Failed to save face sample'}), 500

@app.route('/api/train', methods=['POST'])
def train_model():
    """Train the face recognition model"""
    try:
        from src.face_trainer import get_images_and_labels
        
        # Get training data
        faces, ids = get_images_and_labels(PATHS['image_dir'])
        
        if not faces or not ids:
            return jsonify({'error': 'No training data found'}), 400
        
        # Train the model
        global recognizer
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(faces, np.array(ids))
        
        # Save the model
        recognizer.write(PATHS['trainer_file'])
        
        unique_faces = len(np.unique(ids))
        total_samples = len(faces)
        
        logger.info(f"Model trained with {unique_faces} faces and {total_samples} samples")
        
        return jsonify({
            'message': 'Model trained successfully',
            'unique_faces': unique_faces,
            'total_samples': total_samples
        })
        
    except Exception as e:
        logger.error(f"Training error: {e}")
        return jsonify({'error': 'Training failed'}), 500

@app.route('/api/attendance', methods=['GET', 'POST'])
def handle_attendance():
    """Handle attendance records"""
    attendance_file = 'attendance_records.json'
    
    if request.method == 'GET':
        try:
            if os.path.exists(attendance_file):
                with open(attendance_file, 'r') as f:
                    records = json.load(f)
            else:
                records = []
            
            # Filter by date if provided
            date_filter = request.args.get('date')
            if date_filter:
                records = [r for r in records if r['timestamp'].startswith(date_filter)]
            
            return jsonify({'records': records})
            
        except Exception as e:
            logger.error(f"Error loading attendance: {e}")
            return jsonify({'error': 'Failed to load attendance'}), 500
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            # Load existing records
            if os.path.exists(attendance_file):
                with open(attendance_file, 'r') as f:
                    records = json.load(f)
            else:
                records = []
            
            # Add new record
            record = {
                'id': data.get('id'),
                'name': data.get('name'),
                'timestamp': data.get('timestamp', datetime.now().isoformat()),
                'confidence': data.get('confidence'),
                'status': data.get('status', 'present')
            }
            
            records.append(record)
            
            # Save records
            with open(attendance_file, 'w') as f:
                json.dump(records, f, indent=2)
            
            return jsonify({'message': 'Attendance recorded', 'record': record})
            
        except Exception as e:
            logger.error(f"Error saving attendance: {e}")
            return jsonify({'error': 'Failed to save attendance'}), 500

@app.route('/api/faculty/login', methods=['POST'])
def faculty_login():
    """Faculty login endpoint"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # Load faculty credentials from file
        faculty_file = 'faculty_credentials.json'
        faculty_users = []
        
        try:
            if os.path.exists(faculty_file):
                with open(faculty_file, 'r') as f:
                    faculty_users = json.load(f)
        except Exception as e:
            logger.error(f"Error loading faculty credentials: {e}")
        
        # If no faculty file exists, create default credentials
        if not faculty_users:
            faculty_users = [
                {
                    'id': 1,
                    'username': 'admin',
                    'password': 'admin',
                    'name': 'System Administrator',
                    'role': 'faculty',
                    'department': 'Administration'
                }
            ]
            
            try:
                with open(faculty_file, 'w') as f:
                    json.dump(faculty_users, f, indent=2)
            except Exception as e:
                logger.error(f"Error creating faculty file: {e}")
        
        # Check credentials
        for faculty in faculty_users:
            if faculty.get('username') == username and faculty.get('password') == password:
                return jsonify({
                    'id': faculty.get('id'),
                    'username': username,
                    'name': faculty.get('name'),
                    'role': faculty.get('role', 'faculty'),
                    'department': faculty.get('department', ''),
                    'token': f'faculty-token-{datetime.now().year}'
                })
        
        return jsonify({'error': 'Invalid credentials'}), 401
            
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500

if __name__ == '__main__':
    logger.info("Starting Face Recognition API Server...")
    
    # Initialize recognition system
    if initialize_recognition_system():
        logger.info("Recognition system initialized successfully")
    else:
        logger.warning("Recognition system initialization failed - running in limited mode")
    
    # Create necessary directories
    os.makedirs(PATHS['image_dir'], exist_ok=True)
    
    app.run(host='0.0.0.0', port=8000, debug=True)