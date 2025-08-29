import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const FacultyDashboard = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    totalStudents: 0,
    presentToday: 0,
    attendanceRate: 0,
    lastUpdate: null
  });
  const [recentAttendance, setRecentAttendance] = useState([]);

  useEffect(() => {
    if (!user || user.role !== 'faculty') {
      navigate('/faculty/login');
      return;
    }

    loadDashboardData();
  }, [user, navigate]);

  const loadDashboardData = () => {
    const students = JSON.parse(localStorage.getItem('students') || '[]');
    const attendanceRecords = JSON.parse(localStorage.getItem('attendanceRecords') || '[]');
    
    const today = new Date().toISOString().split('T')[0];
    const todayRecords = attendanceRecords.filter(record => 
      record.timestamp.split('T')[0] === today
    );

    const uniquePresentToday = new Set(todayRecords.map(r => r.id)).size;
    const rate = students.length > 0 ? (uniquePresentToday / students.length) * 100 : 0;

    setStats({
      totalStudents: students.length,
      presentToday: uniquePresentToday,
      attendanceRate: rate,
      lastUpdate: todayRecords.length > 0 ? todayRecords[todayRecords.length - 1].timestamp : null
    });

    setRecentAttendance(attendanceRecords.slice(-10).reverse());
  };

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const exportAttendance = () => {
    const records = JSON.parse(localStorage.getItem('attendanceRecords') || '[]');
    const csv = [
      'Name,ID,Timestamp,Confidence,Status',
      ...records.map(r => `${r.name},${r.id},${r.timestamp},${r.confidence},${r.status}`)
    ].join('\n');
    
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `attendance-${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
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
            Welcome, {user.name || user.username}
          </h1>
          <p style={{ color: 'rgba(255, 255, 255, 0.8)' }}>
            Faculty Dashboard
          </p>
        </div>
        <button
          onClick={handleLogout}
          className="btn btn-danger"
        >
          Logout
        </button>
      </header>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-number">{stats.totalStudents}</div>
          <div className="stat-label">Total Students</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{stats.presentToday}</div>
          <div className="stat-label">Present Today</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{stats.attendanceRate.toFixed(1)}%</div>
          <div className="stat-label">Attendance Rate</div>
        </div>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
        gap: '2rem',
        marginBottom: '2rem'
      }}>
        <div className="card">
          <h2 style={{ marginBottom: '1.5rem', color: '#333' }}>Quick Actions</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <button
              onClick={() => navigate('/faculty/recognition')}
              className="btn btn-primary"
              style={{ width: '100%', fontSize: '1.1rem' }}
            >
              🎥 Start Face Recognition
            </button>
            <button
              onClick={exportAttendance}
              className="btn btn-success"
              style={{ width: '100%' }}
            >
              📊 Export Attendance CSV
            </button>
            <button
              onClick={() => navigate('/student/register')}
              className="btn"
              style={{
                width: '100%',
                background: '#f8f9fa',
                color: '#333',
                border: '2px solid #e9ecef'
              }}
            >
              👤 Register New Student
            </button>
          </div>
        </div>

        <div className="card">
          <h2 style={{ marginBottom: '1.5rem', color: '#333' }}>Recent Attendance</h2>
          {recentAttendance.length > 0 ? (
            <div style={{ maxHeight: '300px', overflowY: 'auto' }}>
              {recentAttendance.map((record, index) => (
                <div
                  key={index}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '0.75rem',
                    borderBottom: '1px solid #e9ecef',
                    background: index % 2 === 0 ? '#f8f9fa' : 'white'
                  }}
                >
                  <div>
                    <div style={{ fontWeight: '600', color: '#333' }}>
                      {record.name}
                    </div>
                    <div style={{ fontSize: '0.9rem', color: '#666' }}>
                      {new Date(record.timestamp).toLocaleString()}
                    </div>
                  </div>
                  <div style={{
                    background: record.confidence > 80 ? '#d4edda' : '#fff3cd',
                    color: record.confidence > 80 ? '#155724' : '#856404',
                    padding: '0.25rem 0.5rem',
                    borderRadius: '12px',
                    fontSize: '0.9rem',
                    fontWeight: '600'
                  }}>
                    {record.confidence}%
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div style={{
              textAlign: 'center',
              padding: '2rem',
              color: '#666'
            }}>
              <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📝</div>
              <p>No attendance records yet.</p>
              <p>Start face recognition to begin tracking.</p>
            </div>
          )}
        </div>
      </div>

      {stats.lastUpdate && (
        <div className="card">
          <p style={{ margin: 0, color: '#666', textAlign: 'center' }}>
            Last updated: {new Date(stats.lastUpdate).toLocaleString()}
          </p>
        </div>
      )}
    </div>
  );
};

export default FacultyDashboard;