#!/usr/bin/env python3
"""
Startup script for the Face Recognition Application
This script starts both the Python API server and the React frontend
"""

import os
import sys
import subprocess
import threading
import time
import webbrowser
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_requirements():
    """Check if all requirements are met"""
    logger.info("Checking requirements...")
    
    # Check Python packages
    required_packages = ['flask', 'flask_cors', 'cv2', 'numpy', 'PIL']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                __import__('cv2')
            elif package == 'PIL':
                __import__('PIL')
            else:
                __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing Python packages: {', '.join(missing_packages)}")
        logger.info("Install missing packages with: pip install " + " ".join(missing_packages))
        return False
    
    # Check if Node.js is available for React frontend
    try:
        subprocess.run(['node', '--version'], capture_output=True, check=True)
        subprocess.run(['npm', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.warning("Node.js/npm not found. React frontend won't be available.")
        return "python_only"
    
    # Check if React dependencies are installed
    if not os.path.exists('node_modules'):
        logger.info("Installing React dependencies...")
        try:
            subprocess.run(['npm', 'install'], check=True, cwd='.')
            logger.info("React dependencies installed successfully")
        except subprocess.CalledProcessError:
            logger.error("Failed to install React dependencies")
            return "python_only"
    
    return True

def start_api_server():
    """Start the Python API server"""
    logger.info("Starting Python API server...")
    
    # Change to the correct directory
    api_dir = os.path.join(os.getcwd(), 'real-time-face-recognition')
    
    try:
        # Start the API server
        process = subprocess.Popen([
            sys.executable, 'api_server.py'
        ], cwd=api_dir)
        
        logger.info("API server started successfully")
        return process
    except Exception as e:
        logger.error(f"Failed to start API server: {e}")
        return None

def start_react_frontend():
    """Start the React frontend"""
    logger.info("Starting React frontend...")
    
    try:
        # Start the React development server
        process = subprocess.Popen([
            'npm', 'start'
        ], cwd='.')
        
        logger.info("React frontend started successfully")
        return process
    except Exception as e:
        logger.error(f"Failed to start React frontend: {e}")
        return None

def wait_for_server(url, max_attempts=30):
    """Wait for server to be ready"""
    import urllib.request
    
    for attempt in range(max_attempts):
        try:
            urllib.request.urlopen(url, timeout=1)
            return True
        except:
            time.sleep(1)
    
    return False

def main():
    """Main function to start the application"""
    print("🎯 Face Recognition Application Startup")
    print("=" * 50)
    
    # Check requirements
    req_status = check_requirements()
    if req_status is False:
        sys.exit(1)
    
    processes = []
    
    try:
        # Start API server
        api_process = start_api_server()
        if api_process:
            processes.append(api_process)
            
            # Wait for API server to be ready
            logger.info("Waiting for API server to start...")
            if wait_for_server('http://localhost:8000/api/status'):
                logger.info("✅ API server is ready at http://localhost:8000")
            else:
                logger.warning("⚠️  API server might not be ready")
        
        # Start React frontend if available
        if req_status is True:
            react_process = start_react_frontend()
            if react_process:
                processes.append(react_process)
                
                # Wait for React server to be ready
                logger.info("Waiting for React frontend to start...")
                if wait_for_server('http://localhost:3000', max_attempts=60):
                    logger.info("✅ React frontend is ready at http://localhost:3000")
                    
                    # Open browser after a short delay
                    time.sleep(2)
                    webbrowser.open('http://localhost:3000')
                else:
                    logger.warning("⚠️  React frontend might not be ready")
        else:
            logger.info("📱 Frontend not available. You can access the API at http://localhost:5000")
            logger.info("🔧 Or run the Python scripts directly for command-line interface")
        
        print("\n" + "=" * 50)
        print("🚀 Application Started Successfully!")
        print("=" * 50)
        
        if req_status is True:
            print("📱 Frontend: http://localhost:3000")
        print("🔌 API Server: http://localhost:8000")
        print("📝 API Status: http://localhost:8000/api/status")
        print("\n💡 Press Ctrl+C to stop all services")
        print("=" * 50)
        
        # Wait for user to stop
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\n🛑 Shutting down services...")
    
    except KeyboardInterrupt:
        logger.info("\n🛑 Startup interrupted by user")
    
    finally:
        # Clean up processes
        for process in processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except:
                try:
                    process.kill()
                except:
                    pass
        
        logger.info("✅ All services stopped")

if __name__ == '__main__':
    main()