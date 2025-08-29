import cv2
import os
import json
import logging
from datetime import datetime
import time
from firebase_integration import FirebaseFaceRecognition

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FirebaseFaceTaker:
    """
    Enhanced face taker with Firebase integration
    """
    
    def __init__(self):
        # Initialize Firebase integration
        self.firebase = FirebaseFaceRecognition()
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Load face cascade classifier
        self.face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
        
        # Create images directory if it doesn't exist
        if not os.path.exists('images'):
            os.makedirs('images')
            logger.info("Created directory: images")
        
        # Load existing names
        self.names = self.load_names()
        
        logger.info("Firebase Face Taker initialized successfully")
    
    def load_names(self):
        """Load existing names from names.json"""
        try:
            with open('names.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_names(self):
        """Save names to names.json"""
        try:
            with open('names.json', 'w') as f:
                json.dump(self.names, f, indent=4)
            logger.info("Names saved to names.json")
        except Exception as e:
            logger.error(f"Error saving names: {e}")
    
    def get_next_user_id(self):
        """Get next available user ID"""
        if not self.names:
            return 1
        return max(int(k) for k in self.names.keys()) + 1
    
    def capture_faces(self, name):
        """Capture face images for training"""
        user_id = self.get_next_user_id()
        
        # Store user data in Firebase
        logger.info(f"Storing user data for {name} (ID: {user_id})")
        self.firebase.store_user_data(user_id, name)
        
        # Add to names mapping
        self.names[str(user_id)] = name
        self.save_names()
        
        logger.info(f"Initializing face capture for {name} (ID: {user_id})")
        logger.info("Look at the camera and wait...")
        
        # Wait a moment for user to prepare
        time.sleep(2)
        
        count = 0
        max_images = 120
        
        try:
            while count < max_images:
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
                
                # Process detected faces
                for (x, y, w, h) in faces:
                    # Draw rectangle around face
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    
                    # Save face image
                    face_img = gray[y:y+h, x:x+w]
                    img_path = f"images/User-{user_id}-{count}.jpg"
                    
                    if cv2.imwrite(img_path, face_img):
                        count += 1
                        logger.info(f"Captured image {count}/{max_images}")
                        
                        # Show count on frame
                        cv2.putText(frame, f"Captured: {count}/{max_images}", 
                                  (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    else:
                        logger.error(f"Failed to save image {count}")
                
                # Display frame
                cv2.imshow('Face Capture', frame)
                
                # Check for exit key
                key = cv2.waitKey(1) & 0xFF
                if key == 27:  # ESC key
                    logger.info("Capture stopped by user")
                    break
                
                # Small delay to control capture rate
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            logger.info("Face capture interrupted by user")
        except Exception as e:
            logger.error(f"Error during face capture: {e}")
        finally:
            self.cap.release()
            cv2.destroyAllWindows()
        
        # Store training data information in Firebase
        if count > 0:
            image_paths = [f"images/User-{user_id}-{i}.jpg" for i in range(count)]
            self.firebase.store_training_data(user_id, name, image_paths)
            logger.info(f"Successfully captured {count} images")
        else:
            logger.warning("No images were captured")
        
        return count
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.cap.release()
            cv2.destroyAllWindows()
            logger.info("Face capture system cleaned up")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

def main():
    """Main function to run the Firebase face taker"""
    try:
        # Test Firebase connection first
        logger.info("Testing Firebase connection...")
        firebase = FirebaseFaceRecognition()
        
        # Get current users
        analytics = firebase.get_user_analytics()
        current_users = len(analytics.get('users', []))
        logger.info(f"Current users in system: {current_users}")
        
        # Initialize face taker
        face_taker = FirebaseFaceTaker()
        
        # Get user input
        print("\n" + "="*50)
        print("FIREBASE-INTEGRATED FACE CAPTURE SYSTEM")
        print("="*50)
        print(f"Current users: {current_users}")
        print("This system will:")
        print("1. Capture 120 face images")
        print("2. Store user data in Firebase")
        print("3. Track training progress")
        print("4. Enable real-time analytics")
        print("="*50)
        
        name = input("\nEnter user name and press <return> --> ").strip()
        
        if not name:
            logger.error("Name cannot be empty")
            return
        
        # Start face capture
        logger.info(f"Starting face capture for: {name}")
        captured_count = face_taker.capture_faces(name)
        
        if captured_count > 0:
            print(f"\n✅ Successfully captured {captured_count} images for {name}")
            print("📊 User data stored in Firebase")
            print("🔄 Ready for training with face_trainer.py")
        else:
            print(f"\n❌ Failed to capture images for {name}")
            
    except Exception as e:
        logger.error(f"Failed to start Firebase face taker: {e}")
        print(f"Error: {e}")
        print("Please check your Firebase configuration and internet connection.")

if __name__ == "__main__":
    main()
