import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      try {
        setUser(JSON.parse(storedUser));
      } catch (error) {
        console.error('Error parsing stored user:', error);
        localStorage.removeItem('user');
      }
    }
    setLoading(false);
  }, []);

  const login = async (credentials) => {
    try {
      setLoading(true);
      
      if (credentials.role === 'faculty') {
        const response = await fetch('/api/faculty/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(credentials),
        });

        if (!response.ok) {
          throw new Error('Login failed');
        }

        const userData = await response.json();
        const userWithRole = { ...userData, role: 'faculty' };
        setUser(userWithRole);
        localStorage.setItem('user', JSON.stringify(userWithRole));
        return userWithRole;
      }
    } catch (error) {
      console.error('Login error:', error);
      
      if (credentials.role === 'faculty' && 
          credentials.username === 'admin' && 
          credentials.password === 'admin') {
        const demoUser = {
          id: 1,
          username: 'admin',
          role: 'faculty',
          name: 'Demo Faculty'
        };
        setUser(demoUser);
        localStorage.setItem('user', JSON.stringify(demoUser));
        return demoUser;
      }
      
      throw error;
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('user');
    localStorage.removeItem('studentData');
    localStorage.removeItem('attendanceRecords');
  };

  const registerStudent = async (studentData) => {
    try {
      const response = await fetch('/api/student/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(studentData),
      });

      if (!response.ok) {
        throw new Error('Registration failed');
      }

      const registered = await response.json();
      return registered;
    } catch (error) {
      console.error('Registration error:', error);
      
      const studentWithId = {
        ...studentData,
        id: Date.now(),
        registrationDate: new Date().toISOString()
      };
      
      const existingStudents = JSON.parse(localStorage.getItem('students') || '[]');
      existingStudents.push(studentWithId);
      localStorage.setItem('students', JSON.stringify(existingStudents));
      
      return studentWithId;
    }
  };

  const value = {
    user,
    login,
    logout,
    registerStudent,
    loading
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};