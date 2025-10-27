"""
Kafka consumer for alerts
"""

import asyncio
import json
import logging
from aiokafka import AIOKafkaConsumer
from aiokafka.errors import KafkaError
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'localhost:9092')
ALERTS_TOPIC = os.getenv('ALERTS_TOPIC', 'alerts')
KAFKA_GROUP_ID = os.getenv('KAFKA_GROUP_ID', 'backend-consumer')


class AlertConsumer:
    """Consumes alerts from Kafka and processes them"""
    
    def __init__(self, ws_manager, notifier):
        self.ws_manager = ws_manager
        self.notifier = notifier
        self.consumer = None
        self.running = False
        self.alerts_received = 0
    
    async def start(self):
        """Start the Kafka consumer"""
        try:
            self.consumer = AIOKafkaConsumer(
                ALERTS_TOPIC,
                bootstrap_servers=KAFKA_BROKER,
                group_id=KAFKA_GROUP_ID,
                auto_offset_reset='latest',  # Start from latest for real-time
                enable_auto_commit=True,
                value_deserializer=lambda m: json.loads(m.decode('utf-8'))
            )
            
            await self.consumer.start()
            self.running = True
            logger.info(f"✅ Kafka consumer started: {ALERTS_TOPIC}")
            
            # Start consuming in background
            asyncio.create_task(self._consume_loop())
            
        except KafkaError as e:
            logger.error(f"❌ Failed to start Kafka consumer: {e}")
            raise
    
    async def stop(self):
        """Stop the Kafka consumer"""
        self.running = False
        if self.consumer:
            await self.consumer.stop()
            logger.info("🛑 Kafka consumer stopped")
    
    async def _consume_loop(self):
        """Main consumption loop"""
        logger.info("🔄 Starting alert consumption loop...")
        
        try:
            async for message in self.consumer:
                if not self.running:
                    break
                
                try:
                    alert = message.value
                    self.alerts_received += 1
                    
                    logger.info(f"📬 Received alert #{self.alerts_received}: {alert.get('product_id')}")
                    
                    # Process the alert
                    await self._process_alert(alert)
                    
                except Exception as e:
                    logger.error(f"❌ Error processing alert: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"❌ Error in consumption loop: {e}")
        finally:
            logger.info("🔄 Consumption loop ended")
    
    async def _process_alert(self, alert: dict):
        """Process a received alert"""
        try:
            # 1. Broadcast to WebSocket clients
            await self.ws_manager.broadcast_alert(alert)
            
            # 2. Send notifications (Slack/Email)
            await self.notifier.send_notifications(alert)
            
            # 3. Store in memory (for API endpoints)
            # This would be a database in production
            from .main import alert_history
            alert_history.append(alert)
            
            # Keep only last 1000 alerts in memory
            if len(alert_history) > 1000:
                alert_history.pop(0)
            
            logger.info(f"✅ Alert processed: {alert.get('alert_id')}")
            
        except Exception as e:
            logger.error(f"❌ Error processing alert: {e}")
