# 🎯 Complete Run Order Guide

This document provides the exact order and commands to run the entire system.

## Prerequisites

✅ Java installed  
✅ Node.js installed  
✅ Python installed  
✅ Kafka downloaded to C:\kafka  
✅ All dependencies installed  

## Terminal Setup

You will need **7 terminals** in VS Code. Open them all before starting.

```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter
code .
```

Then open 7 terminal windows in VS Code (Terminal → New Terminal)

---

## 🟢 Terminal 1: Zookeeper

**Purpose:** Kafka coordination service

**Command:**
```powershell
cd C:\kafka
.\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
```

**Wait for:**
```
binding to port 0.0.0.0/0.0.0.0:2181
```

**Status:** Keep running ✅

---

## 🟢 Terminal 2: Kafka Broker

**Purpose:** Message broker

**Command:**
```powershell
cd C:\kafka
.\bin\windows\kafka-server-start.bat .\config\server.properties
```

**Wait for:**
```
[KafkaServer id=0] started
```

**Status:** Keep running ✅

---

## 🟢 Terminal 3: Create Kafka Topics (One-time)

**Purpose:** Create required topics

**Commands:**
```powershell
cd C:\kafka

# Create user_events topic
.\bin\windows\kafka-topics.bat --create --topic user_events --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1

# Create alerts topic
.\bin\windows\kafka-topics.bat --create --topic alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1

# Verify topics
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```

**Expected output:**
```
alerts
user_events
```

**After creating topics, you can use this terminal for monitoring:**
```powershell
# Monitor alerts topic
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic alerts --from-beginning
```

**Status:** Optional monitoring 📊

---

## 🟢 Terminal 4: Collector Service

**Purpose:** Receive events from browser and send to Kafka

**Command:**
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\collector
npm start
```

**Wait for:**
```
✅ Kafka producer connected successfully
🚀 Herd Alerter Collector Service
📡 Listening on port 3000
✨ Ready to collect events!
```

**Test:**
```powershell
# In a new terminal
curl http://localhost:3000/health
```

**Status:** Keep running ✅

---

## 🟢 Terminal 5: Stream Processor

**Purpose:** Consume events, detect anomalies, emit alerts

**Command:**
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\stream_processor
faust -A faust_app worker -l info
```

**Wait for:**
```
🚀 Stream processor started
📊 Configuration:
   - Detection threshold: 3.0 std deviations
   - Min event count: 5
✨ Ready to detect herd behavior!
```

**Status:** Keep running ✅

---

## 🟢 Terminal 6: Backend API + WebSocket

**Purpose:** Consume alerts, broadcast to dashboard, send notifications

**Command:**
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Wait for:**
```
🚀 Starting Herd Behavior Alerter Backend
✅ Kafka consumer started: alerts
📧 Notifier initialized:
   - Slack: ✅ Enabled / ❌ Disabled
   - Email: ✅ Enabled / ❌ Disabled
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Test:**
```powershell
# In a new terminal
curl http://localhost:8000/health
```

**Open API Docs:**
http://localhost:8000/docs

**Status:** Keep running ✅

---

## 🟢 Terminal 7: React Dashboard

**Purpose:** Real-time visualization dashboard

**Command:**
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\frontend\herd-dashboard
npm start
```

**Wait for:**
```
Compiled successfully!
You can now view herd-dashboard in the browser.
  Local:            http://localhost:3001
```

**Browser should auto-open to:** http://localhost:3001

**Status:** Keep running ✅

---

## ✅ Verification Steps

### 1. Check All Services

Run this in a new terminal:
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\tools
python test_integration.py
```

**Expected:** All tests pass ✅

### 2. Check Kafka Topics

```powershell
cd C:\kafka
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```

**Expected:**
```
alerts
user_events
```

### 3. Check Service Health

```powershell
# Collector
curl http://localhost:3000/health

# Backend
curl http://localhost:8000/health

# Dashboard
# Open http://localhost:3001 in browser
# Should show "Connected" with green dot
```

---

## 🧪 Testing the System

### Test 1: Manual Event

```powershell
curl -X POST http://localhost:3000/track -H "Content-Type: application/json" -d "{\"event_type\":\"view_product\",\"product_id\":\"prod-001\",\"price\":299.99}"
```

**Check:** Collector logs should show event tracked

### Test 2: Generate Test Event

```powershell
curl http://localhost:3000/test/generate
```

**Check:** Event appears in Kafka

### Test 3: Use Test Page

1. Open `tools/test_page.html` in browser
2. Click "🔥 Simulate Spike on Product 1"
3. Watch Terminal 5 (Stream Processor) for detection
4. Watch Dashboard for alert

### Test 4: Event Generator

```powershell
cd tools
python event_generator.py --mode spike --product prod-001 --events 50
```

**Expected:**
- Terminal 4: Shows 50 events tracked
- Terminal 5: Shows anomaly detected after ~30 seconds
- Terminal 6: Shows alert received and broadcasted
- Dashboard: Shows alert in "Trending Now"

---

## 📊 Monitoring Commands

### Monitor User Events
```powershell
cd C:\kafka
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic user_events --from-beginning
```

### Monitor Alerts
```powershell
cd C:\kafka
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic alerts --from-beginning
```

### Check Consumer Groups
```powershell
cd C:\kafka
.\bin\windows\kafka-consumer-groups.bat --bootstrap-server localhost:9092 --list
```

### View API Stats
```powershell
curl http://localhost:8000/api/stats
```

### View Trending Products
```powershell
curl http://localhost:8000/api/products/trending?hours=1
```

---

## 🛑 Shutdown Order

**Stop in REVERSE order:**

1. **Terminal 7:** Ctrl+C (React Dashboard)
2. **Terminal 6:** Ctrl+C (Backend)
3. **Terminal 5:** Ctrl+C (Stream Processor)
4. **Terminal 4:** Ctrl+C (Collector)
5. **Terminal 2:** Ctrl+C (Kafka)
6. **Terminal 1:** Ctrl+C (Zookeeper)

**Optional cleanup:**
```powershell
# Remove Kafka logs
Remove-Item -Recurse -Force C:\kafka\kafka-logs
Remove-Item -Recurse -Force C:\tmp\zookeeper
```

---

## 🔧 Troubleshooting

### Service won't start

**Check:**
1. Previous instance still running?
   ```powershell
   netstat -ano | findstr :<PORT>
   ```
2. Dependencies installed?
3. .env file exists?
4. Kafka running?

### No alerts appearing

**Reasons:**
1. Not enough baseline data (wait 3-5 minutes)
2. Spike not significant enough
3. Stream processor not running
4. Kafka topics don't exist

**Fix:**
1. Generate more events
2. Check stream processor logs
3. Verify Kafka topics exist
4. Lower detection threshold temporarily

### WebSocket disconnected

**Fix:**
1. Check backend is running
2. Check firewall settings
3. Refresh dashboard page

### Kafka errors

**Fix:**
1. Ensure Zookeeper started first
2. Check Java is installed
3. Verify Kafka path is C:\kafka
4. Check ports 2181 and 9092 are free

---

## 📝 Quick Reference

| Service | Port | URL | Status Check |
|---------|------|-----|--------------|
| Zookeeper | 2181 | - | `netstat -ano \| findstr :2181` |
| Kafka | 9092 | - | `netstat -ano \| findstr :9092` |
| Collector | 3000 | http://localhost:3000 | `curl http://localhost:3000/health` |
| Backend | 8000 | http://localhost:8000 | `curl http://localhost:8000/health` |
| Dashboard | 3001 | http://localhost:3001 | Open in browser |

---

## 🎯 Success Indicators

✅ All 7 terminals running without errors  
✅ Dashboard shows "Connected" status  
✅ Test events reach Kafka  
✅ Alerts detected and displayed  
✅ No error messages in logs  

---

## 🚀 Next Steps

1. **Run realistic simulation:**
   ```powershell
   python tools/event_generator.py --mode realistic --duration 600
   ```

2. **Configure Slack/Email:**
   - Edit `backend/.env`
   - Add webhook URL and SMTP settings

3. **Tune detection:**
   - Edit `stream_processor/.env`
   - Adjust thresholds based on your data

4. **Deploy to production:**
   - Use Docker/Kubernetes
   - Add authentication
   - Use proper database
   - Set up monitoring

---

**You're all set! 🎉**

The system is now running and ready to detect herd behavior in real-time.
