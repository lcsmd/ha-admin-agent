"""
Home Assistant AI Admin Agent - Home Assistant API Client
Created by Lawrence C. Sullivan, M.D. (c) 2025
"""

import requests
from typing import Dict, List, Any, Optional
import json


class HomeAssistantClient:
    def __init__(self, url: str, token: str):
        self.url = url.rstrip('/')
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
    
    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Any:
        url = f"{self.url}/api/{endpoint}"
        try:
            response = requests.request(method, url, headers=self.headers, json=data, timeout=10)
            response.raise_for_status()
            return response.json() if response.text else None
        except requests.exceptions.Timeout:
            raise Exception(f"Request to Home Assistant timed out. Please check if HA is running at {self.url}")
        except requests.exceptions.ConnectionError:
            raise Exception(f"Cannot connect to Home Assistant at {self.url}. Please check the URL and network connection.")
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                raise Exception("Authentication failed. Please check your Home Assistant access token.")
            elif e.response.status_code == 404:
                raise Exception(f"API endpoint not found: {endpoint}. This feature may not be available in your HA version.")
            elif e.response.status_code == 500:
                raise Exception(f"Home Assistant server error. Please check the HA logs for details.")
            else:
                raise Exception(f"HA API request failed with status {e.response.status_code}: {str(e)}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"HA API request failed: {str(e)}")
    
    def get_config(self) -> Dict:
        return self._request("GET", "config")
    
    def get_states(self, entity_id: Optional[str] = None) -> Any:
        if entity_id:
            return self._request("GET", f"states/{entity_id}")
        return self._request("GET", "states")
    
    def set_state(self, entity_id: str, state: str, attributes: Optional[Dict] = None) -> Dict:
        data = {"state": state}
        if attributes:
            data["attributes"] = attributes
        return self._request("POST", f"states/{entity_id}", data)
    
    def call_service(self, domain: str, service: str, service_data: Optional[Dict] = None) -> List[Dict]:
        endpoint = f"services/{domain}/{service}"
        return self._request("POST", endpoint, service_data or {})
    
    def get_services(self) -> List[Dict]:
        return self._request("GET", "services")
    
    def get_events(self) -> List[Dict]:
        return self._request("GET", "events")
    
    def get_error_log(self) -> str:
        return self._request("GET", "error_log")
    
    def get_entity_registry(self) -> List[Dict]:
        return self.call_service("config", "entity_registry_list")
    
    def update_entity_registry(self, entity_id: str, **kwargs) -> Dict:
        data = {"entity_id": entity_id, **kwargs}
        return self.call_service("config", "entity_registry_update", data)
    
    def get_device_registry(self) -> List[Dict]:
        return self.call_service("config", "device_registry_list")
    
    def get_area_registry(self) -> List[Dict]:
        return self.call_service("config", "area_registry_list")
    
    def get_history(self, entity_id: Optional[str] = None, start_time: Optional[str] = None, 
                    end_time: Optional[str] = None) -> List[Dict]:
        """Get state history for entities. Times should be ISO format strings."""
        endpoint = "history/period"
        if start_time:
            endpoint += f"/{start_time}"
        
        params = []
        if entity_id:
            params.append(f"filter_entity_id={entity_id}")
        if end_time:
            params.append(f"end_time={end_time}")
        
        if params:
            endpoint += "?" + "&".join(params)
        
        url = f"{self.url}/api/{endpoint}"
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise Exception(f"Failed to get history: {str(e)}")
    
    def create_area(self, name: str, **kwargs) -> Dict:
        data = {"name": name, **kwargs}
        return self.call_service("config", "area_registry_create", data)
    
    def update_area(self, area_id: str, **kwargs) -> Dict:
        data = {"area_id": area_id, **kwargs}
        return self.call_service("config", "area_registry_update", data)
    
    def delete_area(self, area_id: str) -> Dict:
        return self.call_service("config", "area_registry_delete", {"area_id": area_id})
    
    def reload_core_config(self) -> None:
        return self.call_service("homeassistant", "reload_core_config")
    
    def restart(self) -> None:
        return self.call_service("homeassistant", "restart")
    
    def check_config(self) -> Dict:
        return self.call_service("homeassistant", "check_config")
    
    def get_automations(self) -> List[Dict]:
        return self.call_service("automation", "list")
    
    def trigger_automation(self, entity_id: str) -> Dict:
        return self.call_service("automation", "trigger", {"entity_id": entity_id})
    
    def turn_on_automation(self, entity_id: str) -> Dict:
        return self.call_service("automation", "turn_on", {"entity_id": entity_id})
    
    def turn_off_automation(self, entity_id: str) -> Dict:
        return self.call_service("automation", "turn_off", {"entity_id": entity_id})
    
    def reload_automations(self) -> None:
        return self.call_service("automation", "reload")
    
    def get_scripts(self) -> List[Dict]:
        return self.call_service("script", "list")
    
    def reload_scripts(self) -> None:
        return self.call_service("script", "reload")
