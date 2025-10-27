# Complete Setup Guide for VS Code

## 🎯 Quick Start Checklist

- [ ] Java installed (for Kafka)
- [ ] Node.js installed
- [ ] Python 3.8+ installed
- [ ] Kafka downloaded and extracted to C:\kafka
- [ ] All dependencies installed

## 📋 Step-by-Step Setup

### Phase 1: Prerequisites

#### 1. Install Java (if needed)
```powershell
# Check Java version
java -version

# If not installed, download from:
# https://adoptium.net/
# Install and verify
```

#### 2. Install Node.js
```powershell
# Check Node version
node --version
npm --version

# Should be v16+ and npm 8+
```

#### 3. Install Python
```powershell
# Check Python version
python --version

# Should be 3.8 or higher
```

### Phase 2: Kafka Setup

#### 1. Download Kafka
- Visit: https://kafka.apache.org/downloads
- Download: kafka_2.13-3.6.0.tgz (or latest)
- Extract to: `C:\kafka`

#### 2. Configure Kafka
Edit `C:\kafka\config\server.properties`:
```properties
log.dirs=C:/kafka/kafka-logs
```

#### 3. Test Kafka Installation
```powershell
cd C:\kafka
dir bin\windows
# You should see .bat files
```

### Phase 3: Install Project Dependencies

#### 1. Collector Service
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\collector
npm install express kafkajs dotenv cors uuid
```

#### 2. Stream Processor
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\stream_processor
pip install faust-streaming aiokafka python-dotenv
```

#### 3. Backend
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\backend
pip install fastapi uvicorn[standard] aiokafka websockets python-dotenv requests
```

#### 4. Frontend
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\frontend\herd-dashboard
npm install
```

### Phase 4: Create Environment Files

#### Collector .env
Create `collector/.env`:
```env
PORT=3000
KAFKA_BROKER=localhost:9092
KAFKA_TOPIC=user_events
```

#### Stream Processor .env
Create `stream_processor/.env`:
```env
KAFKA_BROKER=localhost:9092
INPUT_TOPIC=user_events
OUTPUT_TOPIC=alerts
DETECTION_THRESHOLD=3
MIN_EVENT_COUNT=5
```

#### Backend .env
Create `backend/.env`:
```env
KAFKA_BROKER=localhost:9092
ALERTS_TOPIC=alerts
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## 🚀 Running the System

### Open VS Code
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter
code .
```

### Terminal Configuration in VS Code

Open 6 terminals in VS Code (Terminal → New Terminal, or split terminals):

#### Terminal 1: Zookeeper
```powershell
cd C:\kafka
.\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
```
**Wait for:** `binding to port 0.0.0.0/0.0.0.0:2181`

#### Terminal 2: Kafka Broker
```powershell
cd C:\kafka
.\bin\windows\kafka-server-start.bat .\config\server.properties
```
**Wait for:** `[KafkaServer id=0] started`

#### Terminal 3: Create Topics (one-time)
```powershell
cd C:\kafka
.\bin\windows\kafka-topics.bat --create --topic user_events --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
.\bin\windows\kafka-topics.bat --create --topic alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```
**After creating topics, you can reuse this terminal for monitoring**

#### Terminal 4: Collector Service
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\collector
npm start
```
**Wait for:** `Collector listening on port 3000`

#### Terminal 5: Stream Processor
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\stream_processor
faust -A faust_app worker -l info
```
**Wait for:** `[Worker] Starting...`

#### Terminal 6: FastAPI Backend
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
**Wait for:** `Uvicorn running on http://0.0.0.0:8000`

#### Terminal 7: React Dashboard
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\frontend\herd-dashboard
npm start
```
**Wait for:** Browser opens at `http://localhost:3001`

## ✅ Verification Steps

### 1. Check Kafka Topics
```powershell
cd C:\kafka
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```
Should show: `user_events` and `alerts`

### 2. Test Collector
```powershell
curl -X POST http://localhost:3000/track -H "Content-Type: application/json" -d "{\"event_type\":\"view_product\",\"product_id\":\"test-123\"}"
```

### 3. Monitor Kafka Messages
```powershell
cd C:\kafka
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic user_events --from-beginning
```

### 4. Check Backend API
Open browser: http://localhost:8000/docs

### 5. Open Dashboard
Open browser: http://localhost:3001

## 🧪 Testing

### Option 1: Use Test HTML Page
Open `tools/test_page.html` in browser and click buttons

### Option 2: Run Event Generator
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\tools
python event_generator.py
```

## 🛑 Stopping the System

Stop in reverse order:
1. Stop React (Ctrl+C in Terminal 7)
2. Stop Backend (Ctrl+C in Terminal 6)
3. Stop Stream Processor (Ctrl+C in Terminal 5)
4. Stop Collector (Ctrl+C in Terminal 4)
5. Stop Kafka (Ctrl+C in Terminal 2)
6. Stop Zookeeper (Ctrl+C in Terminal 1)

## 🔧 Troubleshooting

### Kafka Issues

**Problem:** "The input line is too long"
**Solution:** Ensure Kafka is in `C:\kafka` (short path)

**Problem:** Port 9092 in use
```powershell
netstat -ano | findstr :9092
taskkill /PID <PID> /F
```

**Problem:** Topics not created
```powershell
# Delete and recreate
.\bin\windows\kafka-topics.bat --delete --topic user_events --bootstrap-server localhost:9092
# Then create again
```

### Python Issues

**Problem:** Faust not found
```powershell
pip install faust-streaming --upgrade
```

**Problem:** aiokafka errors
```powershell
pip install aiokafka --upgrade
```

### Node.js Issues

**Problem:** kafkajs connection timeout
- Ensure Kafka is running
- Check `localhost:9092` is accessible

**Problem:** Port 3000 in use
- Change PORT in `collector/.env`

### React Issues

**Problem:** Port 3000 in use (conflicts with collector)
- React will auto-suggest port 3001
- Accept it by pressing 'Y'

## 📊 Monitoring Commands

### View all Kafka topics
```powershell
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```

### Monitor user_events
```powershell
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic user_events --from-beginning
```

### Monitor alerts
```powershell
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic alerts --from-beginning
```

### Check consumer groups
```powershell
.\bin\windows\kafka-consumer-groups.bat --bootstrap-server localhost:9092 --list
```

## 🎯 Success Indicators

✅ Zookeeper running on port 2181  
✅ Kafka running on port 9092  
✅ Topics `user_events` and `alerts` exist  
✅ Collector API responding on port 3000  
✅ Stream processor consuming events  
✅ Backend API on port 8000  
✅ Dashboard visible on port 3001  
✅ WebSocket connection established  

## 📝 Next Steps

1. Open test page and generate events
2. Watch Terminal 5 for anomaly detection logs
3. See alerts appear in dashboard
4. Configure Slack/Email notifications
5. Customize detection thresholds

## 🆘 Getting Help

- Check logs in each terminal
- Verify all services are running
- Ensure no port conflicts
- Check firewall settings
- Verify Java, Node, Python versions

## 🔗 Useful URLs

- Collector API: http://localhost:3000
- Backend API Docs: http://localhost:8000/docs
- WebSocket: ws://localhost:8000/ws
- Dashboard: http://localhost:3001
- Kafka: localhost:9092
- Zookeeper: localhost:2181
