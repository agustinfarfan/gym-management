import React, { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext();

export const useTheme = () => {
  return useContext(ThemeContext);
};

export const ThemeProvider = ({ children }) => {
  // Inicializar el estado leyendo de localStorage o usando 'zinc' por defecto
  const [theme, setTheme] = useState(() => {
    const savedTheme = localStorage.getItem('gym_theme');
    return savedTheme || 'zinc';
  });

  // Efecto para actualizar el atributo data-theme en el <html> y guardar en localStorage
  useEffect(() => {
    const root = window.document.documentElement;
    
    if (theme === 'zinc') {
      root.removeAttribute('data-theme');
    } else {
      root.setAttribute('data-theme', theme);
    }
    
    localStorage.setItem('gym_theme', theme);
  }, [theme]);

  const value = {
    theme,
    setTheme
  };

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
};
