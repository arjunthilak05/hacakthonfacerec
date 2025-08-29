#!/usr/bin/env python3
"""
Firebase Face Recognition Demo
This script demonstrates the Firebase integration capabilities
"""

import sys
import os
import time
from datetime import datetime

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from firebase_integration import FirebaseFaceRecognition
    print("✅ Firebase integration module imported successfully")
except ImportError as e:
    print(f"❌ Error importing Firebase integration: {e}")
    print("Please ensure all dependencies are installed:")
    print("pip install -r requirements_firebase.txt")
    sys.exit(1)

def demo_firebase_integration():
    """Demonstrate Firebase integration features"""
    
    print("\n" + "="*60)
    print("🔥 FIREBASE FACE RECOGNITION DEMO")
    print("="*60)
    
    try:
        # Initialize Firebase
        print("\n1. 🔌 Initializing Firebase connection...")
        firebase = FirebaseFaceRecognition()
        print("   ✅ Firebase connection established")
        
        # Test user data storage
        print("\n2. 👤 Testing user data storage...")
        test_user_id = 999
        test_user_name = "Demo User"
        
        success = firebase.store_user_data(test_user_id, test_user_name)
        if success:
            print(f"   ✅ User '{test_user_name}' stored successfully")
        else:
            print(f"   ❌ Failed to store user '{test_user_name}'")
        
        # Test analytics
        print("\n3. 📊 Testing analytics...")
        analytics = firebase.get_user_analytics()
        if 'users' in analytics:
            user_count = len(analytics['users'])
            print(f"   ✅ Analytics working - {user_count} users in system")
        else:
            print("   ⚠️  Analytics limited - using fallback mode")
        
        # Test recognition event storage
        print("\n4. 📸 Testing recognition event storage...")
        success = firebase.store_face_recognition_event(
            user_id=test_user_id,
            name=test_user_name,
            confidence=95.5,
            location="demo"
        )
        if success:
            print("   ✅ Recognition event stored successfully")
        else:
            print("   ❌ Failed to store recognition event")
        
        # Test training data storage
        print("\n5. 🎯 Testing training data storage...")
        test_image_paths = ["demo_image_1.jpg", "demo_image_2.jpg"]
        success = firebase.store_training_data(test_user_id, test_user_name, test_image_paths)
        if success:
            print("   ✅ Training data stored successfully")
        else:
            print("   ❌ Failed to store training data")
        
        print("\n" + "="*60)
        print("🎉 DEMO COMPLETED SUCCESSFULLY!")
        print("="*60)
        
        # Show next steps
        print("\n🚀 Next Steps:")
        print("1. Run: python src/firebase_face_taker.py")
        print("2. Run: python src/face_trainer.py")
        print("3. Run: python src/firebase_face_recognizer.py")
        print("\n📚 For more information, see: FIREBASE_README.md")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Check internet connection")
        print("2. Verify Firebase configuration")
        print("3. Check Firebase security rules")
        return False

def show_system_status():
    """Show current system status"""
    
    print("\n📋 SYSTEM STATUS")
    print("-" * 40)
    
    # Check required files
    required_files = [
        "src/firebase_integration.py",
        "src/firebase_face_taker.py", 
        "src/firebase_face_recognizer.py",
        "trainer.yml",
        "names.json"
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
    
    # Check Firebase configuration
    print(f"\n🔧 Firebase Project: saiu hack")
    print(f"🌐 Database: saiu hack-default-rtdb.firebaseio.com")
    print(f"💾 Storage: saiu hack.firebasestorage.app")

def main():
    """Main demo function"""
    
    print("🎭 Firebase Face Recognition System Demo")
    print("This demo will test the Firebase integration capabilities")
    
    # Show system status
    show_system_status()
    
    # Ask user if they want to continue
    response = input("\n🤔 Would you like to run the Firebase demo? (y/n): ").strip().lower()
    
    if response in ['y', 'yes']:
        success = demo_firebase_integration()
        if success:
            print("\n🎊 Demo completed! Your Firebase integration is working.")
        else:
            print("\n⚠️  Demo completed with some issues. Check the logs above.")
    else:
        print("\n👋 Demo skipped. You can run it later with: python demo_firebase.py")
    
    print("\n" + "="*60)
    print("🔗 Firebase Console: https://console.firebase.google.com/project/saiu hack")
    print("📖 Documentation: FIREBASE_README.md")
    print("="*60)

if __name__ == "__main__":
    main()
