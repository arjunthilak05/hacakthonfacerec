import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';

const StudentDashboard = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [studentData, setStudentData] = useState(null);
  const [attendanceRecords, setAttendanceRecords] = useState([]);
  const [stats, setStats] = useState({
    totalDays: 0,
    presentDays: 0,
    attendanceRate: 0,
    lastAttendance: null
  });

  useEffect(() => {
    if (location.state?.registrationComplete) {
      setStudentData(location.state.studentData);
    } else {
      const stored = localStorage.getItem('studentData');
      if (stored) {
        setStudentData(JSON.parse(stored));
      }
    }
    
    loadAttendanceData();
  }, [location.state]);

  const loadAttendanceData = () => {
    const records = JSON.parse(localStorage.getItem('attendanceRecords') || '[]');
    const studentId = studentData?.studentId || location.state?.studentData?.studentId;
    
    if (studentId) {
      const studentRecords = records.filter(record => 
        record.id?.toString() === studentId?.toString() || 
        record.studentId?.toString() === studentId?.toString()
      );
      
      setAttendanceRecords(studentRecords.slice(-20).reverse());
      
      const uniqueDays = new Set(studentRecords.map(r => 
        r.timestamp.split('T')[0]
      )).size;
      
      const totalPossibleDays = Math.max(uniqueDays, 1);
      const rate = (uniqueDays / totalPossibleDays) * 100;
      
      setStats({
        totalDays: totalPossibleDays,
        presentDays: uniqueDays,
        attendanceRate: rate,
        lastAttendance: studentRecords.length > 0 ? studentRecords[studentRecords.length - 1].timestamp : null
      });
    }
  };

  const currentStudent = studentData || location.state?.studentData;

  if (!currentStudent) {
    return (
      <div style={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px'
      }}>
        <div className="card" style={{ textAlign: 'center' }}>
          <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>❌</div>
          <h2 style={{ color: '#333', marginBottom: '1rem' }}>No Student Data</h2>
          <p style={{ color: '#666', marginBottom: '2rem' }}>
            Please complete registration first.
          </p>
          <Link to="/student/register" className="btn btn-primary">
            Go to Registration
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%)',
      padding: '20px'
    }}>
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
              Welcome, {currentStudent.name}
            </h1>
            <p style={{ color: 'rgba(255, 255, 255, 0.8)' }}>
              Student ID: {currentStudent.studentId}
            </p>
          </div>
          <Link to="/" className="btn" style={{
            background: 'rgba(255, 255, 255, 0.2)',
            color: 'white',
            border: '2px solid rgba(255, 255, 255, 0.3)'
          }}>
            ← Home
          </Link>
        </header>

        {location.state?.registrationComplete && (
          <div className="alert alert-success" style={{ marginBottom: '2rem' }}>
            <strong>Registration Complete! 🎉</strong><br />
            Your face has been successfully trained with {currentStudent.faceSamples || 30} samples. 
            You can now be recognized by the attendance system.
          </div>
        )}

        <div className="stats-grid">
          <div className="stat-card" style={{
            background: 'linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%)'
          }}>
            <div className="stat-number">{stats.presentDays}</div>
            <div className="stat-label">Days Present</div>
          </div>
          <div className="stat-card" style={{
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
          }}>
            <div className="stat-number">{stats.attendanceRate.toFixed(1)}%</div>
            <div className="stat-label">Attendance Rate</div>
          </div>
          <div className="stat-card" style={{
            background: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)'
          }}>
            <div className="stat-number">{attendanceRecords.length}</div>
            <div className="stat-label">Total Records</div>
          </div>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))',
          gap: '2rem'
        }}>
          <div className="card">
            <h2 style={{ marginBottom: '1.5rem', color: '#333' }}>Student Information</h2>
            <div style={{ display: 'grid', gap: '1rem' }}>
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                padding: '0.75rem',
                background: '#f8f9fa',
                borderRadius: '8px'
              }}>
                <strong>Name:</strong>
                <span>{currentStudent.name}</span>
              </div>
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                padding: '0.75rem',
                background: '#f8f9fa',
                borderRadius: '8px'
              }}>
                <strong>Student ID:</strong>
                <span>{currentStudent.studentId}</span>
              </div>
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                padding: '0.75rem',
                background: '#f8f9fa',
                borderRadius: '8px'
              }}>
                <strong>Email:</strong>
                <span>{currentStudent.email}</span>
              </div>
              {currentStudent.class && (
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  padding: '0.75rem',
                  background: '#f8f9fa',
                  borderRadius: '8px'
                }}>
                  <strong>Class:</strong>
                  <span>{currentStudent.class}</span>
                </div>
              )}
              {currentStudent.department && (
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  padding: '0.75rem',
                  background: '#f8f9fa',
                  borderRadius: '8px'
                }}>
                  <strong>Department:</strong>
                  <span>{currentStudent.department}</span>
                </div>
              )}
              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                padding: '0.75rem',
                background: '#d4edda',
                borderRadius: '8px',
                color: '#155724'
              }}>
                <strong>Status:</strong>
                <span>✅ Registered</span>
              </div>
            </div>
          </div>

          <div className="card">
            <h2 style={{ marginBottom: '1.5rem', color: '#333' }}>Attendance History</h2>
            {attendanceRecords.length > 0 ? (
              <div style={{ maxHeight: '400px', overflowY: 'auto' }}>
                {attendanceRecords.map((record, index) => (
                  <div
                    key={index}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      padding: '1rem',
                      borderBottom: '1px solid #e9ecef',
                      background: index % 2 === 0 ? '#f8f9fa' : 'white'
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: '600', color: '#333' }}>
                        {new Date(record.timestamp).toLocaleDateString()}
                      </div>
                      <div style={{ fontSize: '0.9rem', color: '#666' }}>
                        {new Date(record.timestamp).toLocaleTimeString()}
                      </div>
                    </div>
                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '1rem'
                    }}>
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
                      <div style={{
                        background: '#d4edda',
                        color: '#155724',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '12px',
                        fontSize: '0.9rem',
                        fontWeight: '600'
                      }}>
                        Present
                      </div>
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
                <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>📝</div>
                <h3 style={{ marginBottom: '1rem' }}>No Attendance Records</h3>
                <p>Your attendance will appear here once you're detected by the recognition system.</p>
                <p style={{ fontSize: '0.9rem', marginTop: '1rem' }}>
                  Make sure to visit during class time when face recognition is active.
                </p>
              </div>
            )}
          </div>
        </div>

        {stats.lastAttendance && (
          <div className="card" style={{ marginTop: '2rem' }}>
            <p style={{ margin: 0, color: '#666', textAlign: 'center' }}>
              Last attendance: {new Date(stats.lastAttendance).toLocaleString()}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default StudentDashboard;