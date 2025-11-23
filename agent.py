"""
Home Assistant AI Admin Agent - Core Agent Logic
Created by Lawrence C. Sullivan, M.D. (c) 2025
"""

from typing import List, Dict, Any, Optional
import json
from ha_client import HomeAssistantClient
from llm_client import LLMClient
from file_manager import HAFileManager

# Synonym mappings for common entity names
ENTITY_SYNONYMS = {
    # Window coverings
    'blinds': ['blind', 'shade', 'shades', 'window_covering', 'window_cover', 'roller', 'curtain', 'curtains', 'drape', 'drapes'],
    'shades': ['shade', 'blind', 'blinds', 'window_covering', 'window_cover', 'roller', 'curtain', 'curtains'],
    'curtains': ['curtain', 'drape', 'drapes', 'blind', 'blinds', 'shade', 'shades', 'window_covering'],
    
    # Lighting
    'lights': ['light', 'lamp', 'lamps', 'bulb', 'bulbs', 'lighting', 'fixture', 'fixtures'],
    'lamp': ['lamps', 'light', 'lights', 'bulb', 'lighting'],
    
    # Climate
    'thermostat': ['thermostats', 'temperature', 'temp', 'hvac', 'climate', 'heating', 'cooling', 'ac', 'air_conditioning'],
    'ac': ['air_conditioner', 'air_conditioning', 'cooling', 'hvac', 'climate', 'thermostat'],
    'heater': ['heating', 'heat', 'radiator', 'hvac', 'climate'],
    
    # Security
    'camera': ['cameras', 'cam', 'cams', 'webcam', 'surveillance'],
    'lock': ['locks', 'door_lock', 'deadbolt', 'smart_lock'],
    'alarm': ['alarms', 'security', 'siren', 'alert'],
    
    # Sensors
    'motion': ['motion_sensor', 'movement', 'occupancy', 'presence'],
    'door': ['doors', 'door_sensor', 'entry', 'contact'],
    'window': ['windows', 'window_sensor', 'contact'],
    'smoke': ['smoke_detector', 'smoke_alarm', 'fire'],
    
    # Entertainment
    'tv': ['television', 'telly', 'media_player', 'smart_tv'],
    'speaker': ['speakers', 'audio', 'sound', 'media_player'],
    'music': ['audio', 'sound', 'media', 'player'],
    
    # Appliances
    'fan': ['fans', 'ceiling_fan', 'ventilator', 'blower'],
    'plug': ['plugs', 'outlet', 'outlets', 'socket', 'sockets', 'power'],
    'switch': ['switches', 'power_switch', 'toggle'],
    
    # Rooms (common variations)
    'living_room': ['livingroom', 'lounge', 'family_room', 'den'],
    'bedroom': ['bed_room', 'sleeping', 'master', 'guest_room'],
    'bathroom': ['bath_room', 'bath', 'restroom', 'wc', 'toilet'],
    'kitchen': ['cooking', 'galley'],
    'garage': ['car_port', 'carport'],
    'office': ['study', 'workspace', 'den'],
    'basement': ['cellar', 'downstairs'],
    'attic': ['loft', 'upstairs'],
}


class HomeAssistantAgent:
    def __init__(self, ha_client: HomeAssistantClient, llm_client: LLMClient, 
                 file_manager: Optional[HAFileManager] = None):
        self.ha = ha_client
        self.llm = llm_client
        self.file_manager = file_manager
        self.conversation_history: List[Dict[str, str]] = []
        self.tools = self._define_tools()
        # Session state for interactive wizards
        self.wizard_session = None
    
    def _get_search_terms_with_synonyms(self, term: str) -> List[str]:
        """Get a list of search terms including the original term and its synonyms."""
        if not term:
            return []
        
        term_lower = term.lower().strip()
        search_terms = [term_lower]
        
        # Check if the term itself is a key in synonyms
        if term_lower in ENTITY_SYNONYMS:
            search_terms.extend(ENTITY_SYNONYMS[term_lower])
        
        # Check if the term is a synonym of any key
        for key, synonyms in ENTITY_SYNONYMS.items():
            if term_lower in synonyms and key not in search_terms:
                search_terms.append(key)
                # Also add other synonyms from that group
                search_terms.extend([s for s in synonyms if s not in search_terms])
        
        return search_terms
    
    def _suggest_friendly_name(self, entity_id: str, user_naming_pattern: Optional[Dict] = None) -> str:
        """Suggest a friendly name based on entity_id and user's naming preferences."""
        # Extract the name part from entity_id
        # e.g., light.living_room_lamp_1 -> "living room lamp 1"
        domain, name_part = entity_id.split(".", 1) if "." in entity_id else ("", entity_id)
        
        # Replace underscores with spaces and title case
        suggested = name_part.replace("_", " ").title()
        
        # If user has established a pattern, apply it
        if user_naming_pattern:
            # Check if user is using a location prefix
            location_prefix = user_naming_pattern.get("location_prefix")
            if location_prefix:
                # Only add prefix if not already there
                if not suggested.lower().startswith(location_prefix.lower()):
                    suggested = f"{location_prefix} {suggested}"
            
            # Check if user is using specific suffixes/patterns
            suffix = user_naming_pattern.get("suffix")
            if suffix and not suggested.endswith(suffix):
                suggested = f"{suggested} {suffix}"
        
        return suggested
    
    def _detect_naming_pattern(self, named_entities: List[Dict]) -> Dict:
        """Detect user's naming pattern from already-named entities."""
        if not named_entities:
            return {}
        
        pattern = {}
        
        # Extract common prefixes (e.g., "Living Room")
        names = [e["friendly_name"] for e in named_entities]
        if len(names) >= 2:
            # Find common prefix
            words = [name.split() for name in names]
            if len(words) >= 2 and len(words[0]) >= 1:
                # Check if first word(s) are consistent
                first_words = [w[0] for w in words if w]
                if len(set(first_words)) == 1:
                    pattern["location_prefix"] = first_words[0]
                    # Check for two-word prefix (e.g., "Living Room")
                    if len(words[0]) >= 2:
                        second_words = [w[1] for w in words if len(w) >= 2]
                        if len(set(second_words)) == 1:
                            pattern["location_prefix"] = f"{first_words[0]} {second_words[0]}"
        
        return pattern
    
    def _blink_light(self, entity_id: str, times: int = 3):
        """Blink a light to identify it. Restores original state after."""
        import time
        import threading
        
        def blink():
            try:
                # Get current state
                entity = self.ha.get_states(entity_id)
                if not entity:
                    return
                
                original_state = entity.get("state")
                original_brightness = entity.get("attributes", {}).get("brightness")
                
                # Blink the light
                for i in range(times):
                    # Turn on bright
                    self.ha.call_service("light", "turn_on", {
                        "entity_id": entity_id,
                        "brightness": 255,
                        "transition": 0.5
                    })
                    time.sleep(1)
                    
                    # Turn off
                    self.ha.call_service("light", "turn_off", {
                        "entity_id": entity_id,
                        "transition": 0.5
                    })
                    time.sleep(1)
                
                # Restore original state
                if original_state == "on":
                    data = {"entity_id": entity_id, "transition": 1}
                    if original_brightness:
                        data["brightness"] = original_brightness
                    self.ha.call_service("light", "turn_on", data)
                else:
                    self.ha.call_service("light", "turn_off", {
                        "entity_id": entity_id,
                        "transition": 1
                    })
            except Exception as e:
                print(f"Error blinking light {entity_id}: {e}")
        
        # Run in background thread so it doesn't block
        thread = threading.Thread(target=blink, daemon=True)
        thread.start()
    
    def _define_tools(self) -> List[Dict]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_ha_config",
                    "description": "Get the current Home Assistant configuration including version, location, units, etc.",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_all_entities",
                    "description": "Get a summary of all entities in Home Assistant including counts by domain (light, switch, sensor, etc.) and a sample of 20 entities. Use get_entity_state to get details for specific entities.",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_entity_state",
                    "description": "Get the state and attributes of a specific entity",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {"type": "string", "description": "The entity ID (e.g., light.living_room)"}
                        },
                        "required": ["entity_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "control_light",
                    "description": "Control lights (turn on/off, set color, brightness). Use this for any light control including colors. ALL transitions use 2 second duration automatically. Supports rgb_color, color_name, brightness, etc.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {
                                "type": "string",
                                "description": "Light entity ID or array of entity IDs (e.g., 'light.living_room' or ['light.living_room', 'light.kitchen'])"
                            },
                            "action": {
                                "type": "string",
                                "description": "Action to perform: 'turn_on', 'turn_off', or 'toggle'",
                                "enum": ["turn_on", "turn_off", "toggle"]
                            },
                            "rgb_color": {
                                "type": "array",
                                "items": {"type": "integer"},
                                "description": "RGB color as [R, G, B] where each value is 0-255. Example: [255, 0, 0] for red, [0, 255, 0] for green, [0, 0, 255] for blue"
                            },
                            "brightness": {
                                "type": "integer",
                                "description": "Brightness level 0-255 (0=off, 255=max)"
                            },
                            "color_name": {
                                "type": "string",
                                "description": "Color name like 'red', 'blue', 'green', 'white', 'orange', 'purple', 'pink', 'yellow'"
                            },
                            "color_temp": {
                                "type": "integer",
                                "description": "Color temperature in mireds (153-500, lower=cooler/bluer, higher=warmer/yellower)"
                            }
                        },
                        "required": ["entity_id", "action"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_entities",
                    "description": "Search for entities by domain (light, switch, sensor, etc.) and/or name/friendly_name pattern. Automatically searches synonyms (e.g., 'blinds' also searches 'shades', 'curtains', 'window_cover'). Returns a filtered list.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "domain": {"type": "string", "description": "Filter by domain (e.g., 'light', 'switch', 'sensor', 'cover'). Optional."},
                            "name_pattern": {"type": "string", "description": "Search pattern for entity_id or friendly_name. Automatically includes synonyms (e.g., blinds→shades, lamp→light, thermostat→climate). Optional."}
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "set_entity_state",
                    "description": "Set the state of a specific entity",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {"type": "string", "description": "The entity ID"},
                            "state": {"type": "string", "description": "The new state value"},
                            "attributes": {"type": "object", "description": "Optional attributes to set"}
                        },
                        "required": ["entity_id", "state"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "call_service",
                    "description": "Call a Home Assistant service. IMPORTANT: Always include entity_id in service_data. For light services, always add 'transition': 2 for smooth 2-second transitions. For colors, use rgb_color [R,G,B] 0-255 or color_name.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "domain": {"type": "string", "description": "Service domain (e.g., light, climate, switch)"},
                            "service": {"type": "string", "description": "Service name (e.g., turn_on, turn_off, set_temperature)"},
                            "service_data": {
                                "type": "object", 
                                "description": "Service data. MUST include entity_id (string or array). For light.turn_on/turn_off, include 'transition': 2 for 2-second fade. Can also include: rgb_color [R,G,B] (0-255), brightness (0-255), color_temp, or color_name. Example: {\"entity_id\": \"light.living_room\", \"rgb_color\": [255, 0, 0], \"brightness\": 255, \"transition\": 2}"
                            }
                        },
                        "required": ["domain", "service", "service_data"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_areas",
                    "description": "Get all areas/rooms configured in Home Assistant",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_area",
                    "description": "Create a new area/room in Home Assistant",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Name of the area"},
                            "aliases": {"type": "array", "items": {"type": "string"}, "description": "Optional aliases for the area"}
                        },
                        "required": ["name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_area",
                    "description": "Update an existing area/room in Home Assistant",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "area_id": {"type": "string", "description": "ID of the area to update"},
                            "name": {"type": "string", "description": "New name for the area"},
                            "aliases": {"type": "array", "items": {"type": "string"}, "description": "New aliases"}
                        },
                        "required": ["area_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_area",
                    "description": "Delete an area/room from Home Assistant",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "area_id": {"type": "string", "description": "ID of the area to delete"}
                        },
                        "required": ["area_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_devices",
                    "description": "Get all devices registered in Home Assistant",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_entity_registry",
                    "description": "Get the entity registry with entity configurations",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_entity_registry",
                    "description": "Update entity settings in the registry (name, icon, area, etc.)",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {"type": "string", "description": "Entity ID to update"},
                            "name": {"type": "string", "description": "New friendly name"},
                            "icon": {"type": "string", "description": "New icon (e.g., mdi:lightbulb)"},
                            "area_id": {"type": "string", "description": "Area ID to assign entity to"}
                        },
                        "required": ["entity_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_available_services",
                    "description": "Get all available services in Home Assistant",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "reload_core_config",
                    "description": "Reload the core configuration of Home Assistant",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_config",
                    "description": "Check if the current Home Assistant configuration is valid",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_automations",
                    "description": "Get all automations configured in Home Assistant",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "trigger_automation",
                    "description": "Manually trigger an automation",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {"type": "string", "description": "Automation entity ID (e.g., automation.my_automation)"}
                        },
                        "required": ["entity_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "enable_automation",
                    "description": "Enable/turn on an automation",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {"type": "string", "description": "Automation entity ID"}
                        },
                        "required": ["entity_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "disable_automation",
                    "description": "Disable/turn off an automation",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {"type": "string", "description": "Automation entity ID"}
                        },
                        "required": ["entity_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_automation",
                    "description": "Create a new automation in Home Assistant. Use this for complex automations with triggers, conditions, and actions.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "alias": {"type": "string", "description": "Human-readable name for the automation"},
                            "description": {"type": "string", "description": "Optional description"},
                            "trigger": {"type": "array", "items": {"type": "object"}, "description": "List of triggers (e.g., time, state, event)"},
                            "condition": {"type": "array", "items": {"type": "object"}, "description": "Optional list of conditions"},
                            "action": {"type": "array", "items": {"type": "object"}, "description": "List of actions to perform"},
                            "mode": {"type": "string", "description": "Automation mode: single, restart, queued, or parallel"}
                        },
                        "required": ["alias", "trigger", "action"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_automation",
                    "description": "Update an existing automation's configuration",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "automation_id": {"type": "string", "description": "ID of the automation to update"},
                            "alias": {"type": "string", "description": "New name"},
                            "description": {"type": "string", "description": "New description"},
                            "trigger": {"type": "array", "items": {"type": "object"}, "description": "New triggers"},
                            "condition": {"type": "array", "items": {"type": "object"}, "description": "New conditions"},
                            "action": {"type": "array", "items": {"type": "object"}, "description": "New actions"},
                            "mode": {"type": "string", "description": "New automation mode"}
                        },
                        "required": ["automation_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_automation",
                    "description": "Delete an automation from Home Assistant",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "automation_id": {"type": "string", "description": "ID of the automation to delete"}
                        },
                        "required": ["automation_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_config_file",
                    "description": "Read a configuration file from the Home Assistant server (requires SSH access)",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Path to config file (e.g., /config/automations.yaml)"}
                        },
                        "required": ["file_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "write_config_file",
                    "description": "Write content to a configuration file on the Home Assistant server (requires SSH access)",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Path to config file"},
                            "content": {"type": "string", "description": "Content to write to the file"}
                        },
                        "required": ["file_path", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "reload_automations",
                    "description": "Reload all automations from configuration files",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_automation_yaml",
                    "description": "Read the automations.yaml file content directly. Shows the raw YAML configuration of all automations.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "config_path": {
                                "type": "string",
                                "description": "Path to automations file (default: /config/automations.yaml)"
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "add_automation_to_yaml",
                    "description": "Add a new automation directly to the automations.yaml file. Use this to create automations with full YAML configuration including Lutron triggers, light actions, etc.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "automation": {
                                "type": "object",
                                "description": "Complete automation configuration as a dict/object. Must include: alias, trigger (list), action (list). Optional: id, description, condition, mode. Example: {'alias': 'Lutron On', 'trigger': [{'platform': 'state', 'entity_id': 'sensor.pico'}], 'action': [{'service': 'light.turn_on', 'target': {'entity_id': ['light.1', 'light.2']}}]}"
                            },
                            "config_path": {
                                "type": "string",
                                "description": "Path to automations file (default: /config/automations.yaml)"
                            }
                        },
                        "required": ["automation"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_automation_yaml",
                    "description": "Update an existing automation in the automations.yaml file by its ID",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "automation_id": {
                                "type": "string",
                                "description": "The ID of the automation to update"
                            },
                            "updates": {
                                "type": "object",
                                "description": "Fields to update (alias, trigger, action, condition, description, mode, etc.)"
                            },
                            "config_path": {
                                "type": "string",
                                "description": "Path to automations file (default: /config/automations.yaml)"
                            }
                        },
                        "required": ["automation_id", "updates"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_automation_yaml",
                    "description": "Delete an automation from the automations.yaml file by its ID",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "automation_id": {
                                "type": "string",
                                "description": "The ID of the automation to delete"
                            },
                            "config_path": {
                                "type": "string",
                                "description": "Path to automations file (default: /config/automations.yaml)"
                            }
                        },
                        "required": ["automation_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "discover_device_by_button",
                    "description": "Identify a device/switch by monitoring for state changes. Captures current states, waits for user to press button, then shows what changed. Perfect for finding Lutron switch entity IDs.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "duration_seconds": {
                                "type": "integer",
                                "description": "How many seconds to monitor for changes (default: 15)"
                            },
                            "entity_filter": {
                                "type": "string",
                                "description": "Optional filter to only watch certain entities (e.g., 'sensor', 'switch', 'lutron', 'pico')"
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "set_entity_friendly_name",
                    "description": "Set or update the friendly name for an entity. This name will appear in the UI and can be used in automations.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "entity_id": {
                                "type": "string",
                                "description": "The entity ID to rename (e.g., sensor.pico_12345_action)"
                            },
                            "friendly_name": {
                                "type": "string",
                                "description": "New friendly name (e.g., 'Living Room Pico Switch')"
                            }
                        },
                        "required": ["entity_id", "friendly_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "start_light_naming_wizard",
                    "description": "Start an interactive wizard to identify and name lights by blinking them one by one. Perfect for naming multiple lights in a room or area.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "light_filter": {
                                "type": "string",
                                "description": "Filter to select lights (e.g., 'living room', 'bedroom', 'kitchen'). Uses synonyms to find matching lights."
                            },
                            "entity_ids": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Specific list of light entity IDs to identify. Alternative to light_filter."
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "wizard_name_current_light",
                    "description": "Name the currently blinking light in the wizard and move to next. Used during active light naming wizard session.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "friendly_name": {
                                "type": "string",
                                "description": "Name for the current light (e.g., 'Floor Lamp', 'Ceiling Light')"
                            }
                        },
                        "required": ["friendly_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "wizard_skip_current_light",
                    "description": "Skip naming the current light and move to next in the wizard. Used during active light naming wizard session.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "wizard_cancel",
                    "description": "Cancel the current wizard session and stop blinking lights.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            }
        ]
    
    def _execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        try:
            if tool_name == "get_ha_config":
                result = self.ha.get_config()
            elif tool_name == "get_all_entities":
                entities = self.ha.get_states()
                # Summarize instead of returning full data (too large for LLM context)
                if isinstance(entities, list):
                    summary = {
                        "total_entities": len(entities),
                        "entities_by_domain": {},
                        "sample_entities": []
                    }
                    for entity in entities:
                        domain = entity.get("entity_id", "").split(".")[0]
                        summary["entities_by_domain"][domain] = summary["entities_by_domain"].get(domain, 0) + 1
                        if len(summary["sample_entities"]) < 20:
                            summary["sample_entities"].append({
                                "entity_id": entity.get("entity_id"),
                                "state": entity.get("state"),
                                "friendly_name": entity.get("attributes", {}).get("friendly_name")
                            })
                    result = summary
                else:
                    result = entities
            elif tool_name == "get_entity_state":
                result = self.ha.get_states(arguments["entity_id"])
            elif tool_name == "control_light":
                # Build service data for light control
                entity_id = arguments["entity_id"]
                action = arguments["action"]
                
                service_data = {"entity_id": entity_id}
                
                # Add 2 second transition for all light changes
                service_data["transition"] = 2
                
                # Add optional color/brightness parameters
                if "rgb_color" in arguments:
                    service_data["rgb_color"] = arguments["rgb_color"]
                if "brightness" in arguments:
                    service_data["brightness"] = arguments["brightness"]
                if "color_name" in arguments:
                    service_data["color_name"] = arguments["color_name"]
                if "color_temp" in arguments:
                    service_data["color_temp"] = arguments["color_temp"]
                
                # Call the appropriate light service
                result = self.ha.call_service("light", action, service_data)
                
                # Add helpful response
                if result:
                    entities = entity_id if isinstance(entity_id, list) else [entity_id]
                    action_desc = "turned on" if action == "turn_on" else "turned off" if action == "turn_off" else "toggled"
                    color_desc = ""
                    if "rgb_color" in arguments:
                        color_desc = f" with RGB color {arguments['rgb_color']}"
                    elif "color_name" in arguments:
                        color_desc = f" to {arguments['color_name']}"
                    result = {
                        "success": True,
                        "message": f"Successfully {action_desc} {len(entities)} light(s){color_desc}",
                        "entities": entities
                    }
            elif tool_name == "search_entities":
                all_entities = self.ha.get_states()
                domain_filter = arguments.get("domain", "").lower()
                name_pattern = arguments.get("name_pattern", "").lower()
                
                # Get synonyms for the name pattern
                search_terms = self._get_search_terms_with_synonyms(name_pattern) if name_pattern else []
                
                filtered = []
                for entity in all_entities:
                    entity_id = entity.get("entity_id", "")
                    friendly_name = entity.get("attributes", {}).get("friendly_name", "")
                    
                    # Check domain filter
                    if domain_filter and not entity_id.startswith(f"{domain_filter}."):
                        continue
                    
                    # Check name pattern - try original term and synonyms
                    if name_pattern:
                        entity_id_lower = entity_id.lower()
                        friendly_name_lower = friendly_name.lower()
                        
                        # Check if any search term matches
                        found = False
                        for term in search_terms:
                            if term in entity_id_lower or term in friendly_name_lower:
                                found = True
                                break
                        
                        if not found:
                            continue
                    
                    filtered.append({
                        "entity_id": entity_id,
                        "state": entity.get("state"),
                        "friendly_name": friendly_name,
                        "domain": entity_id.split(".")[0]
                    })
                
                result = {
                    "found": len(filtered),
                    "filters": {
                        "domain": domain_filter or "all", 
                        "name_pattern": name_pattern or "none",
                        "searched_terms": search_terms if search_terms else ["none"]
                    },
                    "entities": filtered[:50]  # Limit to 50 results
                }
                if len(filtered) > 50:
                    result["note"] = f"Showing first 50 of {len(filtered)} results. Refine your search for better results."
                if search_terms and len(search_terms) > 1:
                    result["synonym_info"] = f"Searched for '{name_pattern}' and synonyms: {', '.join(search_terms[:5])}"
            elif tool_name == "set_entity_state":
                result = self.ha.set_state(
                    arguments["entity_id"],
                    arguments["state"],
                    arguments.get("attributes")
                )
            elif tool_name == "call_service":
                result = self.ha.call_service(
                    arguments["domain"],
                    arguments["service"],
                    arguments.get("service_data")
                )
            elif tool_name == "get_areas":
                result = self.ha.get_area_registry()
            elif tool_name == "create_area":
                result = self.ha.create_area(arguments["name"], **{k: v for k, v in arguments.items() if k != "name"})
            elif tool_name == "update_area":
                result = self.ha.update_area(arguments["area_id"], **{k: v for k, v in arguments.items() if k != "area_id"})
            elif tool_name == "delete_area":
                result = self.ha.delete_area(arguments["area_id"])
            elif tool_name == "get_devices":
                result = self.ha.get_device_registry()
            elif tool_name == "get_entity_registry":
                result = self.ha.get_entity_registry()
            elif tool_name == "update_entity_registry":
                result = self.ha.update_entity_registry(
                    arguments["entity_id"],
                    **{k: v for k, v in arguments.items() if k != "entity_id"}
                )
            elif tool_name == "get_available_services":
                result = self.ha.get_services()
            elif tool_name == "reload_core_config":
                result = self.ha.reload_core_config()
            elif tool_name == "check_config":
                result = self.ha.check_config()
            elif tool_name == "get_automations":
                result = self.ha.get_automations()
            elif tool_name == "trigger_automation":
                result = self.ha.trigger_automation(arguments["entity_id"])
            elif tool_name == "enable_automation":
                result = self.ha.turn_on_automation(arguments["entity_id"])
            elif tool_name == "disable_automation":
                result = self.ha.turn_off_automation(arguments["entity_id"])
            elif tool_name == "create_automation":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                automation = {k: v for k, v in arguments.items()}
                result = self.file_manager.add_automation_to_file(automation)
                self.ha.reload_automations()
            elif tool_name == "update_automation":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                automation_id = arguments.pop("automation_id")
                result = self.file_manager.update_automation_in_file(automation_id, arguments)
                if result:
                    self.ha.reload_automations()
                else:
                    return json.dumps({"error": f"Automation {automation_id} not found"})
            elif tool_name == "delete_automation":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                success = self.file_manager.delete_automation_from_file(arguments["automation_id"])
                if success:
                    self.ha.reload_automations()
                    result = {"success": True, "message": "Automation deleted"}
                else:
                    return json.dumps({"error": "Automation not found"})
            elif tool_name == "read_config_file":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                content = self.file_manager.read_file(arguments["file_path"])
                result = {"file_path": arguments["file_path"], "content": content}
            elif tool_name == "write_config_file":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                self.file_manager.write_file(arguments["file_path"], arguments["content"])
                result = {"success": True, "message": f"File {arguments['file_path']} written"}
            elif tool_name == "reload_automations":
                result = self.ha.reload_automations()
            elif tool_name == "get_automation_yaml":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                config_path = arguments.get("config_path", "/config/automations.yaml")
                automations = self.file_manager.get_automations_from_file(config_path)
                result = {
                    "file_path": config_path,
                    "automations_count": len(automations),
                    "automations": automations
                }
            elif tool_name == "add_automation_to_yaml":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                config_path = arguments.get("config_path", "/config/automations.yaml")
                automation = arguments["automation"]
                result = self.file_manager.add_automation_to_file(automation, config_path)
                # Reload automations in HA
                reload_result = self.ha.reload_automations()
                result["reload_status"] = reload_result
                result["message"] = "Automation added to YAML file and Home Assistant reloaded"
            elif tool_name == "update_automation_yaml":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                config_path = arguments.get("config_path", "/config/automations.yaml")
                automation_id = arguments["automation_id"]
                updates = arguments["updates"]
                result = self.file_manager.update_automation_in_file(automation_id, updates, config_path)
                if result:
                    reload_result = self.ha.reload_automations()
                    result["reload_status"] = reload_result
                    result["message"] = "Automation updated in YAML file and Home Assistant reloaded"
                else:
                    return json.dumps({"error": f"Automation with ID '{automation_id}' not found in {config_path}"})
            elif tool_name == "delete_automation_yaml":
                if not self.file_manager:
                    return json.dumps({"error": "File manager not configured. SSH access required."})
                config_path = arguments.get("config_path", "/config/automations.yaml")
                automation_id = arguments["automation_id"]
                success = self.file_manager.delete_automation_from_file(automation_id, config_path)
                if success:
                    reload_result = self.ha.reload_automations()
                    result = {
                        "success": True,
                        "message": f"Automation '{automation_id}' deleted from YAML file and Home Assistant reloaded",
                        "reload_status": reload_result
                    }
                else:
                    return json.dumps({"error": f"Automation with ID '{automation_id}' not found in {config_path}"})
            elif tool_name == "discover_device_by_button":
                import time
                from datetime import datetime, timedelta
                
                duration = arguments.get("duration_seconds", 15)
                entity_filter = arguments.get("entity_filter", "").lower()
                
                # Get initial states
                initial_states = self.ha.get_states()
                initial_state_map = {}
                
                for entity in initial_states:
                    entity_id = entity.get("entity_id", "")
                    # Apply filter if specified
                    if entity_filter and entity_filter not in entity_id.lower():
                        continue
                    initial_state_map[entity_id] = {
                        "state": entity.get("state"),
                        "last_changed": entity.get("last_changed"),
                        "last_updated": entity.get("last_updated")
                    }
                
                result = {
                    "monitoring": True,
                    "duration_seconds": duration,
                    "entities_monitored": len(initial_state_map),
                    "message": f"Monitoring {len(initial_state_map)} entities for {duration} seconds. Press the button NOW!",
                    "instruction": "Press the power button on your switch now. Waiting for changes..."
                }
                
                # Return initial message and start monitoring
                # Note: In a real implementation, this would need async/websocket support
                # For now, we'll capture states before and after the wait period
                print(f"[DISCOVERY MODE] Monitoring for {duration} seconds...")
                time.sleep(duration)
                
                # Get final states
                final_states = self.ha.get_states()
                changes = []
                
                for entity in final_states:
                    entity_id = entity.get("entity_id", "")
                    if entity_id not in initial_state_map:
                        continue
                    
                    initial = initial_state_map[entity_id]
                    current_state = entity.get("state")
                    current_changed = entity.get("last_changed")
                    
                    # Check if state or timestamp changed
                    if (current_state != initial["state"] or 
                        current_changed != initial["last_changed"]):
                        changes.append({
                            "entity_id": entity_id,
                            "friendly_name": entity.get("attributes", {}).get("friendly_name", ""),
                            "old_state": initial["state"],
                            "new_state": current_state,
                            "domain": entity_id.split(".")[0],
                            "last_changed": current_changed
                        })
                
                result = {
                    "monitoring_complete": True,
                    "duration_seconds": duration,
                    "changes_detected": len(changes),
                    "changed_entities": changes[:20],  # Limit to 20 to avoid overwhelming
                    "message": f"Found {len(changes)} entity changes during monitoring period"
                }
                
                if len(changes) == 0:
                    result["suggestion"] = "No changes detected. Try pressing the button again or increase duration_seconds."
                elif len(changes) == 1:
                    result["likely_device"] = changes[0]
                    result["suggestion"] = f"This is likely your device: {changes[0]['entity_id']}. Use set_entity_friendly_name to rename it."
                else:
                    result["suggestion"] = "Multiple entities changed. Look for sensor or event entities related to your switch."
                
            elif tool_name == "set_entity_friendly_name":
                entity_id = arguments["entity_id"]
                friendly_name = arguments["friendly_name"]
                
                try:
                    result = self.ha.update_entity_registry(
                        entity_id=entity_id,
                        name=friendly_name
                    )
                    result = {
                        "success": True,
                        "entity_id": entity_id,
                        "new_friendly_name": friendly_name,
                        "message": f"Successfully renamed {entity_id} to '{friendly_name}'"
                    }
                except Exception as e:
                    return json.dumps({"error": f"Failed to update entity name: {str(e)}"})
            elif tool_name == "start_light_naming_wizard":
                import time
                
                # Find lights to identify
                lights = []
                if "entity_ids" in arguments and arguments["entity_ids"]:
                    # Use specific entity IDs
                    for entity_id in arguments["entity_ids"]:
                        entity = self.ha.get_states(entity_id)
                        if entity:
                            lights.append({
                                "entity_id": entity_id,
                                "current_name": entity.get("attributes", {}).get("friendly_name", ""),
                                "state": entity.get("state")
                            })
                elif "light_filter" in arguments:
                    # Search for lights matching filter
                    light_filter = arguments["light_filter"]
                    search_terms = self._get_search_terms_with_synonyms(light_filter)
                    
                    all_entities = self.ha.get_states()
                    for entity in all_entities:
                        entity_id = entity.get("entity_id", "")
                        if not entity_id.startswith("light."):
                            continue
                        
                        friendly_name = entity.get("attributes", {}).get("friendly_name", "")
                        entity_id_lower = entity_id.lower()
                        friendly_name_lower = friendly_name.lower()
                        
                        # Check if matches filter
                        for term in search_terms:
                            if term in entity_id_lower or term in friendly_name_lower:
                                lights.append({
                                    "entity_id": entity_id,
                                    "current_name": friendly_name,
                                    "state": entity.get("state")
                                })
                                break
                else:
                    # Get all lights
                    all_entities = self.ha.get_states()
                    for entity in all_entities:
                        entity_id = entity.get("entity_id", "")
                        if entity_id.startswith("light."):
                            lights.append({
                                "entity_id": entity_id,
                                "current_name": entity.get("attributes", {}).get("friendly_name", ""),
                                "state": entity.get("state")
                            })
                
                if not lights:
                    return json.dumps({"error": "No lights found matching your criteria"})
                
                # Initialize wizard session
                self.wizard_session = {
                    "type": "light_naming",
                    "lights": lights,
                    "current_index": 0,
                    "named_lights": [],
                    "naming_pattern": {}
                }
                
                # Blink the first light
                current_light = lights[0]
                self._blink_light(current_light["entity_id"])
                
                # Suggest a name
                suggested_name = self._suggest_friendly_name(
                    current_light["entity_id"],
                    self.wizard_session["naming_pattern"]
                )
                
                result = {
                    "wizard_started": True,
                    "total_lights": len(lights),
                    "current_light_index": 1,
                    "current_light": {
                        "entity_id": current_light["entity_id"],
                        "current_name": current_light["current_name"],
                        "suggested_name": suggested_name,
                        "is_blinking": True
                    },
                    "message": f"🔦 Light naming wizard started! Found {len(lights)} lights to identify.",
                    "instructions": f"Light 1/{len(lights)} is now blinking. Current name: '{current_light['current_name']}'. Suggested name: '{suggested_name}'. What would you like to name this light? (or say 'skip' to move to next, 'cancel' to stop)"
                }
            elif tool_name == "wizard_name_current_light":
                if not self.wizard_session or self.wizard_session.get("type") != "light_naming":
                    return json.dumps({"error": "No active light naming wizard session. Start one with start_light_naming_wizard."})
                
                friendly_name = arguments["friendly_name"]
                current_index = self.wizard_session["current_index"]
                current_light = self.wizard_session["lights"][current_index]
                
                # Update the entity name
                try:
                    self.ha.update_entity_registry(
                        entity_id=current_light["entity_id"],
                        name=friendly_name
                    )
                    
                    # Record this naming
                    self.wizard_session["named_lights"].append({
                        "entity_id": current_light["entity_id"],
                        "friendly_name": friendly_name
                    })
                    
                    # Update naming pattern based on user's choices
                    self.wizard_session["naming_pattern"] = self._detect_naming_pattern(
                        self.wizard_session["named_lights"]
                    )
                    
                except Exception as e:
                    return json.dumps({"error": f"Failed to rename light: {str(e)}"})
                
                # Move to next light
                self.wizard_session["current_index"] += 1
                
                # Check if we're done
                if self.wizard_session["current_index"] >= len(self.wizard_session["lights"]):
                    named_count = len(self.wizard_session["named_lights"])
                    total_count = len(self.wizard_session["lights"])
                    self.wizard_session = None  # Clear session
                    
                    result = {
                        "wizard_complete": True,
                        "lights_named": named_count,
                        "lights_skipped": total_count - named_count,
                        "message": f"✅ Wizard complete! Named {named_count} out of {total_count} lights."
                    }
                else:
                    # Blink next light
                    next_index = self.wizard_session["current_index"]
                    next_light = self.wizard_session["lights"][next_index]
                    self._blink_light(next_light["entity_id"])
                    
                    # Suggest name for next light
                    suggested_name = self._suggest_friendly_name(
                        next_light["entity_id"],
                        self.wizard_session["naming_pattern"]
                    )
                    
                    result = {
                        "light_named": True,
                        "previous_light": {
                            "entity_id": current_light["entity_id"],
                            "new_name": friendly_name
                        },
                        "current_light_index": next_index + 1,
                        "total_lights": len(self.wizard_session["lights"]),
                        "current_light": {
                            "entity_id": next_light["entity_id"],
                            "current_name": next_light["current_name"],
                            "suggested_name": suggested_name,
                            "is_blinking": True
                        },
                        "message": f"✓ Named as '{friendly_name}'. Moving to light {next_index + 1}/{len(self.wizard_session['lights'])}.",
                        "instructions": f"This light is now blinking. Suggested name: '{suggested_name}'. What would you like to name it?"
                    }
            elif tool_name == "wizard_skip_current_light":
                if not self.wizard_session or self.wizard_session.get("type") != "light_naming":
                    return json.dumps({"error": "No active light naming wizard session"})
                
                current_index = self.wizard_session["current_index"]
                current_light = self.wizard_session["lights"][current_index]
                
                # Move to next light without naming
                self.wizard_session["current_index"] += 1
                
                if self.wizard_session["current_index"] >= len(self.wizard_session["lights"]):
                    named_count = len(self.wizard_session["named_lights"])
                    total_count = len(self.wizard_session["lights"])
                    self.wizard_session = None
                    
                    result = {
                        "wizard_complete": True,
                        "lights_named": named_count,
                        "lights_skipped": total_count - named_count,
                        "message": f"✅ Wizard complete! Named {named_count} out of {total_count} lights."
                    }
                else:
                    next_index = self.wizard_session["current_index"]
                    next_light = self.wizard_session["lights"][next_index]
                    self._blink_light(next_light["entity_id"])
                    
                    suggested_name = self._suggest_friendly_name(
                        next_light["entity_id"],
                        self.wizard_session["naming_pattern"]
                    )
                    
                    result = {
                        "light_skipped": True,
                        "current_light_index": next_index + 1,
                        "total_lights": len(self.wizard_session["lights"]),
                        "current_light": {
                            "entity_id": next_light["entity_id"],
                            "current_name": next_light["current_name"],
                            "suggested_name": suggested_name,
                            "is_blinking": True
                        },
                        "message": f"⏭ Skipped. Moving to light {next_index + 1}/{len(self.wizard_session['lights'])}.",
                        "instructions": f"This light is now blinking. Suggested name: '{suggested_name}'. What would you like to name it?"
                    }
            elif tool_name == "wizard_cancel":
                if not self.wizard_session:
                    return json.dumps({"error": "No active wizard session"})
                
                named_count = len(self.wizard_session.get("named_lights", []))
                self.wizard_session = None
                
                result = {
                    "wizard_cancelled": True,
                    "lights_named_before_cancel": named_count,
                    "message": f"🛑 Wizard cancelled. {named_count} lights were named before cancellation."
                }
            else:
                return json.dumps({"error": f"Unknown tool: {tool_name}"})
            
            return json.dumps(result, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def process_message(self, user_message: str) -> str:
        try:
            self.conversation_history.append({"role": "user", "content": user_message})
            
            system_message = {
                "role": "system",
                "content": (
                    "You are a Home Assistant administration assistant. "
                    "You help users configure and manage their Home Assistant instance through natural language. "
                    "Use the provided tools to query and modify Home Assistant settings. "
                    "Always confirm destructive actions before executing them. "
                    "Provide clear, concise responses about what you've done or found. "
                    "If a tool returns an error, explain it clearly to the user and suggest alternatives."
                )
            }
            
            messages = [system_message] + self.conversation_history
            max_iterations = 10
            iteration = 0
            
            while iteration < max_iterations:
                iteration += 1
                
                try:
                    response = self.llm.chat(messages, tools=self.tools)
                except Exception as e:
                    error_msg = f"I encountered an error communicating with the AI service: {str(e)}. Please try again."
                    print(f"LLM Error: {e}")
                    return error_msg
                
                if response["tool_calls"]:
                    # Use raw tool_calls (with string arguments) for API
                    messages.append({
                        "role": "assistant",
                        "content": response.get("content") or "",
                        "tool_calls": response["tool_calls_raw"]
                    })
                    
                    # Use parsed tool_calls (with object arguments) for execution
                    for tool_call in response["tool_calls"]:
                        function_name = tool_call["function"]["name"]
                        function_args = tool_call["function"]["arguments"]
                        
                        print(f"Executing tool: {function_name} with args: {function_args}")
                        result = self._execute_tool(function_name, function_args)
                        print(f"Tool result: {result[:200]}..." if len(result) > 200 else f"Tool result: {result}")
                        
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "name": function_name,
                            "content": result
                        })
                else:
                    assistant_message = response["content"]
                    if assistant_message:
                        self.conversation_history.append({"role": "assistant", "content": assistant_message})
                        return assistant_message
                    else:
                        return "I received an empty response. Please try asking your question again."
            
            return "I've reached the maximum number of iterations. Please try breaking down your request into smaller steps."
        
        except Exception as e:
            error_msg = f"An unexpected error occurred: {str(e)}. Please try again or contact support if the issue persists."
            print(f"Process Message Error: {e}")
            import traceback
            traceback.print_exc()
            return error_msg
    
    def reset_conversation(self):
        self.conversation_history = []
