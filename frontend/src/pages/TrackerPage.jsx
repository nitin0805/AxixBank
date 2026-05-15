import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { FaSync } from 'react-icons/fa';

const TrackerPage = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const res = await axios.get('http://localhost:8000/api/tracker');
      setLogs(res.data.logs);
    } catch (err) {
      console.error("Error fetching tracker data", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Token Usage Tracker</h1>
        <button onClick={fetchLogs} disabled={loading} className="refresh-btn">
          <FaSync className={loading ? 'spin' : ''} /> Refresh
        </button>
      </div>

      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th className='text-black'>User ID</th>
              <th className='text-black'>Query</th>
              <th className='text-black'>Timestamp</th>
              <th className='text-black'>Tokens Used</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log, index) => (
              <tr key={index}>
                <td className='text-black'>{log.user_id}</td>
                <td className="query-cell text-black">{log.query}</td>
                <td className='text-black'>{new Date(log.timestamp).toLocaleString()}</td>
                <td className="token-cell text-black">{log.tokens}</td>
              </tr>
            ))}
            {logs.length === 0 && !loading && (
              <tr>
                <td colSpan="4" style={{ textAlign: 'center' }}>No data available</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default TrackerPage;
