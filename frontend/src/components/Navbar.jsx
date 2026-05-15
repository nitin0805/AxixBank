import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FaRobot, FaChartLine, FaUserAlt, FaSignOutAlt } from 'react-icons/fa';

const Navbar = () => {
  const navigate = useNavigate();
  const username = localStorage.getItem('username');

  const handleLogout = () => {
    localStorage.removeItem('username');
    navigate('/');
  };

  if (!username) return null;

  return (
    <nav className="navbar">
      <div className="nav-brand">
        <img src="/axislogo.png" alt="Axis Bank" className="nav-logo" />
        <span>Policy AI</span>
      </div>
      <div className="nav-links">
        <Link to="/chatbot" className="nav-item">
          <FaRobot /> Chatbot
        </Link>
        <Link to="/tracker" className="nav-item">
          <FaChartLine /> Tracker
        </Link>
        <Link to="/persona" className="nav-item">
          <FaUserAlt /> Persona
        </Link>
        <button onClick={handleLogout} className="logout-btn">
          <FaSignOutAlt /> Logout
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
