"""
Configuration settings for the face recognition system
"""
import os
import json

# Configuration file for persistent settings
CONFIG_FILE = 'config.json'

def load_config():
    """Load configuration from file or create default"""
    default_config = {
        'camera': {
            'index': 0,  # Default camera (0 is usually built-in webcam)
            'width': 640,
            'height': 480,
            'fps': 30
        },
        'face_detection': {
            'scale_factor': 1.3,
            'min_neighbors': 5,
            'min_size': [30, 30],
            'confidence_threshold': 100
        },
        'training': {
            'samples_needed': 30,  # Reduced for better UX in demo
            'auto_retrain': True,
            'backup_models': True
        },
        'paths': {
            'image_dir': 'images',
            'cascade_file': 'haarcascade_frontalface_default.xml',
            'names_file': 'names.json',
            'trainer_file': 'trainer.yml',
            'backup_dir': 'backups'
        },
        'api': {
            'port': 5000,
            'host': '0.0.0.0',
            'debug': True
        },
        'recognition': {
            'recognition_interval': 2000,  # milliseconds
            'attendance_threshold': 70,    # confidence percentage
            'duplicate_prevention': 300,   # seconds before allowing re-recognition
            'max_recognition_distance': 200
        }
    }
    
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                # Merge with defaults to ensure all keys exist
                for key in default_config:
                    if key not in config:
                        config[key] = default_config[key]
                    elif isinstance(default_config[key], dict):
                        for subkey in default_config[key]:
                            if subkey not in config[key]:
                                config[key][subkey] = default_config[key][subkey]
                return config
        else:
            save_config(default_config)
            return default_config
    except Exception as e:
        print(f"Error loading config: {e}")
        return default_config

def save_config(config):
    """Save configuration to file"""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=4)
    except Exception as e:
        print(f"Error saving config: {e}")

# Load current configuration
_config = load_config()

# Export settings as individual dictionaries for backward compatibility
CAMERA = _config['camera']
FACE_DETECTION = _config['face_detection']
TRAINING = _config['training']
PATHS = _config['paths']
API = _config['api']
RECOGNITION = _config['recognition']

# Convert min_size back to tuple for OpenCV compatibility
FACE_DETECTION['min_size'] = tuple(FACE_DETECTION['min_size'])

def update_setting(section, key, value):
    """Update a specific setting and save to file"""
    global _config, CAMERA, FACE_DETECTION, TRAINING, PATHS, API, RECOGNITION
    
    if section in _config and key in _config[section]:
        _config[section][key] = value
        save_config(_config)
        
        # Update the global variables
        if section == 'camera':
            CAMERA[key] = value
        elif section == 'face_detection':
            FACE_DETECTION[key] = value
            if key == 'min_size':
                FACE_DETECTION[key] = tuple(value)
        elif section == 'training':
            TRAINING[key] = value
        elif section == 'paths':
            PATHS[key] = value
        elif section == 'api':
            API[key] = value
        elif section == 'recognition':
            RECOGNITION[key] = value
        
        return True
    return False

def get_all_settings():
    """Get all current settings"""
    return _config.copy()

def reset_to_defaults():
    """Reset all settings to defaults"""
    global _config
    _config = load_config.__defaults__[0]  # Get default config
    save_config(_config)
    return _config
