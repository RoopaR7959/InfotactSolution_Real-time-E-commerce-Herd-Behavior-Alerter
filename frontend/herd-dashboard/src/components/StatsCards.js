import React from 'react';

function StatsCards({ stats }) {
  return (
    <div className="stats-grid">
      <div className="stat-card">
        <div className="stat-icon">📊</div>
        <div className="stat-label">Total Alerts</div>
        <div className="stat-value">{stats.total_alerts || 0}</div>
      </div>

      <div className="stat-card">
        <div className="stat-icon">⏰</div>
        <div className="stat-label">Last Hour</div>
        <div className="stat-value">{stats.alerts_last_hour || 0}</div>
      </div>

      <div className="stat-card">
        <div className="stat-icon">📅</div>
        <div className="stat-label">Last 24 Hours</div>
        <div className="stat-value">{stats.alerts_last_24h || 0}</div>
      </div>

      <div className="stat-card">
        <div className="stat-icon">👥</div>
        <div className="stat-label">Connected Clients</div>
        <div className="stat-value">{stats.websocket_clients || 0}</div>
      </div>
    </div>
  );
}

export default StatsCards;
