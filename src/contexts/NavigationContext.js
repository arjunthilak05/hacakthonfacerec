import React, { createContext, useContext, useState } from 'react';

const NavigationContext = createContext();

export const useNavigation = () => {
  const context = useContext(NavigationContext);
  if (!context) {
    throw new Error('useNavigation must be used within a NavigationProvider');
  }
  return context;
};

export const NavigationProvider = ({ children }) => {
  const [currentView, setCurrentView] = useState('home');
  const [breadcrumb, setBreadcrumb] = useState([]);

  const navigateTo = (view, title) => {
    setCurrentView(view);
    if (title) {
      setBreadcrumb(prev => [...prev, { view, title }]);
    }
  };

  const goBack = () => {
    if (breadcrumb.length > 1) {
      const newBreadcrumb = breadcrumb.slice(0, -1);
      setBreadcrumb(newBreadcrumb);
      setCurrentView(newBreadcrumb[newBreadcrumb.length - 1].view);
    }
  };

  const resetNavigation = () => {
    setCurrentView('home');
    setBreadcrumb([]);
  };

  const value = {
    currentView,
    breadcrumb,
    navigateTo,
    goBack,
    resetNavigation
  };

  return (
    <NavigationContext.Provider value={value}>
      {children}
    </NavigationContext.Provider>
  );
};