import firebase_admin
from firebase_admin import credentials, firestore, storage, auth
import pyrebase
import json
import datetime
import logging
from typing import Dict, List, Optional
import cv2
import numpy as np
from PIL import Image
import io

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FirebaseFaceRecognition:
    """
    Firebase integration for face recognition system
    """
    
    def __init__(self):
        # Firebase configuration from your web app
        self.firebase_config = {
            "apiKey": "AIzaSyC_6krn8_t8hZo8EdOhpZr5-srsRX8Onpg",
            "authDomain": "saiuhack.firebaseapp.com",
            "databaseURL": "https://saiuhack-default-rtdb.firebaseio.com",
            "projectId": "saiuhack",
            "storageBucket": "saiuhack.firebasestorage.app",
            "messagingSenderId": "1042984617086",
            "appId": "1:1042984617086:web:99be6c7749cc882cbec42f",
            "measurementId": "G-JGS4P70B9G"
        }
        
        # Initialize Firebase Admin SDK
        try:
            # Try to initialize with default credentials
            firebase_admin.initialize_app()
            logger.info("Firebase Admin SDK initialized with default credentials")
        except ValueError:
            # If already initialized, get the app
            logger.info("Firebase Admin SDK already initialized")
        
        # Initialize Firestore
        self.db = firestore.client()
        
        # Initialize Pyrebase for real-time database
        self.firebase = pyrebase.initialize_app(self.firebase_config)
        self.realtime_db = self.firebase.database()
        
        # Initialize Storage
        self.storage_bucket = self.firebase.storage()
        
        logger.info("Firebase integration initialized successfully")
    
    def store_user_data(self, user_id: int, name: str, face_encoding: np.ndarray = None) -> bool:
        """
        Store user data in Firestore
        """
        try:
            user_data = {
                "user_id": user_id,
                "name": name,
                "created_at": datetime.datetime.now(),
                "last_updated": datetime.datetime.now(),
                "face_encodings_count": 0,
                "is_active": True
            }
            
            # Store in Firestore
            self.db.collection('users').document(str(user_id)).set(user_data)
            
            # Store in Realtime Database
            self.realtime_db.child("users").child(str(user_id)).set({
                "name": name,
                "created_at": str(datetime.datetime.now()),
                "is_active": True
            })
            
            logger.info(f"User data stored successfully for {name} (ID: {user_id})")
            return True
            
        except Exception as e:
            logger.error(f"Error storing user data: {e}")
            return False
    
    def store_face_recognition_event(self, user_id: int, name: str, confidence: float, 
                                   image_data: bytes = None, location: str = "unknown") -> bool:
        """
        Store face recognition events in Firebase
        """
        try:
            event_data = {
                "user_id": user_id,
                "name": name,
                "confidence": confidence,
                "timestamp": datetime.datetime.now(),
                "location": location,
                "event_type": "face_recognition"
            }
            
            # Store in Firestore
            self.db.collection('recognition_events').add(event_data)
            
            # Store in Realtime Database for real-time updates
            event_ref = self.realtime_db.child("recognition_events").push({
                "user_id": user_id,
                "name": name,
                "confidence": confidence,
                "timestamp": str(datetime.datetime.now()),
                "location": location,
                "event_type": "face_recognition"
            })
            
            # Store image in Firebase Storage if provided
            if image_data:
                image_path = f"recognition_images/{user_id}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                self.storage_bucket.child(image_path).put(image_data)
                
                # Update event with image URL
                image_url = self.storage_bucket.child(image_path).get_url(None)
                self.db.collection('recognition_events').document(event_ref['name']).update({
                    "image_url": image_url
                })
            
            logger.info(f"Face recognition event stored for {name} with confidence {confidence}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing recognition event: {e}")
            return False
    
    def store_training_data(self, user_id: int, name: str, image_paths: List[str]) -> bool:
        """
        Store training data information in Firebase
        """
        try:
            training_data = {
                "user_id": user_id,
                "name": name,
                "training_images_count": len(image_paths),
                "training_date": datetime.datetime.now(),
                "status": "completed"
            }
            
            # Store in Firestore
            self.db.collection('training_data').document(str(user_id)).set(training_data)
            
            # Store in Realtime Database
            self.realtime_db.child("training_data").child(str(user_id)).set({
                "name": name,
                "training_images_count": len(image_paths),
                "training_date": str(datetime.datetime.now()),
                "status": "completed"
            })
            
            logger.info(f"Training data stored for {name} with {len(image_paths)} images")
            return True
            
        except Exception as e:
            logger.error(f"Error storing training data: {e}")
            return False
    
    def get_user_analytics(self, user_id: int = None) -> Dict:
        """
        Get analytics data for users
        """
        try:
            if user_id:
                # Get specific user analytics
                user_doc = self.db.collection('users').document(str(user_id)).get()
                if user_doc.exists:
                    user_data = user_doc.to_dict()
                    
                    # Get recognition events for this user
                    events = self.db.collection('recognition_events').where('user_id', '==', user_id).stream()
                    recognition_count = len(list(events))
                    
                    return {
                        "user": user_data,
                        "recognition_count": recognition_count
                    }
                else:
                    return {"error": "User not found"}
            else:
                # Get all users analytics
                users = self.db.collection('users').stream()
                users_data = []
                
                for user in users:
                    user_dict = user.to_dict()
                    user_dict['id'] = user.id
                    users_data.append(user_dict)
                
                return {"users": users_data}
                
        except Exception as e:
            logger.error(f"Error getting user analytics: {e}")
            return {"error": str(e)}
    
    def get_real_time_updates(self, callback_function):
        """
        Set up real-time listener for recognition events
        """
        try:
            def stream_handler(message):
                if message['event'] == 'put':
                    data = message['data']
                    callback_function(data)
            
            # Listen to recognition events
            self.realtime_db.child("recognition_events").stream(stream_handler)
            logger.info("Real-time listener set up successfully")
            
        except Exception as e:
            logger.error(f"Error setting up real-time listener: {e}")
    
    def update_user_status(self, user_id: int, is_active: bool) -> bool:
        """
        Update user active status
        """
        try:
            # Update in Firestore
            self.db.collection('users').document(str(user_id)).update({
                "is_active": is_active,
                "last_updated": datetime.datetime.now()
            })
            
            # Update in Realtime Database
            self.realtime_db.child("users").child(str(user_id)).update({
                "is_active": is_active,
                "last_updated": str(datetime.datetime.now())
            })
            
            logger.info(f"User {user_id} status updated to active: {is_active}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating user status: {e}")
            return False
    
    def cleanup_old_data(self, days_old: int = 30) -> bool:
        """
        Clean up old recognition events
        """
        try:
            cutoff_date = datetime.datetime.now() - datetime.timedelta(days=days_old)
            
            # Get old events from Firestore
            old_events = self.db.collection('recognition_events').where('timestamp', '<', cutoff_date).stream()
            
            deleted_count = 0
            for event in old_events:
                event.reference.delete()
                deleted_count += 1
            
            logger.info(f"Cleaned up {deleted_count} old recognition events")
            return True
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
            return False

# Example usage and test functions
def test_firebase_connection():
    """
    Test Firebase connection and basic functionality
    """
    try:
        firebase = FirebaseFaceRecognition()
        
        # Test storing user data
        success = firebase.store_user_data(1, "Test User")
        print(f"User data storage test: {'SUCCESS' if success else 'FAILED'}")
        
        # Test getting analytics
        analytics = firebase.get_user_analytics()
        print(f"Analytics test: {'SUCCESS' if 'users' in analytics else 'FAILED'}")
        
        print("Firebase connection test completed successfully!")
        return True
        
    except Exception as e:
        print(f"Firebase connection test failed: {e}")
        return False

if __name__ == "__main__":
    # Run test if module is executed directly
    test_firebase_connection()
