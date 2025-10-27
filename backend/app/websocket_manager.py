"""
WebSocket connection manager
"""

from fastapi import WebSocket
from typing import Set
import json
import logging

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages WebSocket connections and broadcasts"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection"""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"✅ WebSocket client connected. Total clients: {len(self.active_connections)}")
        
        # Send welcome message
        await self.send_personal_message({
            "type": "connection",
            "message": "Connected to Herd Behavior Alerter",
            "timestamp": self._get_timestamp()
        }, websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        self.active_connections.discard(websocket)
        logger.info(f"❌ WebSocket client disconnected. Total clients: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to a specific client"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        if not self.active_connections:
            return
        
        disconnected = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.add(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)
    
    async def broadcast_alert(self, alert: dict):
        """Broadcast an alert to all clients"""
        message = {
            "type": "alert",
            "data": alert,
            "timestamp": self._get_timestamp()
        }
        await self.broadcast(message)
        logger.info(f"📢 Broadcasted alert for product {alert.get('product_id')} to {len(self.active_connections)} clients")
    
    async def broadcast_stats(self, stats: dict):
        """Broadcast statistics update"""
        message = {
            "type": "stats",
            "data": stats,
            "timestamp": self._get_timestamp()
        }
        await self.broadcast(message)
    
    def get_client_count(self) -> int:
        """Get number of connected clients"""
        return len(self.active_connections)
    
    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp in ISO format"""
        from datetime import datetime
        return datetime.now().isoformat()


# Global WebSocket manager instance
ws_manager = WebSocketManager()
