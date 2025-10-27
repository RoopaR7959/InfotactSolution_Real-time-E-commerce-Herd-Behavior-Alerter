import React from 'react';

function TrendingList({ products }) {
  const formatTime = (timestamp) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    return date.toLocaleDateString();
  };

  return (
    <div className="card">
      <h2>🔥 Trending Now</h2>
      
      {products.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📭</div>
          <h3>No Trending Products</h3>
          <p>Waiting for herd behavior detection...</p>
        </div>
      ) : (
        <div className="trending-list">
          {products.map((product, index) => (
            <div key={`${product.product_id}-${index}`} className="trending-item">
              <div className="trending-header">
                <span className="product-id">{product.product_id}</span>
                <span className={`severity-badge ${product.severity}`}>
                  {product.severity}
                </span>
              </div>
              
              <div className="trending-metrics">
                <div className="metric">
                  <span className="metric-label">Z-Score:</span>
                  <span className="z-score">{product.max_z_score.toFixed(2)}</span>
                </div>
                <div className="metric">
                  <span className="metric-label">Current:</span>
                  <span>{product.metrics.current_count} events</span>
                </div>
                <div className="metric">
                  <span className="metric-label">Baseline:</span>
                  <span>{product.metrics.baseline_mean.toFixed(1)}</span>
                </div>
              </div>

              {product.product_info && (
                <div className="trending-metrics">
                  <div className="metric">
                    <span className="metric-label">Category:</span>
                    <span>{product.product_info.category}</span>
                  </div>
                  {product.product_info.price > 0 && (
                    <div className="metric">
                      <span className="metric-label">Price:</span>
                      <span>${product.product_info.price}</span>
                    </div>
                  )}
                  <div className="metric">
                    <span className="metric-label">Last seen:</span>
                    <span>{formatTime(product.latest_alert)}</span>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default TrendingList;
