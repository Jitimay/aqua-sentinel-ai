# Aqua-Sentinel Setup Guide

## Quick Start (5 minutes)

```bash
# Clone and start the system
cd Aqua-Sentinel
./run.sh

# Access the dashboard
open http://localhost:3000

# Simulate a crisis
curl -X POST http://localhost:8000/simulation/inject-spill
```

## Prerequisites

- Docker & Docker Compose
- 8GB RAM minimum
- Ports 3000, 8000, 5432 available

## Optional: Cerebras Integration

For production ultra-low-latency predictions:

```bash
export CEREBRAS_API_KEY="your_api_key_here"
docker-compose restart backend
```

## Optional: ESP32 Hardware

1. Install Arduino IDE
2. Add ESP32 board support
3. Install ArduinoJson library
4. Flash `esp32/aqua_sensor.ino`
5. Update WiFi credentials and backend URL

## System Components

- **Backend**: FastAPI + PostgreSQL (Port 8000)
- **Dashboard**: React + Tailwind (Port 3000)
- **Sensors**: Python simulator (20 nodes)
- **Agent**: MCP Raindrop server
- **Database**: TimescaleDB (Port 5432)

## Testing the System

### 1. Verify Services
```bash
# Check all services running
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. API Health Check
```bash
curl http://localhost:8000/simulation/data
```

### 3. Crisis Simulation
```bash
# Inject chemical spill
curl -X POST http://localhost:8000/simulation/inject-spill

# Monitor response in dashboard at http://localhost:3000
```

## Expected Crisis Response

1. **Detection** (< 5s): Sensor detects pH drop from 7.0 → 3.0
2. **Prediction** (< 500ms): Cerebras identifies contamination source
3. **Action** (< 1s): Autonomous valve shutdowns activated
4. **Alerts** (< 2s): Emergency notifications dispatched
5. **Dashboard**: Real-time crisis visualization

## Troubleshooting

### Services won't start
```bash
# Check Docker
docker info

# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Dashboard not loading
```bash
# Check React build
cd dashboard
npm install
npm start
```

### Sensors not sending data
```bash
# Check backend connectivity
docker-compose logs sensor-simulator
```

## Production Deployment

### Environment Variables
```bash
# Required for production
export DATABASE_URL="postgresql://user:pass@host:5432/db"
export CEREBRAS_API_KEY="your_key"
export JWT_SECRET="your_secret"
```

### Scaling
```bash
# Scale sensor simulators
docker-compose up --scale sensor-simulator=5

# Deploy to cloud
docker-compose -f docker-compose.prod.yml up
```

## Support

- Architecture: `docs/ARCHITECTURE.md`
- Crisis Testing: `docs/CRISIS_SIMULATION.md`
- API Documentation: http://localhost:8000/docs
- Issues: Create GitHub issue with logs
