"""
FastAPI Backend for Herd Behavior Alerter
Provides REST API and WebSocket endpoints
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
from typing import List, Optional
import logging
import os
from dotenv import load_dotenv

from .models import Alert, AlertResponse, HealthResponse, StatsResponse
from .websocket_manager import ws_manager
from .consumers import AlertConsumer
from .notifier import Notifier

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Herd Behavior Alerter API",
    description="Real-time e-commerce herd behavior detection system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (use database in production)
alert_history: List[dict] = []

# Global instances
notifier = Notifier()
consumer: Optional[AlertConsumer] = None


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global consumer
    
    logger.info("🚀 Starting Herd Behavior Alerter Backend")
    logger.info(f"📊 Environment: {os.getenv('NODE_ENV', 'development')}")
    
    try:
        # Initialize and start Kafka consumer
        consumer = AlertConsumer(ws_manager, notifier)
        await consumer.start()
        logger.info("✅ All services started successfully")
    except Exception as e:
        logger.error(f"❌ Failed to start services: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 Shutting down backend...")
    
    if consumer:
        await consumer.stop()
    
    logger.info("✅ Shutdown complete")


@app.get("/", tags=["General"])
async def root():
    """Root endpoint"""
    return {
        "service": "Herd Behavior Alerter API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "kafka_connected": consumer is not None and consumer.running,
        "websocket_clients": ws_manager.get_client_count()
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time alerts"""
    await ws_manager.connect(websocket)
    
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            
            # Echo back (optional)
            if data == "ping":
                await ws_manager.send_personal_message(
                    {"type": "pong", "timestamp": datetime.now().isoformat()},
                    websocket
                )
    
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket)


@app.get("/api/alerts", response_model=AlertResponse, tags=["Alerts"])
async def get_alerts(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    product_id: Optional[str] = Query(None, description="Filter by product ID"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    hours: Optional[int] = Query(None, ge=1, description="Filter by hours ago")
):
    """Get alert history with pagination and filters"""
    
    filtered_alerts = alert_history.copy()
    
    # Apply filters
    if product_id:
        filtered_alerts = [a for a in filtered_alerts if a.get('product_id') == product_id]
    
    if severity:
        filtered_alerts = [a for a in filtered_alerts if a.get('severity') == severity]
    
    if hours:
        cutoff = datetime.now() - timedelta(hours=hours)
        filtered_alerts = [
            a for a in filtered_alerts
            if datetime.fromisoformat(a.get('timestamp', '')) > cutoff
        ]
    
    # Sort by timestamp (newest first)
    filtered_alerts.sort(
        key=lambda x: x.get('timestamp', ''),
        reverse=True
    )
    
    # Pagination
    total = len(filtered_alerts)
    start = (page - 1) * page_size
    end = start + page_size
    paginated_alerts = filtered_alerts[start:end]
    
    return {
        "alerts": paginated_alerts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/api/alerts/{alert_id}", tags=["Alerts"])
async def get_alert_by_id(alert_id: str):
    """Get a specific alert by ID"""
    
    for alert in alert_history:
        if alert.get('alert_id') == alert_id:
            return alert
    
    raise HTTPException(status_code=404, detail="Alert not found")


@app.get("/api/alerts/product/{product_id}", tags=["Alerts"])
async def get_alerts_by_product(
    product_id: str,
    limit: int = Query(10, ge=1, le=100)
):
    """Get recent alerts for a specific product"""
    
    product_alerts = [
        a for a in alert_history
        if a.get('product_id') == product_id
    ]
    
    # Sort by timestamp (newest first)
    product_alerts.sort(
        key=lambda x: x.get('timestamp', ''),
        reverse=True
    )
    
    return {
        "product_id": product_id,
        "alerts": product_alerts[:limit],
        "total": len(product_alerts)
    }


@app.get("/api/stats", response_model=StatsResponse, tags=["Statistics"])
async def get_statistics():
    """Get system statistics"""
    
    now = datetime.now()
    one_hour_ago = now - timedelta(hours=1)
    one_day_ago = now - timedelta(hours=24)
    
    # Count alerts
    alerts_last_hour = sum(
        1 for a in alert_history
        if datetime.fromisoformat(a.get('timestamp', '')) > one_hour_ago
    )
    
    alerts_last_24h = sum(
        1 for a in alert_history
        if datetime.fromisoformat(a.get('timestamp', '')) > one_day_ago
    )
    
    # Top products
    product_counts = {}
    for alert in alert_history:
        pid = alert.get('product_id')
        if pid:
            product_counts[pid] = product_counts.get(pid, 0) + 1
    
    top_products = [
        {"product_id": pid, "alert_count": count}
        for pid, count in sorted(
            product_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
    ]
    
    return {
        "total_alerts": len(alert_history),
        "alerts_last_hour": alerts_last_hour,
        "alerts_last_24h": alerts_last_24h,
        "top_products": top_products,
        "timestamp": now.isoformat()
    }


@app.get("/api/products/trending", tags=["Products"])
async def get_trending_products(
    hours: int = Query(1, ge=1, le=24, description="Time window in hours")
):
    """Get currently trending products"""
    
    cutoff = datetime.now() - timedelta(hours=hours)
    
    recent_alerts = [
        a for a in alert_history
        if datetime.fromisoformat(a.get('timestamp', '')) > cutoff
    ]
    
    # Group by product
    trending = {}
    for alert in recent_alerts:
        pid = alert.get('product_id')
        if pid not in trending:
            trending[pid] = {
                "product_id": pid,
                "alert_count": 0,
                "max_z_score": 0,
                "latest_alert": alert.get('timestamp'),
                "severity": alert.get('severity'),
                "product_info": alert.get('product_info', {})
            }
        
        trending[pid]["alert_count"] += 1
        z_score = alert.get('metrics', {}).get('z_score', 0)
        trending[pid]["max_z_score"] = max(trending[pid]["max_z_score"], z_score)
    
    # Sort by alert count
    trending_list = sorted(
        trending.values(),
        key=lambda x: x["alert_count"],
        reverse=True
    )
    
    return {
        "trending_products": trending_list,
        "time_window_hours": hours,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/test/alert", tags=["Testing"])
async def create_test_alert():
    """Create a test alert (for development)"""
    
    test_alert = {
        "alert_id": f"test-alert-{int(datetime.now().timestamp())}",
        "product_id": "test-product-001",
        "event_type": "herd_behavior_detected",
        "timestamp": datetime.now().isoformat(),
        "metrics": {
            "current_count": 50,
            "baseline_mean": 10.5,
            "baseline_std": 3.2,
            "z_score": 12.34,
            "threshold": 3.0,
            "window_seconds": 60
        },
        "severity": "high",
        "message": "Test alert for development",
        "product_info": {
            "category": "test",
            "price": 99.99
        }
    }
    
    # Broadcast to WebSocket clients
    await ws_manager.broadcast_alert(test_alert)
    
    # Add to history
    alert_history.append(test_alert)
    
    return {
        "success": True,
        "alert": test_alert
    }


@app.delete("/api/alerts", tags=["Testing"])
async def clear_alerts():
    """Clear all alerts (for development)"""
    
    count = len(alert_history)
    alert_history.clear()
    
    return {
        "success": True,
        "cleared": count,
        "message": f"Cleared {count} alerts"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
