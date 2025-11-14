# Crisis Simulation Guide

## Overview

Aqua-Sentinel includes a comprehensive crisis simulation system to test autonomous response capabilities without real-world risks.

## Simulation Scenarios

### 1. Chemical Spill Simulation

**Trigger**: Industrial discharge causing rapid pH drop

```bash
# Inject chemical spill at sensor S005
curl -X POST "http://localhost:8000/simulation/inject-spill" \
  -H "Content-Type: application/json" \
  -d '{"node_id": "S005", "severity": 5}'
```

**Expected Response**:
- pH drops from ~7.0 to ~3.0 over 30 seconds
- Turbidity increases dramatically
- System detects anomaly within 5 seconds
- Cerebras prediction generated in <500ms
- Autonomous valve shutdowns activated
- Emergency alerts dispatched
- Dashboard shows real-time crisis map

### 2. Gradual Contamination

**Trigger**: Slow industrial leak simulation

```bash
# Start gradual contamination
curl -X POST "http://localhost:8000/simulation/gradual-contamination" \
  -H "Content-Type: application/json" \
  -d '{"node_id": "S010", "rate": 0.1, "duration": 300}'
```

**Expected Response**:
- Gradual pH decline over 5 minutes
- System tracks contamination spread
- Predictive alerts before critical thresholds
- Proactive intake shutdowns

### 3. Multi-Point Contamination

**Trigger**: Simultaneous contamination at multiple locations

```bash
# Simulate coordinated contamination event
curl -X POST "http://localhost:8000/simulation/multi-point" \
  -H "Content-Type: application/json" \
  -d '{"nodes": ["S003", "S007", "S012"], "severity": 3}'
```

## Monitoring Crisis Response

### Dashboard Indicators

1. **Sensor Status Map**
   - Green: Normal operations
   - Orange: Warning thresholds
   - Red: Critical contamination

2. **Real-time Alerts Panel**
   - Crisis event timeline
   - Autonomous actions taken
   - Response team notifications

3. **Digital Twin Status**
   - System-wide contamination spread
   - Valve positions and flow rates
   - Affected population estimates

### API Monitoring

```bash
# Monitor real-time events
curl "http://localhost:8000/events/anomaly"

# Check digital twin status
curl "http://localhost:8000/digital-twin/state"

# View Cerebras predictions
curl "http://localhost:8000/predict/spread" \
  -H "Content-Type: application/json" \
  -d '{"event": {...}}'
```

## Performance Metrics

### Response Time Targets

- **Detection**: < 5 seconds from contamination start
- **Prediction**: < 500ms Cerebras response time
- **Action**: < 1 second for valve shutdowns
- **Notification**: < 2 seconds for emergency alerts

### Success Criteria

- ✅ Contamination detected before spread to major intakes
- ✅ Autonomous valve shutdowns prevent public exposure
- ✅ Emergency teams dispatched to correct locations
- ✅ Public warnings issued within regulatory timeframes
- ✅ System maintains operation during crisis

## Testing Checklist

- [ ] Single sensor contamination detection
- [ ] Multi-sensor contamination tracking
- [ ] Cerebras prediction accuracy
- [ ] Autonomous valve control
- [ ] Emergency alert systems
- [ ] Dashboard real-time updates
- [ ] System recovery after crisis
- [ ] Data logging and audit trail
