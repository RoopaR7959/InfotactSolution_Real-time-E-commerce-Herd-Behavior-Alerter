"""
Herd Behavior Detection Stream Processor
Uses Faust to consume events from Kafka and detect anomalous product activity
"""

import faust
import json
import os
import statistics
import math
from datetime import datetime, timedelta
from typing import Dict, List
from collections import deque, defaultdict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'localhost:9092')
INPUT_TOPIC = os.getenv('INPUT_TOPIC', 'user_events')
OUTPUT_TOPIC = os.getenv('OUTPUT_TOPIC', 'alerts')
DETECTION_THRESHOLD = float(os.getenv('DETECTION_THRESHOLD', '3.0'))
MIN_EVENT_COUNT = int(os.getenv('MIN_EVENT_COUNT', '5'))
BASELINE_WINDOW_SECONDS = int(os.getenv('BASELINE_WINDOW_SECONDS', '10'))
CURRENT_WINDOW_SECONDS = int(os.getenv('CURRENT_WINDOW_SECONDS', '10'))

# Initialize Faust app
app = faust.App(
    'herd-detector',
    broker=f'kafka://{KAFKA_BROKER}',
    value_serializer='raw',
    store='memory://',  # Use memory store for simplicity
)

# Define topics
user_events_topic = app.topic(INPUT_TOPIC, value_type=bytes)
alerts_topic = app.topic(OUTPUT_TOPIC, value_type=bytes)


class ProductStats:
    """Track statistics for a product"""
    
    def __init__(self, product_id: str):
        self.product_id = product_id
        # Store baseline samples (one per window)
        self.baseline_counts = deque(maxlen=max(3, BASELINE_WINDOW_SECONDS // CURRENT_WINDOW_SECONDS))
        self.current_window_events = []
        self.last_window_reset = datetime.now()
        self.total_events = 0
        self.last_alert_time = None
        self.alert_cooldown_seconds = 30  # 30 seconds between alerts for same product
        
    def add_event(self, timestamp: datetime):
        """Add an event to current window"""
        self.current_window_events.append(timestamp)
        self.total_events += 1
        
        # Clean old events from current window
        cutoff = datetime.now() - timedelta(seconds=CURRENT_WINDOW_SECONDS)
        self.current_window_events = [
            ts for ts in self.current_window_events if ts > cutoff
        ]
    
    def update_baseline(self):
        """Update baseline with current window count"""
        current_count = len(self.current_window_events)
        self.baseline_counts.append(current_count)
        self.last_window_reset = datetime.now()
        
    def get_baseline_stats(self) -> tuple:
        """Calculate mean and std deviation of baseline"""
        if len(self.baseline_counts) < 2:
            return 0, 0
        
        mean = statistics.mean(self.baseline_counts)
        
        try:
            std = statistics.stdev(self.baseline_counts)
        except statistics.StatisticsError:
            std = 0
            
        return mean, std
    
    def get_current_count(self) -> int:
        """Get count of events in current window"""
        return len(self.current_window_events)
    
    def calculate_z_score(self) -> float:
        """Calculate z-score for current activity"""
        current = self.get_current_count()
        mean, std = self.get_baseline_stats()
        
        if std == 0:
            return 0
        
        return (current - mean) / std
    
    def should_alert(self) -> bool:
        """Determine if we should send an alert"""
        # Check cooldown
        if self.last_alert_time:
            time_since_alert = (datetime.now() - self.last_alert_time).total_seconds()
            if time_since_alert < self.alert_cooldown_seconds:
                return False
        
        current = self.get_current_count()
        
        # Need minimum events to avoid noise
        if current < MIN_EVENT_COUNT:
            return False
        
        mean, std = self.get_baseline_stats()
        
        # Special case: No baseline yet or baseline is very low
        if len(self.baseline_counts) < 2 or mean <= 1:
            # If we have significant activity when baseline is near zero, that's a spike
            if current >= 10:  # At least 10 events in the window
                return True
            return False
        
        # Normal case: use z-score
        z_score = self.calculate_z_score()
        if z_score > DETECTION_THRESHOLD and current >= mean * 2:
            return True
        
        return False
    
    def mark_alerted(self):
        """Mark that we sent an alert"""
        self.last_alert_time = datetime.now()


# Global state for product statistics
product_stats: Dict[str, ProductStats] = {}


def get_or_create_stats(product_id: str) -> ProductStats:
    """Get or create ProductStats for a product"""
    if product_id not in product_stats:
        product_stats[product_id] = ProductStats(product_id)
    return product_stats[product_id]


@app.agent(user_events_topic)
async def process_events(stream):
    """Main event processing agent"""
    print("🚀 Stream processor started")
    print(f"📊 Configuration:")
    print(f"   - Detection threshold: {DETECTION_THRESHOLD} std deviations")
    print(f"   - Min event count: {MIN_EVENT_COUNT}")
    print(f"   - Baseline window: {BASELINE_WINDOW_SECONDS} seconds")
    print(f"   - Current window: {CURRENT_WINDOW_SECONDS} seconds")
    print(f"   - Input topic: {INPUT_TOPIC}")
    print(f"   - Output topic: {OUTPUT_TOPIC}")
    print("✨ Ready to detect herd behavior!\n")
    
    event_count = 0
    
    async for raw_event in stream:
        try:
            # Parse event
            event = json.loads(raw_event.decode('utf-8'))
            product_id = event.get('product_id')
            
            if not product_id:
                continue
            
            event_count += 1
            
            # Get or create stats for this product
            stats = get_or_create_stats(product_id)
            
            # Add event to current window
            # Use current time for window calculations (not event timestamp)
            # This ensures events are counted in the window when they're processed
            stats.add_event(datetime.now())
            
            # Log progress
            if event_count % 10 == 0:
                current_count = stats.get_current_count()
                print(f"📊 Processed {event_count} events | Tracking {len(product_stats)} products | {product_id}: current={current_count}")
            
            # Check if we should evaluate (every 10 seconds)
            current_count = stats.get_current_count()
            
            # Debug: log when we have significant activity
            if current_count >= MIN_EVENT_COUNT:
                mean, std = stats.get_baseline_stats()
                print(f"🔍 {product_id}: current={current_count}, baseline_samples={len(stats.baseline_counts)}, mean={mean:.1f}")
            
            # Check for anomaly
            if stats.should_alert():
                mean, std = stats.get_baseline_stats()
                z_score = stats.calculate_z_score()
                print(f"🔍 Alert check passed for {product_id}: current={current_count}, baseline={len(stats.baseline_counts)}, z={z_score:.2f}")
                
                # Create alert
                alert = {
                    'alert_id': f"alert-{product_id}-{int(datetime.now().timestamp())}",
                    'product_id': product_id,
                    'event_type': 'herd_behavior_detected',
                    'timestamp': datetime.now().isoformat(),
                    'metrics': {
                        'current_count': current_count,
                        'baseline_mean': round(mean, 2),
                        'baseline_std': round(std, 2),
                        'z_score': round(z_score, 2),
                        'threshold': DETECTION_THRESHOLD,
                        'window_seconds': CURRENT_WINDOW_SECONDS
                    },
                    'severity': 'high' if z_score > 5 else 'medium',
                    'message': f"Herd behavior detected for {product_id}: {current_count} events (baseline: {mean:.1f} ± {std:.1f})",
                    'product_info': {
                        'category': event.get('category', 'unknown'),
                        'price': event.get('price', 0)
                    }
                }
                
                # Send alert to Kafka
                await alerts_topic.send(
                    key=product_id.encode('utf-8'),
                    value=json.dumps(alert).encode('utf-8')
                )
                
                stats.mark_alerted()
                
                print(f"\n🔥 ALERT: Herd behavior detected!")
                print(f"   Product: {product_id}")
                print(f"   Current: {current_count} events")
                print(f"   Baseline: {mean:.1f} ± {std:.1f}")
                print(f"   Z-score: {z_score:.2f}")
                print(f"   Severity: {alert['severity']}")
                print()
            
        except Exception as e:
            print(f"❌ Error processing event: {e}")
            continue


@app.timer(interval=30.0)  # Every 30 seconds (matches window size)
async def update_baselines():
    """Periodically update baseline statistics for all products"""
    if not product_stats:
        print(f"⏰ Baseline timer tick - no products tracked yet")
        return
        
    for product_id, stats in product_stats.items():
        stats.update_baseline()
        current = stats.get_current_count()
        mean, std = stats.get_baseline_stats()
        print(f"  {product_id}: current={current}, baseline_samples={len(stats.baseline_counts)}, mean={mean:.1f}, std={std:.1f}")
    
    print(f"📈 Updated baselines for {len(product_stats)} products")


@app.timer(interval=300.0)  # Every 5 minutes
async def print_statistics():
    """Print summary statistics"""
    if not product_stats:
        return
    
    print("\n" + "="*60)
    print("📊 SYSTEM STATISTICS")
    print("="*60)
    print(f"Products tracked: {len(product_stats)}")
    
    # Top 5 most active products
    sorted_products = sorted(
        product_stats.items(),
        key=lambda x: x[1].total_events,
        reverse=True
    )[:5]
    
    print("\n🔥 Top 5 Most Active Products:")
    for i, (pid, stats) in enumerate(sorted_products, 1):
        current = stats.get_current_count()
        mean, std = stats.get_baseline_stats()
        print(f"   {i}. {pid}")
        print(f"      Total events: {stats.total_events}")
        print(f"      Current window: {current}")
        print(f"      Baseline: {mean:.1f} ± {std:.1f}")
    
    print("="*60 + "\n")


@app.timer(interval=3600.0)  # Every hour
async def cleanup_inactive_products():
    """Remove products with no recent activity"""
    cutoff = datetime.now() - timedelta(hours=2)
    to_remove = []
    
    for product_id, stats in product_stats.items():
        if stats.current_window_events:
            last_event = max(stats.current_window_events)
            if last_event < cutoff:
                to_remove.append(product_id)
        elif stats.total_events == 0:
            to_remove.append(product_id)
    
    for product_id in to_remove:
        del product_stats[product_id]
    
    if to_remove:
        print(f"🧹 Cleaned up {len(to_remove)} inactive products")


if __name__ == '__main__':
    # This is for reference - use faust CLI to run
    print("Use: faust -A faust_app worker -l info")
