import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { useCamera } from '../../hooks/useCamera';

const StudentRegistration = () => {
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    name: '',
    studentId: '',
    email: '',
    class: '',
    department: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [capturedSamples, setCapturedSamples] = useState(0);
  const [isCapturing, setIsCapturing] = useState(false);
  
  const { registerStudent } = useAuth();
  const navigate = useNavigate();
  const {
    videoRef,
    isActive: cameraActive,
    error: cameraError,
    startCamera,
    stopCamera,
    captureImage
  } = useCamera();

  const totalSamples = 120;

  useEffect(() => {
    return () => {
      stopCamera();
    };
  }, []);

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleNextStep = async () => {
    if (step === 1) {
      if (!formData.name || !formData.studentId || !formData.email) {
        setError('Please fill in all required fields');
        return;
      }
      setError('');
      setStep(2);
    } else if (step === 2) {
      try {
        await startCamera();
        setStep(3);
      } catch (error) {
        setError('Failed to start camera. Please check permissions.');
      }
    }
  };

  const handleStartCapture = async () => {
    if (!cameraActive) return;
    
    setIsCapturing(true);
    setCapturedSamples(0);
    
    const captureInterval = setInterval(async () => {
      try {
        const imageBlob = await captureImage();
        setCapturedSamples(prev => {
          const newCount = prev + 1;
          
          if (newCount >= totalSamples) {
            clearInterval(captureInterval);
            setIsCapturing(false);
            setTimeout(() => {
              handleCompleteRegistration();
            }, 500);
          }
          
          return newCount;
        });
        
        await sendImageToAPI(imageBlob, capturedSamples + 1);
      } catch (error) {
        console.error('Capture error:', error);
      }
    }, 200);

    setTimeout(() => {
      if (capturedSamples < totalSamples) {
        clearInterval(captureInterval);
        setIsCapturing(false);
      }
    }, totalSamples * 200 + 1000);
  };

  const sendImageToAPI = async (imageBlob, sampleNumber) => {
    try {
      const formDataForAPI = new FormData();
      formDataForAPI.append('image', imageBlob, `sample-${sampleNumber}.jpg`);
      formDataForAPI.append('studentId', formData.studentId);
      formDataForAPI.append('sampleNumber', sampleNumber);
      formDataForAPI.append('studentName', formData.name); // Add exact student name

      await fetch('/api/student/face-sample', {
        method: 'POST',
        body: formDataForAPI
      });
    } catch (error) {
      console.log('API unavailable, storing locally');
      // Store locally with exact name
      const existingUsers = JSON.parse(localStorage.getItem('registeredUsers') || '[]');
      const existingUserIndex = existingUsers.findIndex(u => u.studentId === formData.studentId);
      
      if (existingUserIndex === -1) {
        existingUsers.push({
          id: Date.now(),
          name: formData.name, // Store exact name
          studentId: formData.studentId,
          email: formData.email,
          class: formData.class,
          department: formData.department,
          registrationDate: new Date().toISOString()
        });
        localStorage.setItem('registeredUsers', JSON.stringify(existingUsers));
      }
    }
  };

  const handleCompleteRegistration = async () => {
    setLoading(true);
    try {
      const studentData = {
        ...formData,
        id: Date.now(),
        faceSamples: capturedSamples,
        registrationComplete: true,
        registrationDate: new Date().toISOString()
      };

      // Save to localStorage with exact name
      const existingUsers = JSON.parse(localStorage.getItem('registeredUsers') || '[]');
      const existingIndex = existingUsers.findIndex(u => u.studentId === formData.studentId);
      
      if (existingIndex >= 0) {
        existingUsers[existingIndex] = studentData;
      } else {
        existingUsers.push(studentData);
      }
      
      localStorage.setItem('registeredUsers', JSON.stringify(existingUsers));

      try {
        await registerStudent(studentData);
      } catch (error) {
        console.log('Auth registration failed, but data saved locally');
      }
      
      stopCamera();
      navigate('/student/dashboard', { 
        state: { registrationComplete: true, studentData } 
      });
    } catch (error) {
      setError('Registration failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const progressPercentage = (capturedSamples / totalSamples) * 100;

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%)',
      padding: '20px'
    }}>
      <div className="container" style={{ maxWidth: '600px', margin: '0 auto' }}>
        <div className="card">
          <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
            <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>🎓</div>
            <h1 style={{ color: '#333', marginBottom: '0.5rem' }}>
              Student Registration
            </h1>
            <p style={{ color: '#666' }}>
              Step {step} of 3: {
                step === 1 ? 'Personal Information' :
                step === 2 ? 'Camera Setup' :
                'Face Training'
              }
            </p>
          </div>

          {error && (
            <div className="alert alert-error">
              {error}
            </div>
          )}

          {step === 1 && (
            <form onSubmit={(e) => { e.preventDefault(); handleNextStep(); }}>
              <div className="form-group">
                <label className="form-label">Full Name *</label>
                <input
                  type="text"
                  name="name"
                  value={formData.name}
                  onChange={handleInputChange}
                  className="form-input"
                  required
                  placeholder="Enter your full name"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Student ID *</label>
                <input
                  type="text"
                  name="studentId"
                  value={formData.studentId}
                  onChange={handleInputChange}
                  className="form-input"
                  required
                  placeholder="Enter your student ID"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Email *</label>
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  className="form-input"
                  required
                  placeholder="Enter your email"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Class</label>
                <input
                  type="text"
                  name="class"
                  value={formData.class}
                  onChange={handleInputChange}
                  className="form-input"
                  placeholder="Enter your class"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Department</label>
                <input
                  type="text"
                  name="department"
                  value={formData.department}
                  onChange={handleInputChange}
                  className="form-input"
                  placeholder="Enter your department"
                />
              </div>

              <button
                type="submit"
                className="btn btn-primary"
                style={{ width: '100%', marginBottom: '1rem' }}
              >
                Next: Setup Camera
              </button>
            </form>
          )}

          {step === 2 && (
            <div style={{ textAlign: 'center' }}>
              <div className="alert alert-info">
                <strong>Camera Setup Required</strong><br />
                We need to access your camera to capture face training data. 
                Please allow camera permissions when prompted.
              </div>

              {cameraError && (
                <div className="alert alert-error">
                  {cameraError}
                </div>
              )}

              <div style={{ marginBottom: '2rem' }}>
                <h3 style={{ color: '#333', marginBottom: '1rem' }}>
                  Training Instructions
                </h3>
                <ul style={{ textAlign: 'left', color: '#666', lineHeight: 1.8 }}>
                  <li>Ensure good lighting on your face</li>
                  <li>Look directly at the camera</li>
                  <li>Keep your face centered in the frame</li>
                  <li>We'll capture {totalSamples} training samples automatically</li>
                  <li>The process takes about 24 seconds</li>
                </ul>
              </div>

              <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
                <button
                  onClick={() => setStep(1)}
                  className="btn"
                  style={{
                    background: '#f8f9fa',
                    color: '#333',
                    border: '2px solid #e9ecef'
                  }}
                >
                  ← Back
                </button>
                <button
                  onClick={handleNextStep}
                  className="btn btn-success"
                >
                  Start Camera
                </button>
              </div>
            </div>
          )}

          {step === 3 && (
            <div>
              <div className="camera-container" style={{ marginBottom: '1.5rem' }}>
                {cameraActive ? (
                  <>
                    <video
                      ref={videoRef}
                      className="camera-feed"
                      autoPlay
                      playsInline
                      muted
                      style={{
                        display: 'block',
                        width: '100%',
                        height: 'auto',
                        maxHeight: '480px',
                        objectFit: 'cover'
                      }}
                    />
                    <div className="camera-overlay">
                      <div style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center'
                      }}>
                        <span>
                          {isCapturing ? '🔴 Capturing...' : '📷 Ready'}
                        </span>
                        <span>
                          {capturedSamples}/{totalSamples} samples
                        </span>
                      </div>
                    </div>
                  </>
                ) : (
                  <div style={{
                    height: '300px',
                    background: '#f8f9fa',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#666'
                  }}>
                    Loading camera...
                  </div>
                )}
              </div>

              <div className="progress-container">
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginBottom: '0.5rem'
                }}>
                  <span style={{ fontWeight: '600' }}>Training Progress</span>
                  <span>{progressPercentage.toFixed(0)}%</span>
                </div>
                <div className="progress-bar">
                  <div 
                    className="progress-fill"
                    style={{ width: `${progressPercentage}%` }}
                  />
                </div>
                <p style={{ 
                  margin: '0.5rem 0 0 0', 
                  fontSize: '0.9rem', 
                  color: '#666' 
                }}>
                  {capturedSamples} of {totalSamples} face samples captured
                </p>
              </div>

              {!isCapturing && capturedSamples < totalSamples && (
                <div style={{ textAlign: 'center', marginTop: '1.5rem' }}>
                  <button
                    onClick={handleStartCapture}
                    className="btn btn-success"
                    style={{ fontSize: '1.1rem' }}
                    disabled={!cameraActive}
                  >
                    📸 Start Face Training
                  </button>
                </div>
              )}

              {loading && (
                <div className="alert alert-info" style={{ marginTop: '1rem' }}>
                  <strong>Completing Registration...</strong><br />
                  Please wait while we process your data.
                </div>
              )}
            </div>
          )}

          <div style={{ textAlign: 'center', marginTop: '2rem' }}>
            <Link 
              to="/" 
              style={{ 
                color: '#56ab2f', 
                textDecoration: 'none',
                fontWeight: '600' 
              }}
            >
              ← Back to Home
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StudentRegistration;