import cv2
import numpy as np
import os
import json
import logging
from datetime import datetime
import time
from firebase_integration import FirebaseFaceRecognition

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FirebaseFaceRecognizer:
    """
    Enhanced face recognizer with Firebase integration
    """
    
    def __init__(self):
        # Initialize Firebase integration
        self.firebase = FirebaseFaceRecognition()
        
        # Load the trained model
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.model_path = "trainer.yml"
        
        if os.path.exists(self.model_path):
            self.recognizer.read(self.model_path)
            logger.info("Face recognition model loaded successfully")
        else:
            logger.error("Model file not found. Please train the model first.")
            raise FileNotFoundError("Model file not found")
        
        # Load face cascade classifier
        self.face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
        
        # Load names mapping
        self.names = self.load_names()
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Recognition settings
        self.confidence_threshold = 50.0
        self.recognition_cooldown = 2.0  # seconds between same person recognition
        self.last_recognition = {}  # Track last recognition time per person
        
        logger.info("Firebase Face Recognizer initialized successfully")
    
    def load_names(self):
        """Load names from names.json file"""
        try:
            with open('names.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning("names.json not found. Using default names.")
            return {"1": "Unknown", "2": "Unknown"}
    
    def capture_frame_for_storage(self, frame):
        """Convert frame to bytes for Firebase Storage"""
        try:
            # Encode frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame)
            return buffer.tobytes()
        except Exception as e:
            logger.error(f"Error encoding frame: {e}")
            return None
    
    def store_recognition_event(self, user_id, name, confidence, frame=None):
        """Store recognition event in Firebase"""
        try:
            # Check cooldown to avoid spam
            current_time = time.time()
            if user_id in self.last_recognition:
                if current_time - self.last_recognition[user_id] < self.recognition_cooldown:
                    return False
            
            # Capture frame for storage
            image_data = None
            if frame is not None:
                image_data = self.capture_frame_for_storage(frame)
            
            # Store in Firebase
            success = self.firebase.store_face_recognition_event(
                user_id=user_id,
                name=name,
                confidence=confidence,
                image_data=image_data,
                location="webcam"
            )
            
            if success:
                self.last_recognition[user_id] = current_time
                logger.info(f"Recognition event stored for {name} (ID: {user_id})")
                return True
            else:
                logger.error(f"Failed to store recognition event for {name}")
                return False
                
        except Exception as e:
            logger.error(f"Error storing recognition event: {e}")
            return False
    
    def run_recognition(self):
        """Run the main face recognition loop"""
        logger.info("Starting Firebase-integrated face recognition system...")
        logger.info("Press 'ESC' to exit.")
        
        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    logger.error("Failed to grab frame")
                    break
                
                # Convert to grayscale for face detection
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Detect faces
                faces = self.face_cascade.detectMultiScale(
                    gray, 
                    scaleFactor=1.1, 
                    minNeighbors=5, 
                    minSize=(30, 30)
                )
                
                # Process each detected face
                for (x, y, w, h) in faces:
                    # Extract face region
                    face_roi = gray[y:y+h, x:x+w]
                    
                    try:
                        # Predict face
                        id, confidence = self.recognizer.predict(face_roi)
                        
                        # Convert confidence (lower is better for LBPH)
                        confidence_percentage = 100 - confidence
                        
                        # Get name
                        name = self.names.get(str(id), "Unknown")
                        
                        # Draw rectangle around face
                        color = (0, 255, 0) if confidence_percentage > self.confidence_threshold else (0, 0, 255)
                        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                        
                        # Display name and confidence
                        label = f"{name} ({confidence_percentage:.1f}%)"
                        cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
                        
                        # Store recognition event if confidence is high enough
                        if confidence_percentage > self.confidence_threshold:
                            self.store_recognition_event(id, name, confidence_percentage, frame)
                        
                    except Exception as e:
                        logger.error(f"Error predicting face: {e}")
                        # Draw rectangle for detected but unrecognized face
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                        cv2.putText(frame, "Unknown", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)
                
                # Display frame
                cv2.imshow('Firebase Face Recognition', frame)
                
                # Check for exit key
                key = cv2.waitKey(1) & 0xFF
                if key == 27:  # ESC key
                    break
                    
        except KeyboardInterrupt:
            logger.info("Face recognition stopped by user")
        except Exception as e:
            logger.error(f"Error in recognition loop: {e}")
        finally:
            self.cleanup()
    
    def get_analytics(self):
        """Get current analytics from Firebase"""
        try:
            analytics = self.firebase.get_user_analytics()
            return analytics
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return {"error": str(e)}
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.cap.release()
            cv2.destroyAllWindows()
            logger.info("Face recognition system cleaned up")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

def main():
    """Main function to run the Firebase face recognizer"""
    try:
        # Test Firebase connection first
        logger.info("Testing Firebase connection...")
        firebase = FirebaseFaceRecognition()
        
        # Get initial analytics
        analytics = firebase.get_user_analytics()
        logger.info(f"Current users in system: {len(analytics.get('users', []))}")
        
        # Initialize and run recognizer
        recognizer = FirebaseFaceRecognizer()
        recognizer.run_recognition()
        
    except Exception as e:
        logger.error(f"Failed to start Firebase face recognizer: {e}")
        print(f"Error: {e}")
        print("Please check your Firebase configuration and internet connection.")

if __name__ == "__main__":
    main()
