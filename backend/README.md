# Backend API - Herd Behavior Alerter

FastAPI backend that consumes alerts from Kafka, broadcasts via WebSocket, and provides REST API endpoints.

## Features

- ✅ Real-time WebSocket connections
- ✅ REST API for alert history
- ✅ Kafka consumer for alerts
- ✅ Slack notifications
- ✅ Email notifications
- ✅ Statistics and trending products
- ✅ CORS enabled
- ✅ Auto-generated API docs

## Installation

```powershell
cd backend
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and configure:

```env
KAFKA_BROKER=localhost:9092
ALERTS_TOPIC=alerts
KAFKA_GROUP_ID=backend-consumer

# Slack (optional)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAIL_TO=team@example.com
```

### Setting up Slack Webhook

1. Go to https://api.slack.com/apps
2. Create a new app or select existing
3. Enable "Incoming Webhooks"
4. Add webhook to workspace
5. Copy webhook URL to `.env`

### Setting up Gmail SMTP

1. Enable 2-factor authentication on Gmail
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use app password in `.env` (not your regular password)

## Running

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The server will start on http://localhost:8000

## API Documentation

Once running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## API Endpoints

### General

#### GET /
Root endpoint with service info

#### GET /health
Health check
```json
{
  "status": "healthy",
  "timestamp": "2025-10-08T10:36:35.000Z",
  "kafka_connected": true,
  "websocket_clients": 2
}
```

### WebSocket

#### WS /ws
Real-time alert stream

**Connect:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data);
};
```

**Message Types:**
- `connection` - Welcome message
- `alert` - New alert received
- `stats` - Statistics update

### Alerts

#### GET /api/alerts
Get alert history with pagination

**Query Parameters:**
- `page` (default: 1)
- `page_size` (default: 50, max: 100)
- `product_id` - Filter by product
- `severity` - Filter by severity (high/medium)
- `hours` - Filter by time (e.g., last 24 hours)

**Example:**
```
GET /api/alerts?page=1&page_size=20&severity=high&hours=24
```

**Response:**
```json
{
  "alerts": [...],
  "total": 150,
  "page": 1,
  "page_size": 20
}
```

#### GET /api/alerts/{alert_id}
Get specific alert by ID

#### GET /api/alerts/product/{product_id}
Get alerts for specific product

**Query Parameters:**
- `limit` (default: 10, max: 100)

### Statistics

#### GET /api/stats
Get system statistics

**Response:**
```json
{
  "total_alerts": 500,
  "alerts_last_hour": 25,
  "alerts_last_24h": 150,
  "top_products": [
    {"product_id": "prod-001", "alert_count": 45},
    {"product_id": "prod-002", "alert_count": 32}
  ],
  "timestamp": "2025-10-08T10:36:35.000Z"
}
```

### Products

#### GET /api/products/trending
Get currently trending products

**Query Parameters:**
- `hours` (default: 1, max: 24)

**Response:**
```json
{
  "trending_products": [
    {
      "product_id": "prod-001",
      "alert_count": 5,
      "max_z_score": 12.5,
      "latest_alert": "2025-10-08T10:36:35.000Z",
      "severity": "high",
      "product_info": {
        "category": "electronics",
        "price": 299.99
      }
    }
  ],
  "time_window_hours": 1,
  "timestamp": "2025-10-08T10:36:35.000Z"
}
```

### Testing

#### POST /api/test/alert
Create a test alert (development only)

#### DELETE /api/alerts
Clear all alerts (development only)

## WebSocket Protocol

### Client → Server

**Ping:**
```json
"ping"
```

### Server → Client

**Connection:**
```json
{
  "type": "connection",
  "message": "Connected to Herd Behavior Alerter",
  "timestamp": "2025-10-08T10:36:35.000Z"
}
```

**Alert:**
```json
{
  "type": "alert",
  "data": {
    "alert_id": "alert-prod-001-1696766195",
    "product_id": "prod-001",
    "metrics": { ... },
    "severity": "high",
    "message": "..."
  },
  "timestamp": "2025-10-08T10:36:35.000Z"
}
```

**Pong:**
```json
{
  "type": "pong",
  "timestamp": "2025-10-08T10:36:35.000Z"
}
```

## Notifications

### Slack

Alerts are automatically sent to Slack if configured:

- Rich formatting with blocks
- Color-coded by severity
- Includes all metrics
- Links to dashboard (if configured)

### Email

HTML and plain text email alerts:

- Professional formatting
- All alert details
- Metrics visualization
- Sent to configured recipients

## Testing

### Test WebSocket Connection

```javascript
// In browser console
const ws = new WebSocket('ws://localhost:8000/ws');
ws.onmessage = (e) => console.log(JSON.parse(e.data));
ws.send('ping');
```

### Test Alert Creation

```powershell
curl -X POST http://localhost:8000/api/test/alert
```

### Test REST API

```powershell
# Get health
curl http://localhost:8000/health

# Get alerts
curl http://localhost:8000/api/alerts

# Get stats
curl http://localhost:8000/api/stats

# Get trending
curl http://localhost:8000/api/products/trending?hours=1
```

## Architecture

```
Kafka (alerts topic)
    ↓
AlertConsumer
    ↓
├─→ WebSocketManager → Connected Clients
├─→ Notifier → Slack/Email
└─→ alert_history (in-memory)
    ↓
REST API Endpoints
```

## Logging

The backend logs:
- Startup/shutdown events
- Kafka connection status
- Alert processing
- WebSocket connections
- Notification delivery
- Errors and warnings

Example output:
```
🚀 Starting Herd Behavior Alerter Backend
✅ Kafka consumer started: alerts
📧 Notifier initialized:
   - Slack: ✅ Enabled
   - Email: ✅ Enabled
✅ WebSocket client connected. Total clients: 1
📬 Received alert #1: prod-001
📢 Broadcasted alert for product prod-001 to 1 clients
✅ Slack notification sent for prod-001
```

## Production Considerations

1. **Database** - Replace in-memory storage with PostgreSQL/MongoDB
2. **Authentication** - Add JWT/OAuth for API endpoints
3. **Rate Limiting** - Implement rate limiting
4. **Monitoring** - Add Prometheus metrics
5. **Logging** - Use structured logging (JSON)
6. **CORS** - Restrict allowed origins
7. **HTTPS** - Use SSL certificates
8. **Scaling** - Run multiple instances behind load balancer

## Troubleshooting

### Kafka connection fails

**Error:** `Failed to start Kafka consumer`

**Solutions:**
1. Ensure Kafka is running
2. Check KAFKA_BROKER in .env
3. Verify alerts topic exists

### WebSocket disconnects

**Causes:**
- Network issues
- Client timeout
- Server restart

**Solution:** Implement reconnection logic in client

### Notifications not sending

**Slack:**
- Verify webhook URL is correct
- Check Slack app permissions

**Email:**
- Verify SMTP credentials
- Check firewall/antivirus
- Use app password for Gmail

### High memory usage

**Solution:**
- Alerts are kept in memory (max 1000)
- Implement database storage
- Add cleanup job

## Dependencies

```
fastapi==0.104.1
uvicorn[standard]==0.24.0
aiokafka==0.8.1
websockets==12.0
python-dotenv==1.0.0
requests==2.31.0
pydantic==2.5.0
```
