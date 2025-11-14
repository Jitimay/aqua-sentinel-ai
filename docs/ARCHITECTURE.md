# Aqua-Sentinel Architecture

## System Overview

Aqua-Sentinel is an autonomous water quality monitoring and crisis response system designed for real-time contamination detection and automated emergency response.

## Components

### 1. Sensor Layer
- **Simulated Nodes**: Python-based sensor simulators generating realistic water quality data
- **ESP32 Hardware**: Optional physical sensor nodes for production deployment
- **Edge Processing**: Local anomaly detection and data preprocessing

### 2. Backend Services
- **FastAPI Server**: RESTful API for data ingestion and system control
- **TimescaleDB**: Time-series database for sensor data storage
- **WebSocket Server**: Real-time data streaming to dashboard

### 3. AI/ML Layer
- **Cerebras Integration**: Ultra-low-latency contamination spread prediction
- **Local Simulation**: Fallback prediction model when Cerebras unavailable
- **Anomaly Detection**: Real-time threshold monitoring

### 4. Autonomous Agent
- **MCP Raindrop Agent**: Decision engine with autonomous response capabilities
- **Crisis Response**: Automated valve control and alert systems
- **Digital Twin**: Real-time system state management

### 5. Dashboard
- **React Frontend**: Live monitoring interface with interactive map
- **Real-time Updates**: WebSocket-based live data streaming
- **Crisis Simulation**: Manual contamination event injection

## Data Flow

### Normal Operations
1. Sensors collect water quality data (pH, turbidity, temperature, flow)
2. Edge processing performs basic anomaly detection
3. Data transmitted to backend every 5 seconds
4. Backend updates digital twin and streams to dashboard
5. Agent monitors for threshold violations

### Crisis Response (< 500ms)
1. Sensor detects critical anomaly (pH < 5 or turbidity > 50)
2. Edge node flags data as CRITICAL
3. Backend immediately forwards to Cerebras for prediction
4. Agent receives prediction and executes autonomous response:
   - Shut down downstream water intakes
   - Send emergency alerts
   - Dispatch response teams
   - Update public warning systems
5. Dashboard shows real-time crisis status

## Scalability

- **Horizontal**: Support for 1-1000+ sensor nodes
- **Geographic**: Multi-region deployment capability
- **Load Balancing**: Containerized services with Docker Swarm/Kubernetes ready
- **Data Retention**: TimescaleDB automatic data compression and retention policies

## Security

- **API Authentication**: JWT tokens for production deployment
- **Network Isolation**: Docker network segmentation
- **Data Encryption**: TLS/SSL for all external communications
- **Access Control**: Role-based permissions for system operations
