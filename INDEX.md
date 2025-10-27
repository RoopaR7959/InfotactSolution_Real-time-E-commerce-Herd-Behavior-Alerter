# 📚 Documentation Index

Complete guide to all documentation files in the Herd Behavior Alerter project.

## 🚀 Getting Started (Start Here!)

| Document | Description | Time | Audience |
|----------|-------------|------|----------|
| **[GETTING_STARTED.md](GETTING_STARTED.md)** | Navigation guide and learning path | 5 min | Everyone |
| **[README.md](README.md)** | Project overview and quick reference | 10 min | Everyone |
| **[QUICKSTART.md](QUICKSTART.md)** | 15-minute setup guide | 15 min | New users |

## 📖 Setup & Installation

| Document | Description | Time | Audience |
|----------|-------------|------|----------|
| **[SETUP_GUIDE.md](SETUP_GUIDE.md)** | Comprehensive setup with troubleshooting | 30 min | All users |
| **[RUN_ORDER.md](RUN_ORDER.md)** | Exact startup sequence and commands | 20 min | All users |
| **[install.ps1](install.ps1)** | Automated installation script | 5 min | All users |
| **[kafka_setup/setup_instructions.md](kafka_setup/setup_instructions.md)** | Kafka-specific setup | 15 min | All users |

## 🏗 Architecture & Design

| Document | Description | Time | Audience |
|----------|-------------|------|----------|
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | System architecture and diagrams | 20 min | Developers |
| **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** | Complete project documentation | 30 min | Everyone |

## 🔧 Component Documentation

### Collector Service
| Document | Description | Time |
|----------|-------------|------|
| **[collector/README.md](collector/README.md)** | Node.js collector service docs | 15 min |
| **[collector/package.json](collector/package.json)** | Dependencies and scripts | 2 min |
| **[collector/.env.example](collector/.env.example)** | Configuration template | 2 min |

### Stream Processor
| Document | Description | Time |
|----------|-------------|------|
| **[stream_processor/README.md](stream_processor/README.md)** | Faust processor docs | 15 min |
| **[stream_processor/requirements.txt](stream_processor/requirements.txt)** | Python dependencies | 2 min |
| **[stream_processor/.env.example](stream_processor/.env.example)** | Configuration template | 2 min |

### Backend API
| Document | Description | Time |
|----------|-------------|------|
| **[backend/README.md](backend/README.md)** | FastAPI backend docs | 20 min |
| **[backend/requirements.txt](backend/requirements.txt)** | Python dependencies | 2 min |
| **[backend/.env.example](backend/.env.example)** | Configuration template | 2 min |

### Frontend Dashboard
| Document | Description | Time |
|----------|-------------|------|
| **[frontend/herd-dashboard/README.md](frontend/herd-dashboard/README.md)** | React dashboard docs | 15 min |
| **[frontend/herd-dashboard/package.json](frontend/herd-dashboard/package.json)** | Dependencies and scripts | 2 min |

### Testing Tools
| Document | Description | Time |
|----------|-------------|------|
| **[tools/README.md](tools/README.md)** | Testing tools documentation | 10 min |

## 🧪 Testing & Validation

| File | Description | Usage |
|------|-------------|-------|
| **[tools/test_page.html](tools/test_page.html)** | Interactive test page | Open in browser |
| **[tools/tracker.js](tools/tracker.js)** | Reusable tracking library | Include in HTML |
| **[tools/tracker_example.html](tools/tracker_example.html)** | Tracker usage examples | Open in browser |
| **[tools/event_generator.py](tools/event_generator.py)** | Load testing script | `python event_generator.py` |
| **[tools/test_integration.py](tools/test_integration.py)** | Integration tests | `python test_integration.py` |

## 📋 Quick Reference Guides

### Installation Commands

```powershell
# Automated installation
.\install.ps1

# Manual installation
cd collector && npm install
cd stream_processor && pip install -r requirements.txt
cd backend && pip install -r requirements.txt
cd frontend\herd-dashboard && npm install
```

### Startup Commands

```powershell
# Terminal 1: Zookeeper
cd C:\kafka
.\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties

# Terminal 2: Kafka
cd C:\kafka
.\bin\windows\kafka-server-start.bat .\config\server.properties

# Terminal 3: Create topics (one-time)
cd C:\kafka
.\bin\windows\kafka-topics.bat --create --topic user_events --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
.\bin\windows\kafka-topics.bat --create --topic alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1

# Terminal 4: Collector
cd collector
npm start

# Terminal 5: Stream Processor
cd stream_processor
faust -A faust_app worker -l info

# Terminal 6: Backend
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 7: Dashboard
cd frontend\herd-dashboard
npm start
```

### Testing Commands

```powershell
# Integration tests
cd tools
python test_integration.py

# Generate spike
python event_generator.py --mode spike --product prod-001 --events 50

# Realistic simulation
python event_generator.py --mode realistic --duration 600

# Open test page
start tools/test_page.html
```

### Monitoring Commands

```powershell
# Monitor user events
cd C:\kafka
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic user_events --from-beginning

# Monitor alerts
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic alerts --from-beginning

# Check health
curl http://localhost:3000/health
curl http://localhost:8000/health

# View API docs
start http://localhost:8000/docs
```

## 🎯 Use Case Guides

### I want to...

#### Set up the system for the first time
1. Read [GETTING_STARTED.md](GETTING_STARTED.md)
2. Follow [QUICKSTART.md](QUICKSTART.md)
3. Run `install.ps1`
4. Follow [RUN_ORDER.md](RUN_ORDER.md)

#### Understand the architecture
1. Read [ARCHITECTURE.md](ARCHITECTURE.md)
2. Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
3. Review component READMEs

#### Test the system
1. Open `tools/test_page.html`
2. Run `python tools/event_generator.py`
3. Run `python tools/test_integration.py`

#### Configure notifications
1. Edit `backend/.env`
2. Add Slack webhook URL
3. Add SMTP settings
4. Read [backend/README.md](backend/README.md)

#### Tune detection parameters
1. Edit `stream_processor/.env`
2. Adjust `DETECTION_THRESHOLD`
3. Adjust `MIN_EVENT_COUNT`
4. Read [stream_processor/README.md](stream_processor/README.md)

#### Deploy to production
1. Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) → Deployment section
2. Read [ARCHITECTURE.md](ARCHITECTURE.md) → Production setup
3. Implement security measures
4. Set up monitoring

#### Troubleshoot issues
1. Check [SETUP_GUIDE.md](SETUP_GUIDE.md) → Troubleshooting
2. Check component-specific README
3. Review terminal logs
4. Check [RUN_ORDER.md](RUN_ORDER.md) → Troubleshooting

## 📊 File Structure

```
herd-alerter/
├── 📄 INDEX.md (this file)
├── 📄 GETTING_STARTED.md
├── 📄 README.md
├── 📄 QUICKSTART.md
├── 📄 RUN_ORDER.md
├── 📄 SETUP_GUIDE.md
├── 📄 ARCHITECTURE.md
├── 📄 PROJECT_SUMMARY.md
├── 📄 install.ps1
├── 📄 .gitignore
│
├── 📁 collector/
│   ├── 📄 README.md
│   ├── 📄 index.js
│   ├── 📄 package.json
│   └── 📄 .env.example
│
├── 📁 stream_processor/
│   ├── 📄 README.md
│   ├── 📄 faust_app.py
│   ├── 📄 requirements.txt
│   └── 📄 .env.example
│
├── 📁 backend/
│   ├── 📄 README.md
│   ├── 📄 requirements.txt
│   ├── 📄 .env.example
│   └── 📁 app/
│       ├── 📄 __init__.py
│       ├── 📄 main.py
│       ├── 📄 consumers.py
│       ├── 📄 notifier.py
│       ├── 📄 websocket_manager.py
│       └── 📄 models.py
│
├── 📁 frontend/
│   └── 📁 herd-dashboard/
│       ├── 📄 README.md
│       ├── 📄 package.json
│       ├── 📁 public/
│       │   └── 📄 index.html
│       └── 📁 src/
│           ├── 📄 index.js
│           ├── 📄 index.css
│           ├── 📄 App.js
│           ├── 📄 App.css
│           └── 📁 components/
│               ├── 📄 StatsCards.js
│               ├── 📄 TrendingList.js
│               └── 📄 AlertHistory.js
│
├── 📁 tools/
│   ├── 📄 README.md
│   ├── 📄 test_page.html
│   ├── 📄 tracker.js
│   ├── 📄 tracker_example.html
│   ├── 📄 event_generator.py
│   └── 📄 test_integration.py
│
└── 📁 kafka_setup/
    └── 📄 setup_instructions.md
```

## 🔗 External Resources

### Technologies Used
- **Apache Kafka:** https://kafka.apache.org/documentation/
- **Faust:** https://faust.readthedocs.io/
- **FastAPI:** https://fastapi.tiangolo.com/
- **React:** https://react.dev/
- **Recharts:** https://recharts.org/

### Learning Resources
- **Stream Processing:** https://www.confluent.io/learn/stream-processing/
- **Anomaly Detection:** https://en.wikipedia.org/wiki/Anomaly_detection
- **WebSockets:** https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API

## 📝 Documentation Standards

All documentation in this project follows these standards:

- **Markdown format** for easy reading
- **Clear headings** for navigation
- **Code examples** with syntax highlighting
- **Step-by-step instructions** where applicable
- **Troubleshooting sections** for common issues
- **Time estimates** for reading/completing tasks

## 🆕 Recent Updates

- ✅ Complete project structure created
- ✅ All components implemented
- ✅ Comprehensive documentation added
- ✅ Testing tools provided
- ✅ Installation scripts created
- ✅ Architecture diagrams included

## 📞 Support

For issues or questions:

1. Check the relevant documentation file
2. Review troubleshooting sections
3. Check terminal logs for errors
4. Verify all prerequisites are met

## 🎓 Learning Path

### Beginner (Day 1)
1. [GETTING_STARTED.md](GETTING_STARTED.md)
2. [README.md](README.md)
3. [QUICKSTART.md](QUICKSTART.md)
4. Run the system
5. Test with `test_page.html`

### Intermediate (Day 2)
1. [ARCHITECTURE.md](ARCHITECTURE.md)
2. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
3. Component READMEs
4. Run test scenarios
5. Customize configuration

### Advanced (Day 3+)
1. Modify detection algorithm
2. Add custom features
3. Deploy to production
4. Set up monitoring
5. Optimize performance

## ✅ Checklist

Use this checklist to track your progress:

- [ ] Read GETTING_STARTED.md
- [ ] Read README.md
- [ ] Install prerequisites (Java, Node.js, Python)
- [ ] Download and setup Kafka
- [ ] Run install.ps1
- [ ] Follow RUN_ORDER.md to start services
- [ ] Test with test_page.html
- [ ] Verify alerts appear in dashboard
- [ ] Configure Slack/Email (optional)
- [ ] Read ARCHITECTURE.md
- [ ] Read PROJECT_SUMMARY.md
- [ ] Explore component READMEs
- [ ] Run event_generator.py
- [ ] Customize detection parameters
- [ ] Deploy to production (optional)

---

**Last Updated:** 2025-10-08

**Version:** 1.0.0

**Status:** ✅ Complete and Production-Ready
