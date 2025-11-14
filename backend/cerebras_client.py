import requests
import json
import os
from typing import Dict, Any

class CerebrasClient:
    def __init__(self):
        self.api_key = os.getenv("CEREBRAS_API_KEY")
        self.base_url = "https://api.cerebras.ai/v1"
        
    def predict_contamination_spread(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call Cerebras API for ultra-low-latency contamination prediction
        Falls back to simulation if API key not available
        """
        if not self.api_key:
            return self._simulate_prediction(event_data)
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "llama3.1-8b",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert water contamination analyst. Analyze sensor data and predict contamination spread with specific actionable recommendations."
                    },
                    {
                        "role": "user", 
                        "content": f"Analyze this water contamination event: {json.dumps(event_data)}. Provide: likely_source, spread_prediction_hours, affected_intakes, recommended_actions"
                    }
                ],
                "max_tokens": 500,
                "temperature": 0.1
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=2  # Ultra-low latency requirement
            )
            
            if response.status_code == 200:
                result = response.json()
                return self._parse_cerebras_response(result["choices"][0]["message"]["content"])
            else:
                return self._simulate_prediction(event_data)
                
        except Exception as e:
            print(f"Cerebras API error: {e}")
            return self._simulate_prediction(event_data)
    
    def _simulate_prediction(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback simulation when Cerebras API unavailable"""
        node_id = event_data.get("node_id", "Unknown")
        ph = event_data.get("ph", 7.0)
        turbidity = event_data.get("turbidity", 5.0)
        
        # Simulate contamination analysis
        severity = "high" if ph < 4 or turbidity > 100 else "medium"
        spread_hours = 2.5 if severity == "high" else 4.0
        
        upstream_node = f"S{int(node_id[1:]) - 1:03d}" if node_id.startswith("S") else "Unknown"
        
        return {
            "likely_source": f"Industrial discharge detected upstream at {upstream_node}",
            "spread_prediction_hours": spread_hours,
            "affected_intakes": [
                "Gitega Central Water Treatment",
                "Rwankuba Municipal Intake",
                "Bujumbura South Station"
            ],
            "recommended_actions": [
                f"Immediately shut down intake valves downstream of {node_id}",
                "Deploy emergency response team to source location",
                "Activate backup water supply systems",
                "Issue public water advisory for affected regions",
                "Begin water quality testing at all downstream points"
            ],
            "confidence": 0.87,
            "model": "simulation"
        }
    
    def _parse_cerebras_response(self, response_text: str) -> Dict[str, Any]:
        """Parse Cerebras natural language response into structured data"""
        try:
            # Try to extract JSON if present
            if "{" in response_text and "}" in response_text:
                start = response_text.find("{")
                end = response_text.rfind("}") + 1
                return json.loads(response_text[start:end])
        except:
            pass
        
        # Fallback parsing
        return {
            "likely_source": "Analysis from Cerebras AI",
            "spread_prediction_hours": 3.0,
            "affected_intakes": ["Multiple downstream intakes"],
            "recommended_actions": ["Immediate response required"],
            "raw_response": response_text,
            "model": "cerebras"
        }
