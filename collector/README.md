# Event Collector Service

Node.js service that collects user events from the browser and publishes them to Kafka.

## Features

- ✅ RESTful API for event ingestion
- ✅ Event validation and enrichment
- ✅ Kafka producer with retry logic
- ✅ Batch event processing
- ✅ Health check endpoint
- ✅ CORS enabled for browser requests
- ✅ Graceful shutdown

## Installation

```powershell
cd collector
npm install
```

This installs:
- `express` - Web framework
- `kafkajs` - Kafka client
- `dotenv` - Environment variables
- `cors` - Cross-origin resource sharing
- `uuid` - Unique ID generation

## Configuration

Copy `.env.example` to `.env` and configure:

```env
PORT=3000
KAFKA_BROKER=localhost:9092
KAFKA_TOPIC=user_events
NODE_ENV=development
```

## Running

```powershell
# Production mode
npm start

# Development mode with auto-reload
npm run dev
```

## API Endpoints

### POST /track

Track a single user event.

**Request:**
```json
{
  "event_type": "view_product",
  "product_id": "prod-123",
  "category": "electronics",
  "price": 299.99,
  "user_id": "user-456",
  "session_id": "sess-789",
  "metadata": {
    "page": "product-detail",
    "referrer": "search"
  }
}
```

**Required fields:**
- `event_type` - One of: `view_product`, `add_to_cart`, `purchase`
- `product_id` - Product identifier

**Optional fields:**
- `user_id` - Auto-generated if not provided
- `session_id` - Auto-generated if not provided
- `category` - Defaults to "uncategorized"
- `price` - Defaults to 0
- `timestamp` - Auto-generated if not provided
- `metadata` - Additional context

**Response:**
```json
{
  "success": true,
  "event_id": "uuid-v4"
}
```

### POST /track/batch

Track multiple events in a single request.

**Request:**
```json
{
  "events": [
    {
      "event_type": "view_product",
      "product_id": "prod-123"
    },
    {
      "event_type": "add_to_cart",
      "product_id": "prod-456"
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "processed": 2,
  "failed": 0
}
```

### GET /test/generate

Generate a random test event (for development).

**Response:**
```json
{
  "success": true,
  "event": { ... }
}
```

### GET /health

Check service health.

**Response:**
```json
{
  "status": "ok",
  "kafka_connected": true,
  "timestamp": "2025-10-08T10:36:35.000Z"
}
```

## Event Schema

The collector enriches incoming events with the following structure:

```json
{
  "event_id": "uuid-v4",
  "event_type": "view_product | add_to_cart | purchase",
  "user_id": "anon-123456",
  "session_id": "sess-1696766195-abc123",
  "product_id": "prod-123",
  "category": "electronics",
  "price": 299.99,
  "timestamp": "2025-10-08T10:36:35.000Z",
  "metadata": {
    "page": "product-detail",
    "referrer": "https://example.com/search",
    "user_agent": "Mozilla/5.0...",
    "ip": "127.0.0.1"
  }
}
```

## Testing

### Using curl

```powershell
# Track a view event
curl -X POST http://localhost:3000/track -H "Content-Type: application/json" -d "{\"event_type\":\"view_product\",\"product_id\":\"prod-123\",\"price\":299.99}"

# Track an add to cart event
curl -X POST http://localhost:3000/track -H "Content-Type: application/json" -d "{\"event_type\":\"add_to_cart\",\"product_id\":\"prod-456\"}"

# Generate test event
curl http://localhost:3000/test/generate

# Check health
curl http://localhost:3000/health
```

### Using PowerShell

```powershell
# Track event
Invoke-RestMethod -Uri http://localhost:3000/track -Method POST -ContentType "application/json" -Body '{"event_type":"view_product","product_id":"prod-123"}'

# Health check
Invoke-RestMethod -Uri http://localhost:3000/health
```

## Kafka Integration

- Events are keyed by `product_id` for consistent partitioning
- All events for the same product go to the same partition
- Enables efficient aggregation in stream processor
- Producer has retry logic for resilience

## Error Handling

- **400 Bad Request** - Invalid event schema
- **500 Internal Server Error** - Kafka or processing error
- **503 Service Unavailable** - Kafka producer not connected

## Monitoring

Watch console output for:
- Connection status
- Event tracking logs
- Error messages

Example output:
```
✅ Kafka producer connected successfully
📊 Event tracked: view_product - Product: prod-123
```

## Troubleshooting

### Kafka connection fails

**Error:** `Failed to connect Kafka producer`

**Solutions:**
1. Ensure Kafka is running: `netstat -ano | findstr :9092`
2. Check KAFKA_BROKER in .env
3. Verify topic exists: `kafka-topics.bat --list --bootstrap-server localhost:9092`

### Port already in use

**Error:** `EADDRINUSE: address already in use`

**Solution:**
```powershell
# Find process using port 3000
netstat -ano | findstr :3000
# Kill the process
taskkill /PID <PID> /F
```

### CORS errors in browser

Ensure the collector is running and CORS is enabled (it is by default).

## Production Considerations

- Add authentication/API keys
- Implement rate limiting
- Add request logging
- Use environment-specific configs
- Monitor Kafka producer lag
- Set up health check monitoring
- Use process manager (PM2)

## Dependencies

```json
{
  "express": "^4.18.2",
  "kafkajs": "^2.2.4",
  "dotenv": "^16.3.1",
  "cors": "^2.8.5",
  "uuid": "^9.0.1"
}
```
