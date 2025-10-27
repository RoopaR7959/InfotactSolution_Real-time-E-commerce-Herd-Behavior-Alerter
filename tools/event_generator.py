"""
Event Generator for Load Testing and Spike Simulation
Generates realistic user events and sends them to the collector service
"""

import requests
import time
import random
import uuid
from datetime import datetime
from typing import List, Dict
import argparse
import sys

# Configuration
COLLECTOR_URL = "http://localhost:3000/track"
BATCH_URL = "http://localhost:3000/track/batch"

# Product catalog
PRODUCTS = [
    {"id": "prod-001", "name": "Wireless Headphones", "category": "electronics", "price": 299.99},
    {"id": "prod-002", "name": "Smart Watch", "category": "electronics", "price": 399.99},
    {"id": "prod-003", "name": "Laptop Stand", "category": "accessories", "price": 79.99},
    {"id": "prod-004", "name": "Mechanical Keyboard", "category": "electronics", "price": 149.99},
    {"id": "prod-005", "name": "USB-C Hub", "category": "accessories", "price": 49.99},
    {"id": "prod-006", "name": "Webcam HD", "category": "electronics", "price": 89.99},
]

# Event type distribution (realistic e-commerce behavior)
EVENT_TYPES = {
    "view_product": 0.70,  # 70% views
    "add_to_cart": 0.20,   # 20% add to cart
    "purchase": 0.10       # 10% purchase
}


class EventGenerator:
    """Generate and send events to the collector"""
    
    def __init__(self, collector_url: str = COLLECTOR_URL):
        self.collector_url = collector_url
        self.events_sent = 0
        self.errors = 0
        self.session_id = f"sess-{int(time.time())}-{uuid.uuid4().hex[:8]}"
        self.user_id = f"user-{random.randint(1000, 9999)}"
    
    def generate_event(self, product: Dict = None, event_type: str = None) -> Dict:
        """Generate a single event"""
        
        if product is None:
            product = random.choice(PRODUCTS)
        
        if event_type is None:
            # Choose event type based on distribution
            rand = random.random()
            cumulative = 0
            for etype, prob in EVENT_TYPES.items():
                cumulative += prob
                if rand <= cumulative:
                    event_type = etype
                    break
        
        event = {
            "event_id": str(uuid.uuid4()),
            "event_type": event_type,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "product_id": product["id"],
            "category": product["category"],
            "price": product["price"],
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "metadata": {
                "page": "product-list",
                "referrer": "test-generator"
            }
        }
        
        return event
    
    def send_event(self, event: Dict) -> bool:
        """Send a single event to the collector"""
        try:
            response = requests.post(
                self.collector_url,
                json=event,
                timeout=5
            )
            
            if response.status_code == 200:
                self.events_sent += 1
                return True
            else:
                self.errors += 1
                print(f"❌ Error: {response.status_code} - {response.text}")
                return False
        
        except Exception as e:
            self.errors += 1
            print(f"❌ Exception: {e}")
            return False
    
    def send_batch(self, events: List[Dict]) -> bool:
        """Send multiple events in a batch"""
        try:
            response = requests.post(
                BATCH_URL,
                json={"events": events},
                timeout=10
            )
            
            if response.status_code == 200:
                self.events_sent += len(events)
                return True
            else:
                self.errors += len(events)
                print(f"❌ Batch error: {response.status_code}")
                return False
        
        except Exception as e:
            self.errors += len(events)
            print(f"❌ Batch exception: {e}")
            return False
    
    def simulate_normal_traffic(self, duration_seconds: int = 60, rate_per_second: float = 2):
        """Simulate normal traffic across all products"""
        print(f"\n📊 Simulating normal traffic...")
        print(f"   Duration: {duration_seconds} seconds")
        print(f"   Rate: {rate_per_second} events/second")
        print(f"   Total events: ~{int(duration_seconds * rate_per_second)}")
        print()
        
        start_time = time.time()
        interval = 1.0 / rate_per_second
        
        while time.time() - start_time < duration_seconds:
            event = self.generate_event()
            self.send_event(event)
            
            if self.events_sent % 10 == 0:
                elapsed = time.time() - start_time
                print(f"📈 Sent {self.events_sent} events in {elapsed:.1f}s (errors: {self.errors})")
            
            time.sleep(interval)
        
        print(f"\n✅ Normal traffic simulation complete")
        print(f"   Total sent: {self.events_sent}")
        print(f"   Errors: {self.errors}")
    
    def simulate_spike(self, product_id: str, num_events: int = 50, duration_seconds: int = 5):
        """Simulate a spike in activity for a specific product"""
        product = next((p for p in PRODUCTS if p["id"] == product_id), None)
        
        if not product:
            print(f"❌ Product {product_id} not found")
            return
        
        print(f"\n🔥 Simulating spike for {product['name']} ({product_id})")
        print(f"   Events: {num_events}")
        print(f"   Duration: {duration_seconds} seconds")
        print(f"   Rate: {num_events / duration_seconds:.1f} events/second")
        print()
        
        start_time = time.time()
        interval = duration_seconds / num_events
        
        for i in range(num_events):
            event = self.generate_event(product=product)
            self.send_event(event)
            
            if (i + 1) % 10 == 0:
                elapsed = time.time() - start_time
                print(f"🔥 Sent {i + 1}/{num_events} events in {elapsed:.1f}s")
            
            time.sleep(interval)
        
        elapsed = time.time() - start_time
        print(f"\n✅ Spike simulation complete")
        print(f"   Total sent: {num_events}")
        print(f"   Duration: {elapsed:.1f}s")
        print(f"   Actual rate: {num_events / elapsed:.1f} events/second")
    
    def simulate_multiple_spikes(self, product_ids: List[str], delay_between: int = 10):
        """Simulate spikes on multiple products with delays"""
        print(f"\n🔥 Simulating multiple spikes...")
        print(f"   Products: {len(product_ids)}")
        print(f"   Delay between spikes: {delay_between} seconds")
        print()
        
        for i, product_id in enumerate(product_ids, 1):
            print(f"\n--- Spike {i}/{len(product_ids)} ---")
            self.simulate_spike(product_id, num_events=50, duration_seconds=5)
            
            if i < len(product_ids):
                print(f"\n⏳ Waiting {delay_between} seconds before next spike...")
                time.sleep(delay_between)
        
        print(f"\n✅ All spikes complete")
    
    def simulate_realistic_scenario(self, duration_minutes: int = 10):
        """Simulate a realistic scenario with normal traffic and occasional spikes"""
        print(f"\n🎯 Simulating realistic scenario...")
        print(f"   Duration: {duration_minutes} minutes")
        print(f"   Normal traffic: 2 events/second")
        print(f"   Random spikes: Every 2-3 minutes")
        print()
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        last_spike_time = start_time
        
        while time.time() < end_time:
            # Normal traffic
            event = self.generate_event()
            self.send_event(event)
            
            # Check if it's time for a spike
            if time.time() - last_spike_time > random.randint(120, 180):
                spike_product = random.choice(PRODUCTS)
                print(f"\n🔥 Random spike triggered for {spike_product['name']}")
                self.simulate_spike(spike_product["id"], num_events=30, duration_seconds=3)
                last_spike_time = time.time()
            
            time.sleep(0.5)  # 2 events per second
        
        print(f"\n✅ Realistic scenario complete")
        print(f"   Total events: {self.events_sent}")
        print(f"   Errors: {self.errors}")


def main():
    parser = argparse.ArgumentParser(description="Event Generator for Herd Behavior Alerter")
    parser.add_argument("--mode", choices=["normal", "spike", "multi-spike", "realistic"], 
                        default="normal", help="Simulation mode")
    parser.add_argument("--duration", type=int, default=60, 
                        help="Duration in seconds (for normal/realistic mode)")
    parser.add_argument("--rate", type=float, default=2.0, 
                        help="Events per second (for normal mode)")
    parser.add_argument("--product", type=str, default="prod-001", 
                        help="Product ID for spike mode")
    parser.add_argument("--events", type=int, default=50, 
                        help="Number of events for spike mode")
    parser.add_argument("--url", type=str, default=COLLECTOR_URL, 
                        help="Collector URL")
    
    args = parser.parse_args()
    
    generator = EventGenerator(collector_url=args.url)
    
    print("=" * 60)
    print("🧪 HERD BEHAVIOR EVENT GENERATOR")
    print("=" * 60)
    
    try:
        if args.mode == "normal":
            generator.simulate_normal_traffic(
                duration_seconds=args.duration,
                rate_per_second=args.rate
            )
        
        elif args.mode == "spike":
            generator.simulate_spike(
                product_id=args.product,
                num_events=args.events,
                duration_seconds=5
            )
        
        elif args.mode == "multi-spike":
            generator.simulate_multiple_spikes(
                product_ids=["prod-001", "prod-002", "prod-003"],
                delay_between=10
            )
        
        elif args.mode == "realistic":
            generator.simulate_realistic_scenario(
                duration_minutes=args.duration // 60 or 10
            )
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Interrupted by user")
    
    print("\n" + "=" * 60)
    print("📊 FINAL STATISTICS")
    print("=" * 60)
    print(f"Events sent: {generator.events_sent}")
    print(f"Errors: {generator.errors}")
    print(f"Success rate: {(generator.events_sent / (generator.events_sent + generator.errors) * 100):.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    main()
