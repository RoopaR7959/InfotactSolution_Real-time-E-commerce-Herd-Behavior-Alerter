const express = require('express');
const { Kafka } = require('kafkajs');
const cors = require('cors');
const { v4: uuidv4 } = require('uuid');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;
const KAFKA_BROKER = process.env.KAFKA_BROKER || 'localhost:9092';
const KAFKA_TOPIC = process.env.KAFKA_TOPIC || 'user_events';

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Kafka setup
const kafka = new Kafka({
  clientId: 'herd-collector',
  brokers: [KAFKA_BROKER],
  retry: {
    initialRetryTime: 100,
    retries: 8
  }
});

const producer = kafka.producer();
let producerConnected = false;

// Connect to Kafka producer
async function connectProducer() {
  try {
    await producer.connect();
    producerConnected = true;
    console.log('✅ Kafka producer connected successfully');
  } catch (error) {
    console.error('❌ Failed to connect Kafka producer:', error.message);
    console.log('⏳ Retrying in 5 seconds...');
    setTimeout(connectProducer, 5000);
  }
}

// Validate event schema
function validateEvent(event) {
  const requiredFields = ['event_type', 'product_id'];
  const validEventTypes = ['view_product', 'add_to_cart', 'purchase'];
  
  for (const field of requiredFields) {
    if (!event[field]) {
      return { valid: false, error: `Missing required field: ${field}` };
    }
  }
  
  if (!validEventTypes.includes(event.event_type)) {
    return { valid: false, error: `Invalid event_type. Must be one of: ${validEventTypes.join(', ')}` };
  }
  
  return { valid: true };
}

// Enrich event with metadata
function enrichEvent(event, req) {
  return {
    event_id: event.event_id || uuidv4(),
    event_type: event.event_type,
    user_id: event.user_id || `anon-${Math.floor(Math.random() * 1000000)}`,
    session_id: event.session_id || `sess-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
    product_id: event.product_id,
    category: event.category || 'uncategorized',
    price: event.price || 0,
    timestamp: event.timestamp || new Date().toISOString(),
    metadata: {
      page: event.metadata?.page || 'unknown',
      referrer: event.metadata?.referrer || req.headers.referer || 'direct',
      user_agent: req.headers['user-agent'] || 'unknown',
      ip: req.ip || req.connection.remoteAddress
    }
  };
}

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'ok',
    kafka_connected: producerConnected,
    timestamp: new Date().toISOString()
  });
});

// Main tracking endpoint
app.post('/track', async (req, res) => {
  try {
    // Check if producer is connected
    if (!producerConnected) {
      return res.status(503).json({
        error: 'Service temporarily unavailable',
        message: 'Kafka producer not connected'
      });
    }

    // Validate event
    const validation = validateEvent(req.body);
    if (!validation.valid) {
      return res.status(400).json({
        error: 'Invalid event',
        message: validation.error
      });
    }

    // Enrich event
    const enrichedEvent = enrichEvent(req.body, req);

    // Send to Kafka
    await producer.send({
      topic: KAFKA_TOPIC,
      messages: [
        {
          key: enrichedEvent.product_id, // Key by product_id for partitioning
          value: JSON.stringify(enrichedEvent),
          timestamp: Date.now().toString()
        }
      ]
    });

    console.log(`📊 Event tracked: ${enrichedEvent.event_type} - Product: ${enrichedEvent.product_id}`);

    // Return success (204 No Content for tracking pixels, or 200 with data)
    res.status(200).json({
      success: true,
      event_id: enrichedEvent.event_id
    });

  } catch (error) {
    console.error('❌ Error processing event:', error);
    res.status(500).json({
      error: 'Internal server error',
      message: error.message
    });
  }
});

// Batch tracking endpoint (for bulk events)
app.post('/track/batch', async (req, res) => {
  try {
    if (!producerConnected) {
      return res.status(503).json({
        error: 'Service temporarily unavailable',
        message: 'Kafka producer not connected'
      });
    }

    const events = req.body.events;
    if (!Array.isArray(events) || events.length === 0) {
      return res.status(400).json({
        error: 'Invalid request',
        message: 'events must be a non-empty array'
      });
    }

    // Validate and enrich all events
    const enrichedEvents = [];
    const errors = [];

    for (let i = 0; i < events.length; i++) {
      const validation = validateEvent(events[i]);
      if (!validation.valid) {
        errors.push({ index: i, error: validation.error });
        continue;
      }
      enrichedEvents.push(enrichEvent(events[i], req));
    }

    if (enrichedEvents.length === 0) {
      return res.status(400).json({
        error: 'No valid events',
        errors
      });
    }

    // Send batch to Kafka
    const messages = enrichedEvents.map(event => ({
      key: event.product_id,
      value: JSON.stringify(event),
      timestamp: Date.now().toString()
    }));

    await producer.send({
      topic: KAFKA_TOPIC,
      messages
    });

    console.log(`📊 Batch tracked: ${enrichedEvents.length} events`);

    res.status(200).json({
      success: true,
      processed: enrichedEvents.length,
      failed: errors.length,
      errors: errors.length > 0 ? errors : undefined
    });

  } catch (error) {
    console.error('❌ Error processing batch:', error);
    res.status(500).json({
      error: 'Internal server error',
      message: error.message
    });
  }
});

// Test endpoint to generate sample events
app.get('/test/generate', async (req, res) => {
  try {
    if (!producerConnected) {
      return res.status(503).json({
        error: 'Kafka producer not connected'
      });
    }

    const productIds = ['prod-001', 'prod-002', 'prod-003', 'prod-004', 'prod-005'];
    const eventTypes = ['view_product', 'add_to_cart', 'purchase'];
    
    const testEvent = {
      event_type: eventTypes[Math.floor(Math.random() * eventTypes.length)],
      product_id: productIds[Math.floor(Math.random() * productIds.length)],
      category: 'electronics',
      price: Math.floor(Math.random() * 1000) + 50
    };

    const enrichedEvent = enrichEvent(testEvent, req);

    await producer.send({
      topic: KAFKA_TOPIC,
      messages: [{
        key: enrichedEvent.product_id,
        value: JSON.stringify(enrichedEvent)
      }]
    });

    res.json({
      success: true,
      event: enrichedEvent
    });

  } catch (error) {
    res.status(500).json({
      error: error.message
    });
  }
});

// Graceful shutdown
async function shutdown() {
  console.log('\n🛑 Shutting down gracefully...');
  try {
    await producer.disconnect();
    console.log('✅ Kafka producer disconnected');
    process.exit(0);
  } catch (error) {
    console.error('❌ Error during shutdown:', error);
    process.exit(1);
  }
}

process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);

// Start server
async function start() {
  await connectProducer();
  
  app.listen(PORT, () => {
    console.log('🚀 Herd Alerter Collector Service');
    console.log(`📡 Listening on port ${PORT}`);
    console.log(`📨 Kafka broker: ${KAFKA_BROKER}`);
    console.log(`📋 Kafka topic: ${KAFKA_TOPIC}`);
    console.log('\n📍 Endpoints:');
    console.log(`   POST http://localhost:${PORT}/track - Track single event`);
    console.log(`   POST http://localhost:${PORT}/track/batch - Track multiple events`);
    console.log(`   GET  http://localhost:${PORT}/test/generate - Generate test event`);
    console.log(`   GET  http://localhost:${PORT}/health - Health check`);
    console.log('\n✨ Ready to collect events!\n');
  });
}

start();
