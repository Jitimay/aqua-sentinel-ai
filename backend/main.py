from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
import asyncio
from datetime import datetime
import requests
import os

app = FastAPI(title="Aqua-Sentinel Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (replace with TimescaleDB in production)
sensor_data = []
events = []
digital_twin = {}
connected_clients = []

class SensorReading(BaseModel):
    node_id: str
    location: List[float]
    ph: float
    turbidity: float
    temperature: float
    flow_rate: float
    timestamp: str
    critical: bool = False

class AnomalyEvent(BaseModel):
    event_id: str
    node_id: str
    severity: str
    description: str
    timestamp: str

class CerebrasRequest(BaseModel):
    event: dict

async def notify_clients(message: dict):
    if connected_clients:
        await asyncio.gather(
            *[client.send_text(json.dumps(message)) for client in connected_clients],
            return_exceptions=True
        )

from cerebras_client import CerebrasClient

cerebras = CerebrasClient()

def call_cerebras(event_data):
    """Call Cerebras API for ultra-low-latency prediction"""
    return cerebras.predict_contamination_spread(event_data)

@app.post("/ingest/sensor-data")
async def ingest_sensor_data(data: SensorReading):
    sensor_data.append(data.dict())
    
    # Update digital twin
    digital_twin[data.node_id] = {
        "status": "critical" if data.critical else "normal",
        "last_update": data.timestamp,
        "location": data.location,
        "ph": data.ph,
        "turbidity": data.turbidity
    }
    
    # Check for anomalies
    if data.critical:
        event = {
            "event_id": f"EVT_{len(events)}",
            "node_id": data.node_id,
            "severity": "high",
            "description": f"Critical readings: pH={data.ph}, Turbidity={data.turbidity}",
            "timestamp": data.timestamp,
            "location": data.location
        }
        events.append(event)
        
        # Call Cerebras for prediction
        cerebras_response = call_cerebras(data.dict())
        event["prediction"] = cerebras_response
        
        # Notify connected clients
        await notify_clients({
            "type": "anomaly",
            "event": event
        })
    
    # Notify clients of new data
    await notify_clients({
        "type": "sensor_data",
        "data": data.dict()
    })
    
    return {"status": "success"}

@app.get("/events/anomaly")
async def get_anomaly_events():
    return events

@app.post("/predict/spread")
async def predict_spread(request: CerebrasRequest):
    prediction = call_cerebras(request.event)
    return prediction

@app.get("/digital-twin/state")
async def get_digital_twin():
    return digital_twin

@app.get("/simulation/data")
async def get_simulation_data():
    return {
        "sensors": list(digital_twin.values()),
        "events": events[-10:],  # Last 10 events
        "total_nodes": len(digital_twin)
    }

@app.post("/simulation/start")
async def start_simulation():
    return {"status": "Simulation started"}

@app.post("/simulation/inject-spill")
async def inject_spill(node_id: str = "S005", severity: int = 5):
    # This would trigger the simulator to inject a spill
    return {"status": f"Spill injected at {node_id} with severity {severity}"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except:
        connected_clients.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
