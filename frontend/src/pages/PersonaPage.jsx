import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { FaUserCircle, FaLightbulb } from 'react-icons/fa';

const PersonaPage = () => {
  const [topics, setTopics] = useState([]);
  const [loading, setLoading] = useState(false);
  const username = localStorage.getItem('username') || 'User';

  useEffect(() => {
    const fetchPersona = async () => {
      setLoading(true);
      try {
        const res = await axios.get('http://localhost:8000/api/persona');
        setTopics(res.data.topics);
      } catch (err) {
        console.error("Error fetching persona", err);
      } finally {
        setLoading(false);
      }
    };
    fetchPersona();
  }, []);

  return (
    <div className="page-container">
      <div className="persona-card">
        <div className="persona-header">
          <FaUserCircle size={80} color="#811742" />
          <h1 className='text-black'>User Persona</h1>
          <p className='text-black'>Analyzing interests for <strong>{username}</strong></p>
        </div>

        <div className="topics-section">
          <h3 className='text-black'>Top 3 Most Queried Topics</h3>
          {loading ? (
            <p>Analyzing queries...</p>
          ) : (
            <div className="topics-list">
              {topics.map((topic, i) => (
                <div key={i} className="topic-item">
                  <FaLightbulb color="#ffcc00" />
                  <span>{topic}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="persona-insight">
          <p className='text-black'>Based on your recent activity, you are primarily interested in these areas of Axis Bank policy.</p>
        </div>
      </div>
    </div>
  );
};

export default PersonaPage;
