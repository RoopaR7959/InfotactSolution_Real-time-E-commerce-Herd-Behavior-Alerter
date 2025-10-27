# 🚀 Quick Start Guide

Get the Herd Behavior Alerter running in 15 minutes!

## Prerequisites Check

Before starting, ensure you have:

- [ ] **Java** (JDK 8 or 11) - `java -version`
- [ ] **Node.js** (v16+) - `node --version`
- [ ] **Python** (3.8+) - `python --version`
- [ ] **Kafka** downloaded to `C:\kafka`

## Step 1: Setup Kafka (5 minutes)

### Download Kafka
1. Visit https://kafka.apache.org/downloads
2. Download latest binary (e.g., kafka_2.13-3.6.0.tgz)
3. Extract to `C:\kafka`

### Configure Kafka
Edit `C:\kafka\config\server.properties`:
```properties
log.dirs=C:/kafka/kafka-logs
```

### Start Kafka Services

**Terminal 1 - Zookeeper:**
```powershell
cd C:\kafka
.\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
```

**Terminal 2 - Kafka Broker:**
```powershell
cd C:\kafka
.\bin\windows\kafka-server-start.bat .\config\server.properties
```

**Terminal 3 - Create Topics:**
```powershell
cd C:\kafka
.\bin\windows\kafka-topics.bat --create --topic user_events --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
.\bin\windows\kafka-topics.bat --create --topic alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
```

✅ **Verify:** Run `.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092`

## Step 2: Install Dependencies (3 minutes)

### Collector Service
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\collector
npm install
copy .env.example .env
```

### Stream Processor
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\stream_processor
pip install -r requirements.txt
copy .env.example .env
```

### Backend
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\backend
pip install -r requirements.txt
copy .env.example .env
```

### Frontend
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\frontend\herd-dashboard
npm install
```

## Step 3: Start All Services (2 minutes)

Open VS Code in the project directory:
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter
code .
```

### Terminal 4 - Collector Service
```powershell
cd collector
npm start
```
Wait for: `✅ Kafka producer connected successfully`

### Terminal 5 - Stream Processor
```powershell
cd stream_processor
faust -A faust_app worker -l info
```
Wait for: `✨ Ready to detect herd behavior!`

### Terminal 6 - Backend
```powershell
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Wait for: `Uvicorn running on http://0.0.0.0:8000`

### Terminal 7 - Frontend
```powershell
cd frontend\herd-dashboard
npm start
```
Wait for: Browser opens at `http://localhost:3001`

## Step 4: Test the System (5 minutes)

### Option 1: Use Test Page
1. Open `tools/test_page.html` in your browser
2. Click "🔥 Simulate Spike on Product 1"
3. Watch the dashboard for alerts (should appear in ~30 seconds)

### Option 2: Use Event Generator
```powershell
cd tools
python event_generator.py --mode spike --product prod-001 --events 50
```

### Option 3: Run Integration Tests
```powershell
cd tools
python test_integration.py
```

## Verification Checklist

- [ ] All 7 terminals are running without errors
- [ ] Collector shows: `Kafka producer connected`
- [ ] Stream processor shows: `Ready to detect herd behavior`
- [ ] Backend shows: `Kafka consumer started`
- [ ] Dashboard opens in browser
- [ ] Dashboard shows "Connected" status (green dot)
- [ ] Test page generates events successfully
- [ ] Alerts appear in dashboard after spike

## Common Issues & Quick Fixes

### Issue: Kafka won't start
**Fix:** Ensure Java is installed and `JAVA_HOME` is set

### Issue: Port conflicts
**Fix:** 
```powershell
netstat -ano | findstr :9092
netstat -ano | findstr :3000
netstat -ano | findstr :8000
```
Kill conflicting processes or change ports in `.env` files

### Issue: Topics don't exist
**Fix:**
```powershell
cd C:\kafka
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```
If missing, recreate them (see Step 1)

### Issue: WebSocket won't connect
**Fix:** Ensure backend is running and check browser console for errors

### Issue: No alerts appearing
**Fix:** 
1. Generate more events (need baseline first)
2. Wait 3-5 minutes for baseline to establish
3. Check stream processor logs for detection

## Next Steps

1. **Configure Notifications** (Optional)
   - Edit `backend/.env` with Slack webhook URL
   - Add email SMTP settings

2. **Customize Detection**
   - Edit `stream_processor/.env`
   - Adjust `DETECTION_THRESHOLD` (default: 3.0)
   - Adjust `MIN_EVENT_COUNT` (default: 5)

3. **Monitor Kafka**
   ```powershell
   cd C:\kafka
   .\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic alerts --from-beginning
   ```

4. **View API Docs**
   - Open http://localhost:8000/docs

5. **Run Realistic Simulation**
   ```powershell
   python tools/event_generator.py --mode realistic --duration 600
   ```

## Stopping the System

Stop services in reverse order:
1. Stop Frontend (Ctrl+C in Terminal 7)
2. Stop Backend (Ctrl+C in Terminal 6)
3. Stop Stream Processor (Ctrl+C in Terminal 5)
4. Stop Collector (Ctrl+C in Terminal 4)
5. Stop Kafka (Ctrl+C in Terminal 2)
6. Stop Zookeeper (Ctrl+C in Terminal 1)

## Getting Help

- Check `README.md` for detailed documentation
- Check `SETUP_GUIDE.md` for troubleshooting
- Check individual component READMEs in each directory
- Review logs in each terminal for error messages

## Success! 🎉

You now have a fully functional real-time herd behavior detection system!

**What you built:**
- High-throughput event ingestion pipeline
- Real-time anomaly detection engine
- Live WebSocket dashboard
- Alert notification system
- Complete monitoring solution

**Try these scenarios:**
1. Simulate normal traffic for 5 minutes
2. Trigger a spike on one product
3. Watch the alert appear in real-time
4. Check Slack/Email notifications (if configured)
5. View trending products in dashboard
