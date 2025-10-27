import React from 'react';

function AlertHistory({ alerts }) {
  const formatTime = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  return (
    <div className="card">
      <h2>📜 Alert History</h2>
      
      {alerts.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📋</div>
          <h3>No Alerts Yet</h3>
          <p>Alert history will appear here</p>
        </div>
      ) : (
        <div className="alert-history">
          {alerts.map((alert, index) => (
            <div 
              key={alert.alert_id || index} 
              className={`alert-item ${alert.severity}`}
            >
              <div className="alert-time">
                {formatTime(alert.timestamp)}
              </div>
              <div className="alert-message">
                {alert.message}
              </div>
              <div className="alert-details">
                <span>
                  <strong>Product:</strong> {alert.product_id}
                </span>
                <span>
                  <strong>Current:</strong> {alert.metrics.current_count}
                </span>
                <span>
                  <strong>Baseline:</strong> {alert.metrics.baseline_mean.toFixed(1)}
                </span>
                <span>
                  <strong>Z-Score:</strong> {alert.metrics.z_score.toFixed(2)}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default AlertHistory;
