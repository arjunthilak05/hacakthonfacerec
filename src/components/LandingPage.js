import React from 'react';
import { useNavigate } from 'react-router-dom';

const LandingPage = () => {
  const navigate = useNavigate();

  const features = [
    {
      icon: '🎯',
      title: 'Real-time Recognition',
      description: 'Advanced facial recognition with live camera feed and instant detection'
    },
    {
      icon: '📊',
      title: 'Attendance Tracking',
      description: 'Automated attendance marking with detailed statistics and reports'
    },
    {
      icon: '🔒',
      title: 'Secure & Private',
      description: 'Local processing with secure data handling and privacy protection'
    },
    {
      icon: '📱',
      title: 'Mobile Friendly',
      description: 'Touch-optimized interface that works seamlessly on all devices'
    }
  ];

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '20px'
    }}>
      <div className="container">
        <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <h1 style={{
            fontSize: '3.5rem',
            color: 'white',
            marginBottom: '1rem',
            fontWeight: 'bold'
          }}>
            Face Recognition System
          </h1>
          <p style={{
            fontSize: '1.5rem',
            color: 'rgba(255, 255, 255, 0.9)',
            marginBottom: '3rem'
          }}>
            Advanced attendance tracking with real-time facial recognition
          </p>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '2rem',
          marginBottom: '3rem'
        }}>
          {features.map((feature, index) => (
            <div key={index} className="card" style={{
              textAlign: 'center',
              transform: 'translateY(0)',
              transition: 'transform 0.3s ease'
            }}>
              <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>
                {feature.icon}
              </div>
              <h3 style={{ marginBottom: '1rem', color: '#333' }}>
                {feature.title}
              </h3>
              <p style={{ color: '#666', lineHeight: 1.6 }}>
                {feature.description}
              </p>
            </div>
          ))}
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '2rem',
          maxWidth: '800px',
          margin: '0 auto'
        }}>
          <div className="card" style={{
            textAlign: 'center',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white'
          }}>
            <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>👨‍🏫</div>
            <h2 style={{ marginBottom: '1rem' }}>Faculty Portal</h2>
            <p style={{ marginBottom: '2rem', opacity: 0.9 }}>
              Manage attendance, view statistics, and control face recognition systems
            </p>
            <button
              className="btn btn-primary"
              style={{
                background: 'white',
                color: '#667eea',
                width: '100%',
                fontSize: '1.1rem'
              }}
              onClick={() => navigate('/faculty/login')}
            >
              Faculty Login
            </button>
          </div>

          <div className="card" style={{
            textAlign: 'center',
            background: 'linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%)',
            color: 'white'
          }}>
            <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>🎓</div>
            <h2 style={{ marginBottom: '1rem' }}>Student Registration</h2>
            <p style={{ marginBottom: '2rem', opacity: 0.9 }}>
              Register for face recognition and track your attendance history
            </p>
            <button
              className="btn btn-primary"
              style={{
                background: 'white',
                color: '#56ab2f',
                width: '100%',
                fontSize: '1.1rem'
              }}
              onClick={() => navigate('/student/register')}
            >
              Register Now
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LandingPage;