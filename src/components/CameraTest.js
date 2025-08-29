import React, { useState, useRef, useEffect } from 'react';

const CameraTest = () => {
  const [isActive, setIsActive] = useState(false);
  const [error, setError] = useState(null);
  const [stream, setStream] = useState(null);
  const videoRef = useRef(null);

  const startCamera = async () => {
    try {
      setError(null);
      console.log('Starting camera test...');
      
      const constraints = {
        video: {
          width: { ideal: 640, min: 320 },
          height: { ideal: 480, min: 240 },
          facingMode: 'user'
        },
        audio: false
      };

      const mediaStream = await navigator.mediaDevices.getUserMedia(constraints);
      console.log('Stream obtained:', mediaStream);
      
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
        await videoRef.current.play();
        console.log('Video playing');
      }
      
      setStream(mediaStream);
      setIsActive(true);
      
    } catch (err) {
      console.error('Camera error:', err);
      setError(err.message);
    }
  };

  const stopCamera = () => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
    
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    
    setIsActive(false);
    setError(null);
  };

  useEffect(() => {
    return () => {
      stopCamera();
    };
  }, []);

  return (
    <div style={{ padding: '20px', maxWidth: '600px', margin: '0 auto' }}>
      <h2>Camera Test Component</h2>
      
      <div style={{ marginBottom: '20px' }}>
        <button 
          onClick={startCamera} 
          disabled={isActive}
          style={{
            padding: '10px 20px',
            marginRight: '10px',
            backgroundColor: isActive ? '#ccc' : '#007bff',
            color: 'white',
            border: 'none',
            borderRadius: '5px',
            cursor: isActive ? 'not-allowed' : 'pointer'
          }}
        >
          Start Camera
        </button>
        
        <button 
          onClick={stopCamera}
          disabled={!isActive}
          style={{
            padding: '10px 20px',
            backgroundColor: !isActive ? '#ccc' : '#dc3545',
            color: 'white',
            border: 'none',
            borderRadius: '5px',
            cursor: !isActive ? 'not-allowed' : 'pointer'
          }}
        >
          Stop Camera
        </button>
      </div>

      {error && (
        <div style={{ 
          padding: '10px', 
          backgroundColor: '#f8d7da', 
          color: '#721c24', 
          borderRadius: '5px',
          marginBottom: '20px'
        }}>
          Error: {error}
        </div>
      )}

      <div style={{
        border: '2px solid #ddd',
        borderRadius: '10px',
        padding: '20px',
        backgroundColor: '#f8f9fa',
        minHeight: '400px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center'
      }}>
        {isActive ? (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            style={{
              width: '100%',
              height: 'auto',
              maxHeight: '400px',
              borderRadius: '8px',
              border: '2px solid #007bff'
            }}
          />
        ) : (
          <div style={{ textAlign: 'center', color: '#666' }}>
            <div style={{ fontSize: '3rem', marginBottom: '10px' }}>📷</div>
            <p>Camera not active</p>
            <p>Click "Start Camera" to begin</p>
          </div>
        )}
      </div>

      <div style={{ marginTop: '20px', fontSize: '14px', color: '#666' }}>
        <p><strong>Status:</strong> {isActive ? 'Active' : 'Inactive'}</p>
        <p><strong>Stream:</strong> {stream ? 'Connected' : 'Not connected'}</p>
        {videoRef.current && (
          <p><strong>Video Element:</strong> {videoRef.current.videoWidth} x {videoRef.current.videoHeight}</p>
        )}
      </div>
    </div>
  );
};

export default CameraTest;
