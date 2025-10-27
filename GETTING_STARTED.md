# 🎉 Getting Started with Herd Behavior Alerter

Welcome! This guide will help you get the system up and running quickly.

## 📚 Documentation Guide

We have several documentation files to help you:

| Document | Purpose | When to Use |
|----------|---------|-------------|
| **README.md** | Project overview and features | First read |
| **QUICKSTART.md** | 15-minute setup guide | Getting started |
| **RUN_ORDER.md** | Detailed startup instructions | Running the system |
| **SETUP_GUIDE.md** | Comprehensive setup with troubleshooting | Detailed setup |
| **PROJECT_SUMMARY.md** | Complete project documentation | Understanding architecture |
| **GETTING_STARTED.md** | This file - navigation guide | Finding what you need |

## 🚀 Quick Navigation

### I want to...

#### ...understand what this project does
→ Read **README.md** (5 minutes)

#### ...get it running as fast as possible
→ Follow **QUICKSTART.md** (15 minutes)

#### ...understand the exact startup sequence
→ Follow **RUN_ORDER.md** (detailed step-by-step)

#### ...install all dependencies automatically
→ Run `install.ps1` script

#### ...understand the architecture
→ Read **PROJECT_SUMMARY.md**

#### ...troubleshoot issues
→ Check **SETUP_GUIDE.md** troubleshooting section

#### ...test the system
→ Use `tools/test_page.html` or `tools/event_generator.py`

#### ...configure Slack/Email alerts
→ Edit `backend/.env` (see backend/README.md)

#### ...understand the detection algorithm
→ Read **PROJECT_SUMMARY.md** → Detection Algorithm section

#### ...deploy to production
→ Read **PROJECT_SUMMARY.md** → Deployment Considerations

## 📋 Pre-Installation Checklist

Before you start, make sure you have:

- [ ] **Windows OS** (this guide is for Windows)
- [ ] **Java JDK 8 or 11** installed
- [ ] **Node.js v16+** installed
- [ ] **Python 3.8+** installed
- [ ] **VS Code** (recommended) or any terminal
- [ ] **Internet connection** for downloading Kafka and dependencies
- [ ] **~2GB free disk space** for Kafka and dependencies

### Check Your Installation

```powershell
# Check Java
java -version

# Check Node.js
node --version
npm --version

# Check Python
python --version
pip --version
```

All commands should work without errors.

## 🎯 Recommended Learning Path

### Day 1: Setup and Understanding (2-3 hours)
1. Read **README.md** (5 min)
2. Read **QUICKSTART.md** (5 min)
3. Download and setup Kafka (30 min)
4. Run `install.ps1` to install dependencies (10 min)
5. Follow **RUN_ORDER.md** to start all services (20 min)
6. Test with `tools/test_page.html` (10 min)
7. Explore the dashboard (10 min)

### Day 2: Deep Dive (2-3 hours)
1. Read **PROJECT_SUMMARY.md** (20 min)
2. Understand each component:
   - Read `collector/README.md` (10 min)
   - Read `stream_processor/README.md` (10 min)
   - Read `backend/README.md` (10 min)
   - Read `frontend/herd-dashboard/README.md` (10 min)
3. Run different test scenarios (30 min)
4. Experiment with detection thresholds (20 min)

### Day 3: Customization (2-3 hours)
1. Configure Slack/Email notifications (20 min)
2. Customize dashboard UI (30 min)
3. Tune detection parameters (20 min)
4. Create custom test scenarios (30 min)
5. Review monitoring and logs (20 min)

## 🔧 Installation Methods

### Method 1: Automated (Recommended)
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter
.\install.ps1
```

### Method 2: Manual
Follow the detailed steps in **SETUP_GUIDE.md**

### Method 3: Step-by-Step
Follow **QUICKSTART.md** for guided installation

## 🧪 Testing Strategies

### Quick Test (2 minutes)
```powershell
# Open test page
start tools/test_page.html

# Click "Simulate Spike on Product 1"
# Watch dashboard for alerts
```

### Integration Test (5 minutes)
```powershell
cd tools
python test_integration.py
```

### Load Test (10 minutes)
```powershell
cd tools
python event_generator.py --mode realistic --duration 600
```

## 📊 Understanding the System

### Data Flow
```
1. Browser → Sends event → Collector (Port 3000)
2. Collector → Publishes → Kafka (user_events topic)
3. Stream Processor → Consumes → Detects anomaly
4. Stream Processor → Publishes → Kafka (alerts topic)
5. Backend → Consumes → Broadcasts via WebSocket
6. Dashboard → Receives → Displays alert
```

### Key Concepts

**Herd Behavior:** Sudden, anomalous spike in user activity on a product

**Baseline:** Historical average activity (30-minute window)

**Z-Score:** Statistical measure of how unusual current activity is

**Threshold:** Z-score value that triggers an alert (default: 3.0)

**Alert:** Notification sent when herd behavior is detected

## 🎓 Learning Resources

### Understanding Stream Processing
- Read `stream_processor/README.md`
- Faust documentation: https://faust.readthedocs.io/

### Understanding Kafka
- Read `kafka_setup/setup_instructions.md`
- Kafka quickstart: https://kafka.apache.org/quickstart

### Understanding FastAPI
- Read `backend/README.md`
- FastAPI docs: https://fastapi.tiangolo.com/

### Understanding React
- Read `frontend/herd-dashboard/README.md`
- React docs: https://react.dev/

## 🆘 Getting Help

### Common Issues

**Kafka won't start**
→ Check Java installation
→ See `kafka_setup/setup_instructions.md`

**Dependencies won't install**
→ Check Node.js and Python versions
→ Run as administrator if needed

**Services won't connect**
→ Check all services are running
→ Verify ports are not in use
→ Check firewall settings

**No alerts appearing**
→ Wait 3-5 minutes for baseline
→ Generate more events
→ Check stream processor logs

### Where to Look

1. **Error in Collector?** → Check Terminal 4 logs
2. **Error in Stream Processor?** → Check Terminal 5 logs
3. **Error in Backend?** → Check Terminal 6 logs
4. **Error in Dashboard?** → Check browser console (F12)
5. **Kafka issues?** → Check Terminals 1 & 2

### Documentation Files

- **General issues:** SETUP_GUIDE.md
- **Kafka issues:** kafka_setup/setup_instructions.md
- **Collector issues:** collector/README.md
- **Stream processor issues:** stream_processor/README.md
- **Backend issues:** backend/README.md
- **Dashboard issues:** frontend/herd-dashboard/README.md

## 🎯 Success Criteria

You'll know the system is working when:

✅ All 7 terminals are running without errors  
✅ Dashboard shows "Connected" (green dot)  
✅ Test page can send events  
✅ Events appear in Kafka topics  
✅ Stream processor logs show processing  
✅ Alerts appear in dashboard after spike  
✅ Browser notifications work (if enabled)  

## 🚀 Next Steps After Setup

1. **Explore the Dashboard**
   - Watch real-time updates
   - View trending products
   - Check alert history
   - Review statistics

2. **Run Test Scenarios**
   - Normal traffic
   - Single product spike
   - Multiple product spikes
   - Realistic simulation

3. **Configure Notifications**
   - Set up Slack webhook
   - Configure email SMTP
   - Test notifications

4. **Customize Detection**
   - Adjust thresholds
   - Change window sizes
   - Tune for your data

5. **Monitor Performance**
   - Check Kafka lag
   - Review processing times
   - Monitor memory usage

## 📞 Support

This is an educational project. For issues:

1. Check the relevant README file
2. Review SETUP_GUIDE.md troubleshooting
3. Check terminal logs for errors
4. Verify all prerequisites are met

## 🎉 You're Ready!

Choose your path:

- **Quick Start:** Go to **QUICKSTART.md**
- **Detailed Setup:** Go to **SETUP_GUIDE.md**
- **Run Now:** Go to **RUN_ORDER.md**
- **Learn More:** Go to **PROJECT_SUMMARY.md**

Happy coding! 🚀
