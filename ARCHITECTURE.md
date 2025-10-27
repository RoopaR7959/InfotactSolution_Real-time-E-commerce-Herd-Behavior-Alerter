# 🏗 System Architecture

## High-Level Architecture

```
┌─────────────┐
│   Browser   │
│  (User)     │
└──────┬──────┘
       │ HTTP POST /track
       │ (Events)
       ▼
┌─────────────────────┐
│  Collector Service  │
│  (Node.js + Express)│
│  Port: 3000         │
└──────┬──────────────┘
       │ Kafka Producer
       │ (user_events topic)
       ▼
┌─────────────────────┐
│   Apache Kafka      │
│   Port: 9092        │
│  ┌───────────────┐  │
│  │ user_events   │  │
│  │ (3 partitions)│  │
│  └───────────────┘  │
│  ┌───────────────┐  │
│  │ alerts        │  │
│  │ (1 partition) │  │
│  └───────────────┘  │
└──────┬──────────────┘
       │ Kafka Consumer
       │ (user_events topic)
       ▼
┌─────────────────────────────┐
│  Stream Processor           │
│  (Python + Faust)           │
│  ┌───────────────────────┐  │
│  │ Event Aggregation     │  │
│  │ Baseline Calculation  │  │
│  │ Anomaly Detection     │  │
│  │ Alert Generation      │  │
│  └───────────────────────┘  │
└──────┬──────────────────────┘
       │ Kafka Producer
       │ (alerts topic)
       ▼
┌─────────────────────────────┐
│  Backend API                │
│  (Python + FastAPI)         │
│  Port: 8000                 │
│  ┌───────────────────────┐  │
│  │ Kafka Consumer        │  │
│  │ WebSocket Manager     │  │
│  │ REST API              │  │
│  │ Notification Service  │  │
│  └───────────────────────┘  │
└──────┬──────────────────────┘
       │
       ├─── WebSocket (ws://localhost:8000/ws)
       │    │
       │    ▼
       │  ┌─────────────────────┐
       │  │  React Dashboard    │
       │  │  Port: 3001         │
       │  │  ┌───────────────┐  │
       │  │  │ Trending List │  │
       │  │  │ Alert History │  │
       │  │  │ Statistics    │  │
       │  │  └───────────────┘  │
       │  └─────────────────────┘
       │
       └─── Notifications
            ├─── Slack Webhook
            └─── Email (SMTP)
```

## Component Details

### 1. Browser / Client Layer

**Purpose:** Generate user events

**Events:**
- `view_product` - User views a product
- `add_to_cart` - User adds product to cart
- `purchase` - User completes purchase

**Implementation:**
- JavaScript tracker (`tools/tracker.js`)
- Test page (`tools/test_page.html`)
- Event generator (`tools/event_generator.py`)

---

### 2. Collector Service

**Technology:** Node.js + Express + KafkaJS

**Port:** 3000

**Responsibilities:**
- Accept HTTP POST requests with events
- Validate event schema
- Enrich events with metadata
- Publish to Kafka `user_events` topic
- Provide health check endpoint

**Key Files:**
- `collector/index.js` - Main service
- `collector/package.json` - Dependencies

**Endpoints:**
- `POST /track` - Single event
- `POST /track/batch` - Multiple events
- `GET /test/generate` - Test event
- `GET /health` - Health check

---

### 3. Apache Kafka

**Port:** 9092 (Broker), 2181 (Zookeeper)

**Topics:**

#### user_events
- **Partitions:** 3
- **Purpose:** Store all user events
- **Key:** product_id (for consistent partitioning)
- **Retention:** 7 days (default)

#### alerts
- **Partitions:** 1
- **Purpose:** Store detected alerts
- **Key:** product_id
- **Retention:** 7 days (default)

**Zookeeper:**
- **Port:** 2181
- **Purpose:** Kafka cluster coordination

---

### 4. Stream Processor

**Technology:** Python + Faust

**Responsibilities:**
- Consume events from `user_events` topic
- Maintain per-product statistics
- Calculate rolling baseline (30-minute window)
- Detect anomalies using z-score
- Emit alerts to `alerts` topic

**Key Files:**
- `stream_processor/faust_app.py` - Main processor

**Detection Logic:**
```python
baseline_mean = mean(last_30_minutes)
baseline_std = stdev(last_30_minutes)
current_count = count(last_60_seconds)

z_score = (current_count - baseline_mean) / baseline_std

if z_score > 3.0 and current_count >= 5:
    emit_alert()
```

**State Management:**
- In-memory tables (per-product stats)
- Automatic cleanup of inactive products
- Periodic baseline updates

---

### 5. Backend API

**Technology:** Python + FastAPI + aiokafka

**Port:** 8000

**Responsibilities:**
- Consume alerts from `alerts` topic
- Broadcast alerts via WebSocket
- Provide REST API for alert history
- Send Slack/Email notifications
- Store alerts in memory (or database)

**Key Files:**
- `backend/app/main.py` - FastAPI app
- `backend/app/consumers.py` - Kafka consumer
- `backend/app/websocket_manager.py` - WebSocket handler
- `backend/app/notifier.py` - Notification service
- `backend/app/models.py` - Data models

**API Endpoints:**
- `GET /health` - Health check
- `WS /ws` - WebSocket connection
- `GET /api/alerts` - Alert history
- `GET /api/stats` - Statistics
- `GET /api/products/trending` - Trending products

---

### 6. React Dashboard

**Technology:** React + Recharts + Axios

**Port:** 3001

**Responsibilities:**
- Connect to WebSocket for real-time updates
- Display trending products
- Show alert history
- Display statistics
- Provide interactive UI

**Key Files:**
- `frontend/herd-dashboard/src/App.js` - Main app
- `frontend/herd-dashboard/src/components/TrendingList.js`
- `frontend/herd-dashboard/src/components/AlertHistory.js`
- `frontend/herd-dashboard/src/components/StatsCards.js`

**Features:**
- Real-time WebSocket updates
- Auto-reconnect on disconnect
- Browser notifications
- Responsive design

---

## Data Flow Diagram

```
Event Generation:
Browser → Collector → Kafka (user_events)

Processing:
Kafka (user_events) → Stream Processor → Kafka (alerts)

Distribution:
Kafka (alerts) → Backend → WebSocket → Dashboard
                        → Slack
                        → Email
```

## Sequence Diagram

```
User          Collector    Kafka       Stream       Backend      Dashboard
 │                │          │        Processor       │             │
 │ 1. Click      │          │           │            │             │
 │──────────────>│          │           │            │             │
 │                │          │           │            │             │
 │                │ 2. Publish          │            │             │
 │                │─────────>│           │            │             │
 │                │          │           │            │             │
 │                │          │ 3. Consume│            │             │
 │                │          │──────────>│            │             │
 │                │          │           │            │             │
 │                │          │           │ 4. Detect  │             │
 │                │          │           │ Anomaly    │             │
 │                │          │           │            │             │
 │                │          │ 5. Publish│            │             │
 │                │          │<──────────│            │             │
 │                │          │           │            │             │
 │                │          │           │ 6. Consume │             │
 │                │          │           │───────────>│             │
 │                │          │           │            │             │
 │                │          │           │            │ 7. Broadcast│
 │                │          │           │            │────────────>│
 │                │          │           │            │             │
 │                │          │           │            │ 8. Display  │
 │                │          │           │            │   Alert     │
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Message Broker** | Apache Kafka 3.x | Event streaming platform |
| **Stream Processing** | Faust 0.10.x | Real-time stream processing |
| **Backend Framework** | FastAPI 0.104.x | High-performance API |
| **Frontend Framework** | React 18.x | Interactive UI |
| **Event Collection** | Node.js + Express | HTTP event ingestion |
| **WebSocket** | Native WebSocket | Real-time communication |
| **Charting** | Recharts 2.x | Data visualization |
| **HTTP Client** | Axios 1.x | API requests |
| **Notifications** | Slack Webhooks, SMTP | Alert delivery |

## Scalability Considerations

### Current Setup (Development)
- Single Kafka broker
- Single stream processor instance
- Single backend instance
- In-memory storage

**Capacity:** ~1000 events/second

### Production Setup (Recommended)

#### Kafka Cluster
- 3+ brokers with replication
- Increased partitions (10+ for user_events)
- Proper retention policies

#### Stream Processing
- Multiple Faust workers
- RocksDB for state storage
- Horizontal scaling

#### Backend
- Multiple FastAPI instances
- Load balancer (Nginx/HAProxy)
- Redis for shared state
- PostgreSQL/MongoDB for persistence

#### Frontend
- CDN for static assets
- Server-side rendering (Next.js)
- Caching strategies

**Capacity:** 10,000+ events/second

## Security Considerations

### Current Setup (Development)
- No authentication
- No encryption
- CORS enabled for all origins
- Local network only

### Production Recommendations
1. **Authentication:** JWT tokens for API
2. **Encryption:** TLS/SSL for all connections
3. **CORS:** Restrict to specific origins
4. **API Keys:** For event collection
5. **Rate Limiting:** Prevent abuse
6. **Input Validation:** Strict schema validation
7. **Network Security:** Firewall rules, VPC
8. **Secrets Management:** Vault or similar
9. **Audit Logging:** Track all access
10. **Monitoring:** Security alerts

## Monitoring Architecture

```
┌─────────────────────────────────────────┐
│         Prometheus                      │
│  (Metrics Collection)                   │
│  ┌─────────────────────────────────┐   │
│  │ - Event throughput              │   │
│  │ - Processing latency            │   │
│  │ - Alert count                   │   │
│  │ - Error rates                   │   │
│  │ - Resource usage                │   │
│  └─────────────────────────────────┘   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         Grafana                         │
│  (Visualization)                        │
│  ┌─────────────────────────────────┐   │
│  │ - Real-time dashboards          │   │
│  │ - Alert thresholds              │   │
│  │ - Performance graphs            │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

## Deployment Architecture (Production)

```
┌─────────────────────────────────────────────────────┐
│                  Load Balancer                      │
│                  (Nginx/HAProxy)                    │
└──────────────┬──────────────────────────────────────┘
               │
       ┌───────┴───────┐
       │               │
       ▼               ▼
┌─────────────┐ ┌─────────────┐
│ Backend 1   │ │ Backend 2   │
│ (FastAPI)   │ │ (FastAPI)   │
└──────┬──────┘ └──────┬──────┘
       │               │
       └───────┬───────┘
               │
               ▼
┌─────────────────────────────────┐
│      Kafka Cluster              │
│  ┌────────┐ ┌────────┐ ┌────┐  │
│  │Broker 1│ │Broker 2│ │... │  │
│  └────────┘ └────────┘ └────┘  │
└──────────────┬──────────────────┘
               │
       ┌───────┴───────┐
       │               │
       ▼               ▼
┌─────────────┐ ┌─────────────┐
│ Processor 1 │ │ Processor 2 │
│ (Faust)     │ │ (Faust)     │
└─────────────┘ └─────────────┘
```

## Network Ports

| Service | Port | Protocol | Purpose |
|---------|------|----------|---------|
| Zookeeper | 2181 | TCP | Kafka coordination |
| Kafka Broker | 9092 | TCP | Message broker |
| Collector | 3000 | HTTP | Event ingestion |
| Backend API | 8000 | HTTP/WS | API and WebSocket |
| Dashboard | 3001 | HTTP | Web interface |

## Performance Benchmarks

| Metric | Development | Production Target |
|--------|-------------|-------------------|
| Event Throughput | 1K/sec | 10K/sec |
| End-to-End Latency | <1 sec | <500ms |
| Alert Detection | <30 sec | <10 sec |
| Dashboard Update | <2 sec | <1 sec |
| Memory Usage | 200MB | 2GB |
| CPU Usage | <20% | <50% |

---

**For detailed component documentation, see individual README files in each directory.**
