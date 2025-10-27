"""
Data models for the backend API
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class AlertMetrics(BaseModel):
    """Metrics included in an alert"""
    current_count: int
    baseline_mean: float
    baseline_std: float
    z_score: float
    threshold: float
    window_seconds: int


class ProductInfo(BaseModel):
    """Product information"""
    category: Optional[str] = "unknown"
    price: Optional[float] = 0.0


class Alert(BaseModel):
    """Alert model"""
    alert_id: str
    product_id: str
    event_type: str
    timestamp: str
    metrics: AlertMetrics
    severity: str
    message: str
    product_info: ProductInfo


class AlertResponse(BaseModel):
    """API response for alerts"""
    alerts: list[Alert]
    total: int
    page: int = 1
    page_size: int = 50


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    kafka_connected: bool
    websocket_clients: int


class StatsResponse(BaseModel):
    """Statistics response"""
    total_alerts: int
    alerts_last_hour: int
    alerts_last_24h: int
    top_products: list[Dict[str, Any]]
    timestamp: str
