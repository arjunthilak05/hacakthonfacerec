import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { NavigationProvider } from './contexts/NavigationContext';
import LandingPage from './components/LandingPage';
import FacultyLogin from './components/faculty/FacultyLogin';
import FacultyDashboard from './components/faculty/FacultyDashboard';
import FaceRecognition from './components/faculty/FaceRecognition';
import StudentRegistration from './components/student/StudentRegistration';
import StudentDashboard from './components/student/StudentDashboard';
import CameraTest from './components/CameraTest';

function App() {
  return (
    <Router>
      <AuthProvider>
        <NavigationProvider>
          <div className="App">
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/faculty/login" element={<FacultyLogin />} />
              <Route path="/faculty/dashboard" element={<FacultyDashboard />} />
              <Route path="/faculty/recognition" element={<FaceRecognition />} />
              <Route path="/student/register" element={<StudentRegistration />} />
              <Route path="/student/dashboard" element={<StudentDashboard />} />
              <Route path="/camera-test" element={<CameraTest />} />
            </Routes>
          </div>
        </NavigationProvider>
      </AuthProvider>
    </Router>
  );
}

export default App;