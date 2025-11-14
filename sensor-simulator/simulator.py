import time
import random
import requests
import numpy as np
from datetime import datetime
import threading
import os

class SensorNode:
    def __init__(self, node_id, lat, lon):
        self.node_id = node_id
        self.lat = lat
        self.lon = lon
        self.ph = 7.0 + random.uniform(-0.5, 0.5)
        self.turbidity = random.uniform(1, 10)
        self.temperature = 20 + random.uniform(-5, 10)
        self.flow_rate = random.uniform(5, 50)
        self.anomaly = None
        
    def generate_data(self):
        # Normal variation
        self.ph += random.uniform(-0.1, 0.1)
        self.turbidity += random.uniform(-0.5, 0.5)
        self.temperature += random.uniform(-0.2, 0.2)
        self.flow_rate += random.uniform(-1, 1)
        
        # Apply anomaly if active
        if self.anomaly:
            if self.anomaly['type'] == 'spill':
                self.ph = max(2.0, self.ph - self.anomaly['severity'])
                self.turbidity += self.anomaly['severity'] * 10
            self.anomaly['duration'] -= 1
            if self.anomaly['duration'] <= 0:
                self.anomaly = None
        
        # Edge processing - clipping
        self.ph = np.clip(self.ph, 0, 14)
        self.turbidity = max(0, self.turbidity)
        self.temperature = np.clip(self.temperature, -5, 40)
        self.flow_rate = max(0, self.flow_rate)
        
        # Anomaly detection
        critical = self.ph < 5 or self.ph > 9 or self.turbidity > 50
        
        return {
            "node_id": self.node_id,
            "location": [self.lat, self.lon],
            "ph": round(self.ph, 2),
            "turbidity": round(self.turbidity, 2),
            "temperature": round(self.temperature, 2),
            "flow_rate": round(self.flow_rate, 2),
            "timestamp": datetime.now().isoformat(),
            "critical": critical
        }
    
    def inject_spill(self, severity, duration):
        self.anomaly = {"type": "spill", "severity": severity, "duration": duration}

class SensorSimulator:
    def __init__(self, num_nodes=10):
        self.nodes = []
        self.backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
        
        # Create nodes along a river system
        for i in range(num_nodes):
            lat = -3.3 + i * 0.01 + random.uniform(-0.005, 0.005)
            lon = 29.3 + i * 0.01 + random.uniform(-0.005, 0.005)
            self.nodes.append(SensorNode(f"S{i:03d}", lat, lon))
    
    def send_data(self, data):
        try:
            response = requests.post(f"{self.backend_url}/ingest/sensor-data", json=data, timeout=5)
            if response.status_code != 200:
                print(f"Failed to send data: {response.status_code}")
        except Exception as e:
            print(f"Error sending data: {e}")
    
    def inject_spill(self, node_id, severity=5, duration=20):
        for node in self.nodes:
            if node.node_id == node_id:
                node.inject_spill(severity, duration)
                print(f"Injected spill at {node_id}")
                return
        print(f"Node {node_id} not found")
    
    def run_node(self, node):
        while True:
            data = node.generate_data()
            self.send_data(data)
            time.sleep(5)
    
    def start(self):
        print(f"Starting {len(self.nodes)} sensor nodes...")
        threads = []
        for node in self.nodes:
            thread = threading.Thread(target=self.run_node, args=(node,))
            thread.daemon = True
            thread.start()
            threads.append(thread)
        
        # Simulate spill after 30 seconds
        time.sleep(30)
        self.inject_spill("S005", severity=3, duration=15)
        
        # Keep running
        for thread in threads:
            thread.join()

if __name__ == "__main__":
    simulator = SensorSimulator(num_nodes=20)
    simulator.start()
