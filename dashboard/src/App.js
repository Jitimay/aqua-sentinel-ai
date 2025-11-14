import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';

// Fix for default markers
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

function App() {
  const [sensors, setSensors] = useState([]);
  const [events, setEvents] = useState([]);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    // WebSocket connection
    const websocket = new WebSocket('ws://localhost:8000/ws');
    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'sensor_data') {
        setSensors(prev => {
          const updated = prev.filter(s => s.node_id !== data.data.node_id);
          return [...updated, data.data];
        });
      } else if (data.type === 'anomaly') {
        setEvents(prev => [data.event, ...prev.slice(0, 9)]);
      }
    };
    setWs(websocket);

    // Fetch initial data
    fetch('http://localhost:8000/simulation/data')
      .then(res => res.json())
      .then(data => {
        setSensors(Object.values(data.sensors || {}));
        setEvents(data.events || []);
      });

    return () => websocket.close();
  }, []);

  const injectSpill = () => {
    fetch('http://localhost:8000/simulation/inject-spill', { method: 'POST' });
  };

  const getMarkerColor = (sensor) => {
    if (sensor.critical) return 'red';
    if (sensor.ph < 6 || sensor.ph > 8) return 'orange';
    return 'green';
  };

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-blue-900 text-white p-4">
        <h1 className="text-2xl font-bold">🌊 Aqua-Sentinel Dashboard</h1>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 p-4">
        {/* Map */}
        <div className="lg:col-span-2 bg-white rounded-lg shadow p-4">
          <h2 className="text-xl font-semibold mb-4">Live Sensor Map</h2>
          <div style={{ height: '400px' }}>
            <MapContainer center={[-3.3, 29.3]} zoom={12} style={{ height: '100%' }}>
              <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              {sensors.map(sensor => (
                <Marker 
                  key={sensor.node_id} 
                  position={sensor.location}
                  icon={L.divIcon({
                    className: `w-4 h-4 rounded-full bg-${getMarkerColor(sensor)}-500`,
                    iconSize: [16, 16]
                  })}
                >
                  <Popup>
                    <div>
                      <strong>{sensor.node_id}</strong><br/>
                      pH: {sensor.ph}<br/>
                      Turbidity: {sensor.turbidity} NTU<br/>
                      Flow: {sensor.flow_rate} L/s
                    </div>
                  </Popup>
                </Marker>
              ))}
            </MapContainer>
          </div>
        </div>

        {/* Controls & Events */}
        <div className="space-y-4">
          {/* Control Panel */}
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="text-xl font-semibold mb-4">Simulation Control</h2>
            <button 
              onClick={injectSpill}
              className="w-full bg-red-600 text-white py-2 px-4 rounded hover:bg-red-700"
            >
              🚨 Inject Chemical Spill
            </button>
            <div className="mt-4 text-sm text-gray-600">
              Active Sensors: {sensors.length}<br/>
              Critical Alerts: {events.length}
            </div>
          </div>

          {/* Recent Events */}
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="text-xl font-semibold mb-4">Recent Events</h2>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {events.map(event => (
                <div key={event.event_id} className="border-l-4 border-red-500 pl-3 py-2 bg-red-50">
                  <div className="font-semibold text-red-800">{event.node_id}</div>
                  <div className="text-sm text-red-600">{event.description}</div>
                  <div className="text-xs text-gray-500">
                    {new Date(event.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* System Status */}
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="text-xl font-semibold mb-4">System Status</h2>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span>Backend</span>
                <span className="text-green-600">●</span>
              </div>
              <div className="flex justify-between">
                <span>Sensors</span>
                <span className="text-green-600">●</span>
              </div>
              <div className="flex justify-between">
                <span>Agent</span>
                <span className="text-green-600">●</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
