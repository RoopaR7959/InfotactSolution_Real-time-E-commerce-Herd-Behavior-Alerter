"""
Integration Test Suite
Tests the complete pipeline from event generation to alert detection
"""

import requests
import time
import json
from datetime import datetime

# Service URLs
COLLECTOR_URL = "http://localhost:3000"
BACKEND_URL = "http://localhost:8000"

def test_collector_health():
    """Test collector service health"""
    print("\n🧪 Testing Collector Health...")
    try:
        response = requests.get(f"{COLLECTOR_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Collector is healthy")
            print(f"   Kafka connected: {data.get('kafka_connected')}")
            return True
        else:
            print(f"❌ Collector unhealthy: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Collector not reachable: {e}")
        return False

def test_backend_health():
    """Test backend service health"""
    print("\n🧪 Testing Backend Health...")
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend is healthy")
            print(f"   Kafka connected: {data.get('kafka_connected')}")
            print(f"   WebSocket clients: {data.get('websocket_clients')}")
            return True
        else:
            print(f"❌ Backend unhealthy: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend not reachable: {e}")
        return False

def test_send_event():
    """Test sending a single event"""
    print("\n🧪 Testing Event Sending...")
    event = {
        "event_type": "view_product",
        "product_id": "test-prod-001",
        "category": "test",
        "price": 99.99
    }
    
    try:
        response = requests.post(f"{COLLECTOR_URL}/track", json=event, timeout=5)
        if response.status_code == 200:
            print(f"✅ Event sent successfully")
            return True
        else:
            print(f"❌ Failed to send event: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error sending event: {e}")
        return False

def test_backend_api():
    """Test backend API endpoints"""
    print("\n🧪 Testing Backend API...")
    
    endpoints = [
        "/api/alerts",
        "/api/stats",
        "/api/products/trending"
    ]
    
    all_passed = True
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BACKEND_URL}{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"✅ {endpoint} - OK")
            else:
                print(f"❌ {endpoint} - Failed ({response.status_code})")
                all_passed = False
        except Exception as e:
            print(f"❌ {endpoint} - Error: {e}")
            all_passed = False
    
    return all_passed

def run_all_tests():
    """Run all integration tests"""
    print("=" * 60)
    print("🧪 INTEGRATION TEST SUITE")
    print("=" * 60)
    
    results = {
        "Collector Health": test_collector_health(),
        "Backend Health": test_backend_health(),
        "Event Sending": test_send_event(),
        "Backend API": test_backend_api()
    }
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)
    
    return all(results.values())

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
