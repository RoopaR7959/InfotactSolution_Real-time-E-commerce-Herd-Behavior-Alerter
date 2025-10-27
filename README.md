# Real-time E-commerce Herd Behavior Alerter

A real-time analytics platform that detects sudden spikes in user activity on specific products using stream processing and anomaly detection.

## 🏗 Architecture Overview

**Browser Events** → **Collector (Node.js)** → **Kafka** → **Stream Processor (Faust)** → **Alerts Topic** → **FastAPI Backend** → **WebSocket** → **React Dashboard**

## 📁 Project Structure

```
herd-alerter/
├── collector/              # Node.js event collector service
│   ├── index.js
│   ├── package.json
│   └── .env
├── stream_processor/       # Python Faust stream processing
│   ├── faust_app.py
│   ├── requirements.txt
│   └── .env
├── backend/               # FastAPI backend with WebSocket
│   ├── app/
│   │   ├── main.py
│   │   ├── websocket_manager.py
│   │   ├── consumers.py
│   │   └── models.py
│   ├── requirements.txt
│   └── .env
├── frontend/              # React dashboard
│   └── herd-dashboard/
│       ├── src/
│       ├── public/
│       └── package.json
├── tools/                 # Testing and utilities
│   ├── event_generator.py
│   └── test_page.html
├── kafka_setup/           # Kafka configuration
│   └── setup_instructions.md
└── README.md
```

## 🔧 Prerequisites

- **Node.js** (v16+) and npm
- **Python** (3.8+) and pip
- **Java** (JDK 8 or 11) - Required for Kafka
- **Apache Kafka** (3.x)
- **VS Code** with multiple terminal support

## 📦 Installation Guide

### 1. Kafka Setup (Windows)

1. **Download Kafka:**
   - Visit https://kafka.apache.org/downloads
   - Download latest binary (e.g., kafka_2.13-3.6.0.tgz)
   - Extract to `C:\kafka`

2. **Configure Kafka:**
   ```powershell
   # Edit C:\kafka\config\server.properties
   # Change log.dirs to: log.dirs=C:/kafka/kafka-logs
   ```

3. **Start Zookeeper (Terminal 1):**
   ```powershell
   cd C:\kafka
   .\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
   ```

4. **Start Kafka Broker (Terminal 2):**
   ```powershell
   cd C:\kafka
   .\bin\windows\kafka-server-start.bat .\config\server.properties
   ```

5. **Create Topics (Terminal 3):**
   ```powershell
   cd C:\kafka
   .\bin\windows\kafka-topics.bat --create --topic user_events --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
   .\bin\windows\kafka-topics.bat --create --topic alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   ```

### 2. Collector Service Setup

```powershell
cd collector
npm install
```

**Dependencies installed:**
- express
- kafkajs
- dotenv
- cors
- uuid

### 3. Stream Processor Setup

```powershell
cd stream_processor
pip install -r requirements.txt
```

**Dependencies installed:**
- faust-streaming
- aiokafka
- python-dotenv

### 4. Backend Setup

```powershell
cd backend
pip install -r requirements.txt
```

**Dependencies installed:**
- fastapi
- uvicorn[standard]
- aiokafka
- websockets
- python-dotenv
- requests

### 5. Frontend Setup

```powershell
cd frontend\herd-dashboard
npm install
```

**Dependencies installed:**
- react
- recharts
- axios

## 🚀 Running the System (In Order)

### Terminal 1: Zookeeper
```powershell
cd C:\kafka
.\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
```

### Terminal 2: Kafka Broker
```powershell
cd C:\kafka
.\bin\windows\kafka-server-start.bat .\config\server.properties
```

### Terminal 3: Collector Service
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\collector
npm start
```
**Runs on:** http://localhost:3000

### Terminal 4: Stream Processor
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\stream_processor
faust -A faust_app worker -l info
```

### Terminal 5: FastAPI Backend
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
**Runs on:** http://localhost:8000

### Terminal 6: React Dashboard
```powershell
cd C:\Users\Lenovo\CascadeProjects\herd-alerter\frontend\herd-dashboard
npm start
```
**Runs on:** http://localhost:3001

## 🧪 Testing

Open `tools/test_page.html` in a browser and click buttons to generate events, or run:

```powershell
cd tools
python event_generator.py
```

## 📊 Key Endpoints

- **Collector:** POST http://localhost:3000/track
- **Backend API:** http://localhost:8000/docs
- **WebSocket:** ws://localhost:8000/ws
- **Dashboard:** http://localhost:3001

## 🔍 Monitoring

- Check Kafka topics: `.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic alerts --from-beginning`
- FastAPI docs: http://localhost:8000/docs
- Stream processor logs in Terminal 4

## 🛠 Troubleshooting

1. **Kafka won't start:** Ensure Java is installed and JAVA_HOME is set
2. **Port conflicts:** Change ports in respective .env files
3. **Faust errors:** Ensure Kafka topics exist before starting
4. **WebSocket issues:** Check CORS settings in backend

## 📝 Event Schema

```json
{
  "event_id": "uuid-v4",
  "event_type": "view_product | add_to_cart | purchase",
  "user_id": "anon-hash",
  "session_id": "string",
  "product_id": "string",
  "category": "string",
  "price": 199.99,
  "timestamp": "ISO8601 UTC",
  "metadata": {}
}
```

## 🎯 Detection Algorithm

- **Baseline:** 30-minute moving average and standard deviation per product
- **Threshold:** Current activity > baseline_mean + (3 × baseline_std)
- **Min Count:** At least 5 events to avoid noise
- **Alert:** Emitted when z-score > 3

## 📧 Alert Integrations

Configure in `backend/.env`:
- Slack Webhook URL
- Email SMTP settings

## 🏆 Features

✅ Real-time event ingestion  
✅ Anomaly detection with statistical analysis  
✅ Live WebSocket updates  
✅ Interactive dashboard with charts  
✅ Slack/Email notifications  
✅ Historical trend analysis  

## 📄 License

MIT License - Educational Project
