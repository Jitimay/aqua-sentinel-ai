# Aqua-Sentinel AI

Autonomous water-quality & resource-management agent with embedded simulation, cloud backend, Cerebras-accelerated inference, and real-time dashboard.

## Architecture

- **Sensor Simulator**: Python-based nodes generating realistic water data
- **Backend**: FastAPI service with PostgreSQL/TimescaleDB
- **Cerebras ML**: Ultra-low-latency anomaly prediction
- **Raindrop MCP Agent**: Autonomous decision engine
- **Dashboard**: React web app with live updates

## Quick Start

```bash
# Start all services
docker-compose up

# Access dashboard
http://localhost:3000

# API endpoints
http://localhost:8000/docs
```

## Crisis Simulation

1. Start simulation: `POST /simulation/start`
2. Inject spill: `POST /simulation/inject-spill`
3. Watch autonomous response in dashboard

## Components

- `sensor-simulator/`: Python sensor nodes
- `backend/`: FastAPI service
- `agent/`: MCP Raindrop agent
- `dashboard/`: React frontend
- `esp32/`: Optional hardware firmware
# aqua-sentinel-ai
