#!/usr/bin/env python3
import asyncio
import json
from mcp.server import Server
from mcp.types import Tool, TextContent
import httpx
from datetime import datetime

server = Server("aqua-sentinel-agent")

class AquaSentinelAgent:
    def __init__(self):
        self.backend_url = "http://localhost:8000"
        self.alerts_sent = []
        self.valve_states = {}
        
    async def send_alert(self, message: str, severity: str = "high"):
        alert = {
            "message": message,
            "severity": severity,
            "timestamp": datetime.now().isoformat(),
            "id": f"ALERT_{len(self.alerts_sent)}"
        }
        self.alerts_sent.append(alert)
        print(f"🚨 ALERT: {message}")
        return alert
    
    async def control_valve(self, valve_id: str, action: str):
        self.valve_states[valve_id] = action
        print(f"🔧 Valve {valve_id}: {action}")
        return {"valve_id": valve_id, "action": action, "status": "success"}
    
    async def trace_source(self, event_data: dict):
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{self.backend_url}/predict/spread", 
                                       json={"event": event_data})
            return response.json()
    
    async def update_digital_twin(self, node_id: str, status: str):
        print(f"📊 Digital Twin Update: {node_id} -> {status}")
        return {"node_id": node_id, "status": status}
    
    async def optimize_usage(self, region: str):
        recommendations = [
            f"Reduce industrial water allocation by 20% in {region}",
            f"Activate backup water sources for {region}",
            f"Implement emergency rationing protocol"
        ]
        return {"region": region, "recommendations": recommendations}

agent = AquaSentinelAgent()

@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="send_alert",
            description="Send emergency alert to authorities and public",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                    "severity": {"type": "string", "enum": ["low", "medium", "high", "critical"]}
                },
                "required": ["message"]
            }
        ),
        Tool(
            name="control_valve",
            description="Control water intake valves",
            inputSchema={
                "type": "object",
                "properties": {
                    "valve_id": {"type": "string"},
                    "action": {"type": "string", "enum": ["open", "close", "throttle"]}
                },
                "required": ["valve_id", "action"]
            }
        ),
        Tool(
            name="trace_source",
            description="Use Cerebras to trace pollution source and predict spread",
            inputSchema={
                "type": "object",
                "properties": {
                    "event_data": {"type": "object"}
                },
                "required": ["event_data"]
            }
        ),
        Tool(
            name="update_digital_twin",
            description="Update digital twin status",
            inputSchema={
                "type": "object",
                "properties": {
                    "node_id": {"type": "string"},
                    "status": {"type": "string"}
                },
                "required": ["node_id", "status"]
            }
        ),
        Tool(
            name="optimize_usage",
            description="Generate water usage optimization recommendations",
            inputSchema={
                "type": "object",
                "properties": {
                    "region": {"type": "string"}
                },
                "required": ["region"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "send_alert":
        result = await agent.send_alert(arguments["message"], 
                                      arguments.get("severity", "high"))
    elif name == "control_valve":
        result = await agent.control_valve(arguments["valve_id"], 
                                         arguments["action"])
    elif name == "trace_source":
        result = await agent.trace_source(arguments["event_data"])
    elif name == "update_digital_twin":
        result = await agent.update_digital_twin(arguments["node_id"], 
                                               arguments["status"])
    elif name == "optimize_usage":
        result = await agent.optimize_usage(arguments["region"])
    else:
        raise ValueError(f"Unknown tool: {name}")
    
    return [TextContent(type="text", text=json.dumps(result, indent=2))]

async def main():
    from mcp.server.stdio import stdio_server
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, 
                        server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
