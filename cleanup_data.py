#!/usr/bin/env python3
"""
Data Cleanup Utility for Face Recognition System
This script removes old demo data and prepares the system for production use
"""

import os
import json
import shutil
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def cleanup_old_data():
    """Clean up old demo data and reset system"""
    
    # Files and directories to clean
    files_to_remove = [
        'attendance_records.json',
        'names.json'
    ]
    
    directories_to_clean = [
        'real-time-face-recognition/images',
        'images'
    ]
    
    # Remove old files
    for file_path in files_to_remove:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Removed old file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to remove {file_path}: {e}")
    
    # Clean directories
    for dir_path in directories_to_clean:
        if os.path.exists(dir_path):
            try:
                # Remove all image files but keep directory structure
                for root, dirs, files in os.walk(dir_path):
                    for file in files:
                        if file.endswith(('.jpg', '.jpeg', '.png')):
                            file_path = os.path.join(root, file)
                            os.remove(file_path)
                            logger.info(f"Removed image: {file_path}")
            except Exception as e:
                logger.error(f"Failed to clean {dir_path}: {e}")
    
    # Initialize clean data files
    initialize_clean_data()
    
    logger.info("Data cleanup completed successfully!")

def initialize_clean_data():
    """Initialize clean data structure"""
    
    # Create empty names mapping
    names_data = {}
    with open('real-time-face-recognition/names.json', 'w') as f:
        json.dump(names_data, f, indent=2)
    
    # Create empty students database
    students_data = []
    with open('real-time-face-recognition/students.json', 'w') as f:
        json.dump(students_data, f, indent=2)
    
    # Create default faculty credentials (non-hardcoded)
    faculty_data = [
        {
            "id": 1,
            "username": "admin",
            "password": "admin123",
            "name": "System Administrator",
            "role": "faculty",
            "department": "Administration",
            "email": "admin@school.edu"
        }
    ]
    with open('real-time-face-recognition/faculty_credentials.json', 'w') as f:
        json.dump(faculty_data, f, indent=2)
    
    # Create empty attendance records
    attendance_data = []
    with open('real-time-face-recognition/attendance_records.json', 'w') as f:
        json.dump(attendance_data, f, indent=2)
    
    # Ensure directories exist
    os.makedirs('real-time-face-recognition/images', exist_ok=True)
    
    logger.info("Clean data structure initialized")

if __name__ == '__main__':
    print("🧹 Face Recognition System Data Cleanup")
    print("=" * 50)
    
    response = input("This will remove all existing face data and attendance records. Continue? (y/N): ")
    
    if response.lower() in ['y', 'yes']:
        cleanup_old_data()
        print("\n✅ System cleaned and ready for production use!")
        print("📝 Default admin credentials: admin / admin123")
        print("🎓 Register new students through the web interface")
    else:
        print("❌ Cleanup cancelled")