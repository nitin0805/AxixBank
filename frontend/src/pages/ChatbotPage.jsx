import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { FaPaperPlane, FaFileUpload, FaSpinner } from 'react-icons/fa';

const ChatbotPage = () => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([]);
  const [files, setFiles] = useState([]);
  const [selectedFile, setSelectedFile] = useState('');
  const [loading, setLoading] = useState(false);
  const [ingesting, setIngesting] = useState(false);
  const username = localStorage.getItem('username') || 'Anonymous';

  useEffect(() => {
    fetchFiles();
  }, []);

  const fetchFiles = async () => {
    try {
      const res = await axios.get('http://localhost:8000/api/files');
      setFiles(res.data.files);
      if (res.data.files.length > 0) setSelectedFile(res.data.files[0]);
    } catch (err) {
      console.error("Error fetching files", err);
    }
  };

  const handleIngest = async () => {
    if (!selectedFile) return;
    setIngesting(true);
    try {
      await axios.post(`http://localhost:8000/api/ingest?filename=${selectedFile}`);
      alert(`${selectedFile} ingested successfully!`);
    } catch (err) {
      alert("Ingestion failed");
    } finally {
      setIngesting(false);
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    const userMsg = { text: query, type: 'user' };
    setMessages([...messages, userMsg]);
    setQuery('');
    setLoading(true);

    try {
      const res = await axios.post('http://localhost:8000/api/chat', { 
        query, 
        user_id: username 
      });
      const botMsg = { 
        text: res.data.answer, 
        type: 'bot', 
        tokens: res.data.tokens,
        cached: res.data.cached 
      };
      setMessages(prev => [...prev, botMsg]);
    } catch (err) {
      setMessages(prev => [...prev, { text: "Error communicating with server", type: 'bot' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chatbot-page">
      <div className="sidebar">
        <h3>Document Source</h3>
        <select 
          value={selectedFile} 
          onChange={(e) => setSelectedFile(e.target.value)}
          className="file-select"
        >
          {files.map(f => <option key={f} value={f}>{f}</option>)}
        </select>
        <button 
          onClick={handleIngest} 
          disabled={ingesting || !selectedFile}
          className="ingest-btn"
        >
          {ingesting ? <FaSpinner className="spin" /> : <FaFileUpload />} Ingest Document
        </button>
      </div>

      <div className="chat-container">
        <div className="messages-list">
          {messages.length === 0 && (
            <div className="welcome-msg">
              <h2>How can I help you today?</h2>
              <p>Ask me anything about Axis Bank policies.</p>
            </div>
          )}
          {messages.map((m, i) => (
            <div key={i} className={`message ${m.type}`}>
              <div className="message-bubble">
                {m.text}
                {m.type === 'bot' && (m.tokens > 0 || m.cached) && (
                  <div className="msg-meta" style={{ display: 'flex', gap: '8px', alignItems: 'center', marginTop: '4px', fontSize: '0.75rem', opacity: 0.8 }}>
                    {m.tokens > 0 && <span>Tokens: {m.tokens}</span>}
                    {m.cached && (
                      <span className="cached-badge" style={{ 
                        backgroundColor: '#811742', 
                        color: 'white', 
                        padding: '2px 6px', 
                        borderRadius: '4px', 
                        fontWeight: 'bold',
                        fontSize: '0.7rem'
                      }}>
                        Cached
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && <div className="message bot"><div className="message-bubble"><FaSpinner className="spin" /> Thinking...</div></div>}
        </div>

        <form onSubmit={handleSend} className="input-area">
          <input 
            type="text" 
            value={query} 
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type your query here..."
          />
          <button type="submit" disabled={loading}><FaPaperPlane /></button>
        </form>
      </div>
    </div>
  );
};

export default ChatbotPage;
