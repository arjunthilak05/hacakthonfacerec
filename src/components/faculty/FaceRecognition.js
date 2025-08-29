import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { useCamera } from '../../hooks/useCamera';
import { useFaceRecognition } from '../../hooks/useFaceRecognition';

const FaceRecognition = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const {
    videoRef,
    isActive: cameraActive,
    error: cameraError,
    startCamera,
    stopCamera
  } = useCamera();
  
  const {
    isRecognizing,
    detectedFaces,
    recognitionStats,
    startRecognition,
    stopRecognition,
    exportAttendance
  } = useFaceRecognition();

  const [sessionStartTime, setSessionStartTime] = useState(null);
  const [sessionDuration, setSessionDuration] = useState(0);

  useEffect(() => {
    if (!user || user.role !== 'faculty') {
      navigate('/faculty/login');
      return;
    }
  }, [user, navigate]);

  useEffect(() => {
    let interval;
    if (sessionStartTime) {
      interval = setInterval(() => {
        setSessionDuration(Math.floor((Date.now() - sessionStartTime) / 1000));
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [sessionStartTime]);

  const handleStartRecognition = async () => {
    try {
      await startCamera();
      setSessionStartTime(Date.now());
      
      setTimeout(() => {
        if (videoRef.current) {
          startRecognition(videoRef.current);
        }
      }, 1000);
    } catch (error) {
      console.error('Failed to start recognition:', error);
    }
  };

  const handleStopRecognition = () => {
    stopRecognition();
    stopCamera();
    setSessionStartTime(null);
    setSessionDuration(0);
  };

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  if (!user) return null;

  return (
    <div className="container">
      <header style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '2rem',
        flexWrap: 'wrap',
        gap: '1rem'
      }}>
        <div>
          <h1 style={{ color: 'white', marginBottom: '0.5rem' }}>
            Face Recognition
          </h1>
          <p style={{ color: 'rgba(255, 255, 255, 0.8)' }}>
            Real-time attendance tracking
          </p>
        </div>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button
            onClick={() => navigate('/faculty/dashboard')}
            className="btn"
            style={{
              background: 'rgba(255, 255, 255, 0.2)',
              color: 'white',
              border: '2px solid rgba(255, 255, 255, 0.3)'
            }}
          >
            ← Dashboard
          </button>
          <button
            onClick={exportAttendance}
            className="btn btn-success"
          >
            📊 Export CSV
          </button>
        </div>
      </header>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '2rem'
      }}>
        <div className="stat-card">
          <div className="stat-number">{recognitionStats.totalChecks}</div>
          <div className="stat-label">Total Checks</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{recognitionStats.successfulRecognitions}</div>
          <div className="stat-label">Successful</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{recognitionStats.uniquePersons.size}</div>
          <div className="stat-label">Unique Persons</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{formatDuration(sessionDuration)}</div>
          <div className="stat-label">Session Time</div>
        </div>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))',
        gap: '2rem'
      }}>
        <div className="card">
          <h2 style={{ marginBottom: '1.5rem', color: '#333' }}>Camera Feed</h2>
          
          <div className="camera-container">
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
                      {isRecognizing ? '🔴 Recording' : '⏸️ Ready'}
                    </span>
                    <span>
                      {detectedFaces.length} face(s) detected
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
                color: '#666',
                flexDirection: 'column'
              }}>
                <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>📷</div>
                <p>Camera not active</p>
                {cameraError && (
                  <p style={{ color: '#dc3545', marginTop: '0.5rem' }}>
                    {cameraError}
                  </p>
                )}
              </div>
            )}
          </div>

          <div style={{
            display: 'flex',
            gap: '1rem',
            marginTop: '1rem',
            justifyContent: 'center'
          }}>
            {!isRecognizing ? (
              <button
                onClick={handleStartRecognition}
                className="btn btn-success"
                style={{ fontSize: '1.1rem' }}
              >
                🎥 Start Recognition
              </button>
            ) : (
              <button
                onClick={handleStopRecognition}
                className="btn btn-danger"
                style={{ fontSize: '1.1rem' }}
              >
                🛑 Stop Recognition
              </button>
            )}
          </div>
        </div>

        <div className="card">
          <h2 style={{ marginBottom: '1.5rem', color: '#333' }}>Detected Faces</h2>
          
          {detectedFaces.length > 0 ? (
            <div style={{ maxHeight: '400px', overflowY: 'auto' }}>
              {detectedFaces.map((face, index) => (
                <div
                  key={index}
                  style={{
                    padding: '1rem',
                    border: '2px solid #e9ecef',
                    borderRadius: '8px',
                    marginBottom: '1rem',
                    background: face.confidence > 80 ? '#d4edda' : '#fff3cd'
                  }}
                >
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    marginBottom: '0.5rem'
                  }}>
                    <h3 style={{ margin: 0, color: '#333' }}>
                      {face.name || 'Unknown'}
                    </h3>
                    <span style={{
                      background: face.confidence > 80 ? '#155724' : '#856404',
                      color: 'white',
                      padding: '0.25rem 0.5rem',
                      borderRadius: '12px',
                      fontSize: '0.9rem',
                      fontWeight: '600'
                    }}>
                      {face.confidence?.toFixed(1)}%
                    </span>
                  </div>
                  
                  <div className="confidence-indicator">
                    <span style={{ fontSize: '0.9rem', color: '#666' }}>
                      Confidence:
                    </span>
                    <div className="confidence-bar">
                      <div 
                        className="confidence-fill"
                        style={{ width: `${face.confidence || 0}%` }}
                      />
                    </div>
                  </div>
                  
                  <div style={{
                    fontSize: '0.8rem',
                    color: '#666',
                    marginTop: '0.5rem'
                  }}>
                    Detected: {face.timestamp ? new Date(face.timestamp).toLocaleTimeString() : 'Now'}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div style={{
              textAlign: 'center',
              padding: '3rem 1rem',
              color: '#666'
            }}>
              <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>👤</div>
              <p>No faces detected</p>
              <p style={{ fontSize: '0.9rem' }}>
                {isRecognizing ? 'Looking for faces...' : 'Start recognition to detect faces'}
              </p>
            </div>
          )}
        </div>
      </div>

      {isRecognizing && (
        <div className="card" style={{ marginTop: '2rem' }}>
          <div className="alert alert-info">
            <strong>Recognition Active:</strong> The system is checking for faces every 2 seconds. 
            Attendance will be automatically recorded for recognized faces with confidence above 70%.
          </div>
        </div>
      )}
    </div>
  );
};

export default FaceRecognition;