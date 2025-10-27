import React, { useState, useEffect } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';
import './ActivityChart.css';

function ActivityChart({ alerts }) {
  const [chartData, setChartData] = useState([]);
  const [selectedProducts, setSelectedProducts] = useState(new Set());
  const [availableProducts, setAvailableProducts] = useState([]);

  // Colors for different products
  const productColors = [
    '#8884d8', '#82ca9d', '#ffc658', '#ff7c7c', '#a28fd0',
    '#ff6b9d', '#4ecdc4', '#ffe66d', '#ff6b6b', '#4d96ff'
  ];

  useEffect(() => {
    // Extract unique products from alerts
    const products = [...new Set(alerts.map(alert => alert.product_id))];
    setAvailableProducts(products);

    // Auto-select first 3 products
    if (selectedProducts.size === 0 && products.length > 0) {
      setSelectedProducts(new Set(products.slice(0, Math.min(3, products.length))));
    }
  }, [alerts]);

  useEffect(() => {
    // Group alerts by time intervals (30 second buckets for better granularity)
    const timeMap = new Map();
    
    alerts.forEach(alert => {
      if (!selectedProducts.has(alert.product_id)) return;

      const timestamp = new Date(alert.timestamp);
      // Round to nearest 30 seconds
      const roundedTime = new Date(timestamp);
      const seconds = roundedTime.getSeconds();
      roundedTime.setSeconds(seconds < 30 ? 0 : 30, 0);
      const timeKey = roundedTime.toISOString();

      if (!timeMap.has(timeKey)) {
        timeMap.set(timeKey, {
          time: roundedTime.toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit',
            second: '2-digit'
          }),
          timestamp: roundedTime.getTime()
        });
      }

      const entry = timeMap.get(timeKey);
      entry[alert.product_id] = (entry[alert.product_id] || 0) + alert.metrics.current_count;
    });

    // Convert to array and sort by time
    const data = Array.from(timeMap.values())
      .sort((a, b) => a.timestamp - b.timestamp)
      .slice(-30); // Keep last 30 data points

    setChartData(data);
  }, [alerts, selectedProducts]);

  const toggleProduct = (productId) => {
    const newSelected = new Set(selectedProducts);
    if (newSelected.has(productId)) {
      newSelected.delete(productId);
    } else {
      newSelected.add(productId);
    }
    setSelectedProducts(newSelected);
  };

  return (
    <div className="activity-chart-container">
      <div className="chart-header">
        <h2>📈 Product Activity Trends</h2>
        <p className="chart-subtitle">Real-time event activity over time</p>
      </div>

      <div className="product-selector">
        <span className="selector-label">Select Products:</span>
        {availableProducts.map((productId, index) => (
          <button
            key={productId}
            className={`product-toggle ${selectedProducts.has(productId) ? 'active' : ''}`}
            onClick={() => toggleProduct(productId)}
            style={{
              borderColor: selectedProducts.has(productId) 
                ? productColors[index % productColors.length] 
                : '#ddd'
            }}
          >
            <span 
              className="color-indicator"
              style={{ backgroundColor: productColors[index % productColors.length] }}
            />
            {productId}
          </button>
        ))}
      </div>

      {chartData.length > 0 ? (
        <ResponsiveContainer width="100%" height={450}>
          <BarChart 
            data={chartData} 
            margin={{ top: 10, right: 40, left: 10, bottom: 20 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
            <XAxis 
              dataKey="time" 
              stroke="#666"
              style={{ fontSize: '13px', fontWeight: '500' }}
              angle={-45}
              textAnchor="end"
              height={80}
            />
            <YAxis 
              stroke="#666"
              style={{ fontSize: '13px', fontWeight: '500' }}
              label={{ 
                value: 'Event Count', 
                angle: -90, 
                position: 'insideLeft',
                style: { fontSize: '14px', fontWeight: '600' }
              }}
              domain={[0, 'auto']}
            />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: '#fff', 
                border: '2px solid #ddd',
                borderRadius: '12px',
                padding: '12px',
                boxShadow: '0 4px 12px rgba(0,0,0,0.15)'
              }}
              labelStyle={{ fontWeight: '600', marginBottom: '8px' }}
              itemStyle={{ padding: '4px 0' }}
            />
            <Legend 
              wrapperStyle={{ paddingTop: '20px' }}
              iconType="rect"
              iconSize={20}
            />
            {Array.from(selectedProducts).map((productId, index) => (
              <Bar
                key={productId}
                dataKey={productId}
                fill={productColors[availableProducts.indexOf(productId) % productColors.length]}
                name={`${productId} (events)`}
                animationDuration={500}
                radius={[8, 8, 0, 0]}
              />
            ))}
          </BarChart>
        </ResponsiveContainer>
      ) : (
        <div className="no-data">
          <p>📊 No activity data yet</p>
          <p className="no-data-subtitle">Charts will appear as alerts are generated</p>
        </div>
      )}
    </div>
  );
}

export default ActivityChart;
