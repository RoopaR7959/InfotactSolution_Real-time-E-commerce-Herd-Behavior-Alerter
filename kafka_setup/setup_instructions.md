# Kafka Local Setup Instructions (Windows)

## Step-by-Step Guide

### 1. Install Java (if not already installed)

Kafka requires Java 8 or 11.

**Check if Java is installed:**
```powershell
java -version
```

**If not installed:**
- Download JDK from https://adoptium.net/
- Install and set JAVA_HOME environment variable
- Add `%JAVA_HOME%\bin` to PATH

### 2. Download and Extract Kafka

1. Visit https://kafka.apache.org/downloads
2. Download the latest binary (e.g., `kafka_2.13-3.6.0.tgz`)
3. Extract to `C:\kafka` using 7-Zip or similar tool

Your structure should look like:
```
C:\kafka\
  ├── bin\
  ├── config\
  ├── libs\
  └── ...
```

### 3. Configure Kafka

Edit `C:\kafka\config\server.properties`:

```properties
# Change this line:
log.dirs=C:/kafka/kafka-logs

# Optional: Increase retention
log.retention.hours=168
```

### 4. Start Services

**Terminal 1 - Start Zookeeper:**
```powershell
cd C:\kafka
.\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
```

Wait until you see: `binding to port 0.0.0.0/0.0.0.0:2181`

**Terminal 2 - Start Kafka Broker:**
```powershell
cd C:\kafka
.\bin\windows\kafka-server-start.bat .\config\server.properties
```

Wait until you see: `[KafkaServer id=0] started`

### 5. Create Topics

**Terminal 3:**
```powershell
cd C:\kafka

# Create user_events topic (3 partitions for parallelism)
.\bin\windows\kafka-topics.bat --create --topic user_events --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1

# Create alerts topic
.\bin\windows\kafka-topics.bat --create --topic alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1

# Verify topics
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```

### 6. Test Kafka (Optional)

**Producer test:**
```powershell
.\bin\windows\kafka-console-producer.bat --topic user_events --bootstrap-server localhost:9092
```
Type messages and press Enter.

**Consumer test (new terminal):**
```powershell
.\bin\windows\kafka-console-consumer.bat --topic user_events --bootstrap-server localhost:9092 --from-beginning
```

Press Ctrl+C to exit both.

### 7. Useful Commands

**List all topics:**
```powershell
.\bin\windows\kafka-topics.bat --list --bootstrap-server localhost:9092
```

**Describe a topic:**
```powershell
.\bin\windows\kafka-topics.bat --describe --topic user_events --bootstrap-server localhost:9092
```

**Delete a topic:**
```powershell
.\bin\windows\kafka-topics.bat --delete --topic user_events --bootstrap-server localhost:9092
```

**View consumer groups:**
```powershell
.\bin\windows\kafka-consumer-groups.bat --bootstrap-server localhost:9092 --list
```

**Monitor alerts topic:**
```powershell
.\bin\windows\kafka-console-consumer.bat --bootstrap-server localhost:9092 --topic alerts --from-beginning
```

### 8. Stopping Kafka

1. Stop Kafka broker (Ctrl+C in Terminal 2)
2. Stop Zookeeper (Ctrl+C in Terminal 1)
3. Clean up logs (optional):
   ```powershell
   Remove-Item -Recurse -Force C:\kafka\kafka-logs
   Remove-Item -Recurse -Force C:\tmp\zookeeper
   ```

## Troubleshooting

### Issue: "The input line is too long"
**Solution:** Move Kafka to a shorter path like `C:\kafka`

### Issue: Port 9092 already in use
**Solution:** 
```powershell
netstat -ano | findstr :9092
taskkill /PID <PID> /F
```

### Issue: Zookeeper won't start
**Solution:** Delete `C:\tmp\zookeeper` and restart

### Issue: Java not found
**Solution:** Set JAVA_HOME:
```powershell
setx JAVA_HOME "C:\Program Files\Java\jdk-11.0.x"
```

## Configuration for Production

For production deployment, consider:
- Multiple Kafka brokers (replication)
- Proper retention policies
- Security (SSL/SASL)
- Monitoring (Prometheus + Grafana)
- Using Docker or Kubernetes

## Alternative: Using Docker (Optional)

If you prefer Docker:

```yaml
# docker-compose.yml
version: '3.7'
services:
  zookeeper:
    image: bitnami/zookeeper:latest
    environment:
      ALLOW_ANONYMOUS_LOGIN: 'yes'
    ports:
      - "2181:2181"
  
  kafka:
    image: bitnami/kafka:latest
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      ALLOW_PLAINTEXT_LISTENER: 'yes'
      KAFKA_LISTENERS: PLAINTEXT://:9092
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092
    ports:
      - "9092:9092"
    depends_on:
      - zookeeper
```

Run: `docker-compose up -d`
