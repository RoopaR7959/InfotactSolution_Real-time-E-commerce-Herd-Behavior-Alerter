# Testing Tools

This directory contains tools for testing the Herd Behavior Alerter system.

## Files

### 1. test_page.html

A complete interactive test page with:
- **Product Cards** - 6 sample products with view/cart/purchase buttons
- **Simulation Controls** - Buttons to simulate traffic spikes and normal traffic
- **Real-time Statistics** - Event counters and live event log
- **Beautiful UI** - Modern, responsive design

**How to use:**
1. Ensure collector service is running on port 3000
2. Open `test_page.html` in your browser
3. Click product buttons or use simulation controls
4. Watch events in the log and statistics update

**Simulation modes:**
- **Spike Simulation** - Sends 50 events in 5 seconds (10 events/sec) for a specific product
- **Normal Traffic** - Sends random events every 2 seconds across all products
- **Manual** - Click individual product buttons

### 2. tracker.js

Reusable JavaScript tracker library for embedding in real websites.

**Features:**
- Lightweight (~5KB)
- Uses `sendBeacon` for reliability
- Automatic user/session ID management
- Batch event support
- Debug mode
- Auto-tracking with data attributes

**Basic Usage:**
```html
<script src="tracker.js"></script>
<script>
  const tracker = new HerdTracker('http://localhost:3000/track');
  tracker.trackView('product-123', { price: 299.99, category: 'electronics' });
</script>
```

**Advanced Usage:**
```javascript
// Initialize with options
const tracker = new HerdTracker('http://localhost:3000/track', {
  debug: true,
  useBeacon: true,
  userId: 'custom-user-id' // Optional
});

// Track events
tracker.trackView('prod-001', { price: 299.99, category: 'electronics' });
tracker.trackAddToCart('prod-001', { price: 299.99 });
tracker.trackPurchase('prod-001', { price: 299.99 });

// Track batch
tracker.trackBatch([
  { event_type: 'view_product', product_id: 'prod-001', price: 299.99 },
  { event_type: 'add_to_cart', product_id: 'prod-002', price: 399.99 }
]);
```

**Auto-Tracking:**
```html
<script src="tracker.js"></script>
<script>
  const tracker = new HerdTracker('http://localhost:3000/track');
  const autoTracker = new AutoTracker(tracker, {
    trackClicks: true,
    trackPageViews: true
  });
</script>

<!-- Products with data attributes -->
<div data-product-id="prod-001" data-price="299.99" data-category="electronics">
  <button data-track-action="view" data-product-id="prod-001" data-price="299.99">
    View Product
  </button>
  <button data-track-action="add_to_cart" data-product-id="prod-001" data-price="299.99">
    Add to Cart
  </button>
</div>
```

### 3. tracker_example.html

Example page demonstrating both manual and auto-tracking methods.

**How to use:**
1. Ensure collector service is running
2. Open `tracker_example.html` in browser
3. Open browser console (F12) to see debug logs
4. Click buttons to track events

### 4. event_generator.py

Python script for automated load testing and spike simulation.

**Features:**
- Generate realistic event patterns
- Simulate traffic spikes
- Configurable event rates
- Multiple product scenarios

**Usage:**
```powershell
cd tools
python event_generator.py
```

## Testing Workflow

### 1. Quick Manual Test

```powershell
# Terminal 1: Start collector
cd collector
npm start

# Terminal 2: Open test page
start tools/test_page.html
```

Click buttons and verify:
- Events appear in collector logs
- Statistics update in real-time
- No errors in browser console

### 2. Spike Detection Test

1. Open `test_page.html`
2. Click "🔥 Simulate Spike on Product 1"
3. Watch 50 events sent in 5 seconds
4. Check stream processor logs for anomaly detection
5. Verify alert appears in dashboard

### 3. Normal Traffic Test

1. Click "📊 Simulate Normal Traffic"
2. Let it run for 5-10 minutes
3. Verify baseline is established
4. Then trigger a spike
5. Confirm spike is detected against baseline

### 4. Load Test

```powershell
python event_generator.py --rate 100 --duration 60
```

Monitor:
- Kafka consumer lag
- Stream processor throughput
- Backend WebSocket connections
- Dashboard updates

## Verification Checklist

- [ ] Events reach collector (check collector logs)
- [ ] Events appear in Kafka topic (use kafka-console-consumer)
- [ ] Stream processor consumes events (check processor logs)
- [ ] Anomalies detected and alerts sent (check alerts topic)
- [ ] Backend receives alerts (check backend logs)
- [ ] Dashboard updates in real-time (check browser)
- [ ] No errors in any component

## Troubleshooting

### Events not reaching collector

**Check:**
- Collector is running on port 3000
- No CORS errors in browser console
- Correct collector URL in tracker

**Solution:**
```powershell
curl http://localhost:3000/health
```

### Events not in Kafka

**Check:**
- Kafka is running
- Topic exists
- Collector connected to Kafka

**Solution:**
```powershell
cd C:\kafka
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic user_events --from-beginning
```

### No alerts generated

**Check:**
- Stream processor is running
- Sufficient events to establish baseline
- Spike is significant enough (>3 std deviations)

**Solution:**
- Generate more events
- Lower detection threshold temporarily
- Check stream processor logs

## Performance Benchmarks

Expected performance (local setup):

- **Collector throughput:** 1000+ events/sec
- **Kafka latency:** <10ms
- **Stream processing:** <100ms per window
- **Alert delivery:** <500ms end-to-end
- **Dashboard update:** <1 second

## Tips

1. **Start small** - Test with manual clicks first
2. **Use debug mode** - Enable debug in tracker for visibility
3. **Monitor logs** - Keep all terminal windows visible
4. **Check Kafka** - Use console consumer to verify messages
5. **Gradual load** - Start with normal traffic, then add spikes
6. **Clear state** - Restart components if behavior seems off

## Sample Test Scenarios

### Scenario 1: Single Product Spike
1. Generate normal traffic for 5 minutes
2. Trigger spike on prod-001
3. Verify alert within 30 seconds

### Scenario 2: Multiple Products
1. Simulate normal traffic across all products
2. Spike prod-001 and prod-002 simultaneously
3. Verify both alerts

### Scenario 3: Sustained Interest
1. Generate steady high traffic on prod-003
2. Verify it's not flagged as anomaly (new normal)
3. Then spike even higher
4. Verify new spike is detected

### Scenario 4: False Positive Test
1. Generate random spiky traffic
2. Tune thresholds to minimize false positives
3. Document optimal threshold values

## Next Steps

After testing locally:
1. Deploy to staging environment
2. Test with real user data (anonymized)
3. Tune detection parameters based on actual patterns
4. Set up monitoring and alerting
5. Document operational runbooks
