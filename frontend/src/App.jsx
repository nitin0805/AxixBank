import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import LoginPage from './pages/LoginPage';
import ChatbotPage from './pages/ChatbotPage';
import TrackerPage from './pages/TrackerPage';
import PersonaPage from './pages/PersonaPage';
import { LoaderProvider } from './components/Loader';
import './App.css';

const ProtectedRoute = ({ children }) => {
  const username = localStorage.getItem('username');
  if (!username) {
    return <Navigate to="/" replace />;
  }
  return children;
};

function App() {
  return (
    <LoaderProvider>
      <div className="app-wrapper">
        <Navbar />
        <Routes>
          <Route path="/" element={<LoginPage />} />
          <Route 
            path="/chatbot" 
            element={
              <ProtectedRoute>
                <ChatbotPage />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/tracker" 
            element={
              <ProtectedRoute>
                <TrackerPage />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/persona" 
            element={
              <ProtectedRoute>
                <PersonaPage />
              </ProtectedRoute>
            } 
          />
        </Routes>
      </div>
    </LoaderProvider>
  );
}

export default App;
