import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import './App.css';
import TrendingList from './components/TrendingList';
import AlertHistory from './components/AlertHistory';
import StatsCards from './components/StatsCards';
import ActivityChart from './components/ActivityChart';

const API_BASE_URL = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/ws';

function App() {
  const [connected, setConnected] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState({
    total_alerts: 0,
    alerts_last_hour: 0,
    alerts_last_24h: 0,
    websocket_clients: 0
  });
  const [ws, setWs] = useState(null);

  // Fetch initial stats
  const fetchStats = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  }, []);

  // Fetch initial alerts
  const fetchAlerts = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/alerts?page_size=50`);
      setAlerts(response.data.alerts);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    }
  }, []);

  // WebSocket connection
  useEffect(() => {
    let websocket = null;
    let reconnectTimeout = null;

    const connect = () => {
      console.log('Connecting to WebSocket...');
      websocket = new WebSocket(WS_URL);

      websocket.onopen = () => {
        console.log('✅ WebSocket connected');
        setConnected(true);
        setWs(websocket);
      };

      websocket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          console.log('📨 Received message:', message);

          if (message.type === 'alert') {
            // Add new alert to the beginning of the list
            setAlerts(prevAlerts => [message.data, ...prevAlerts].slice(0, 100));
            
            // Update stats
            setStats(prevStats => ({
              ...prevStats,
              total_alerts: prevStats.total_alerts + 1,
              alerts_last_hour: prevStats.alerts_last_hour + 1,
              alerts_last_24h: prevStats.alerts_last_24h + 1
            }));

            // Show browser notification if permitted
            if (Notification.permission === 'granted') {
              new Notification('🔥 Herd Behavior Detected!', {
                body: `Product ${message.data.product_id} is trending`,
                icon: '/favicon.ico'
              });
            }
          }
        } catch (error) {
          console.error('Error parsing message:', error);
        }
      };

      websocket.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
      };

      websocket.onclose = () => {
        console.log('🔌 WebSocket disconnected');
        setConnected(false);
        setWs(null);

        // Attempt to reconnect after 5 seconds
        reconnectTimeout = setTimeout(() => {
          console.log('🔄 Attempting to reconnect...');
          connect();
        }, 5000);
      };
    };

    connect();

    // Cleanup
    return () => {
      if (reconnectTimeout) {
        clearTimeout(reconnectTimeout);
      }
      if (websocket) {
        websocket.close();
      }
    };
  }, []);

  // Fetch initial data
  useEffect(() => {
    fetchStats();
    fetchAlerts();

    // Refresh stats every 30 seconds
    const statsInterval = setInterval(fetchStats, 30000);

    return () => clearInterval(statsInterval);
  }, [fetchStats, fetchAlerts]);

  // Request notification permission
  useEffect(() => {
    if (Notification.permission === 'default') {
      Notification.requestPermission();
    }
  }, []);

  // Get trending products (alerts from last hour)
  const trendingProducts = alerts
    .filter(alert => {
      const alertTime = new Date(alert.timestamp);
      const oneHourAgo = new Date(Date.now() - 60 * 60 * 1000);
      return alertTime > oneHourAgo;
    })
    .reduce((acc, alert) => {
      const existing = acc.find(item => item.product_id === alert.product_id);
      if (existing) {
        existing.alert_count += 1;
        existing.max_z_score = Math.max(existing.max_z_score, alert.metrics.z_score);
        existing.latest_alert = alert.timestamp;
      } else {
        acc.push({
          product_id: alert.product_id,
          alert_count: 1,
          max_z_score: alert.metrics.z_score,
          latest_alert: alert.timestamp,
          severity: alert.severity,
          metrics: alert.metrics,
          product_info: alert.product_info
        });
      }
      return acc;
    }, [])
    .sort((a, b) => b.max_z_score - a.max_z_score);

  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <h1>🔥 Herd Behavior Alerter</h1>
          <p>Real-time e-commerce trend detection dashboard</p>
          <div className={`connection-status ${connected ? 'connected' : 'disconnected'}`}>
            <span className={`status-dot ${connected ? 'connected' : 'disconnected'}`}></span>
            {connected ? 'Connected' : 'Disconnected'}
          </div>
        </div>

        <StatsCards stats={stats} />

        <ActivityChart alerts={alerts} />

        <div className="main-content">
          <TrendingList products={trendingProducts} />
          <AlertHistory alerts={alerts} />
        </div>
      </div>
    </div>
  );
}

export default App;
