#!/usr/bin/env python3
"""Quick test to verify Home Assistant connection"""

from config import Config
from ha_client import HomeAssistantClient

def test_connection():
    print("Testing Home Assistant connection...")
    print("=" * 50)
    
    try:
        # Load config
        config = Config()
        print(f"✓ Config loaded")
        print(f"  HA URL: {config.ha_url}")
        print(f"  LLM Provider: {config.llm_provider}")
        print(f"  LLM Model: {config.llm_model}")
        
        # Test HA connection
        ha = HomeAssistantClient(config.ha_url, config.ha_token)
        ha_config = ha.get_config()
        
        print(f"\n✓ Connected to Home Assistant!")
        print(f"  Version: {ha_config.get('version')}")
        print(f"  Location: {ha_config.get('location_name')}")
        print(f"  Time Zone: {ha_config.get('time_zone')}")
        print(f"  Units: {ha_config.get('unit_system', {}).get('length')} / {ha_config.get('unit_system', {}).get('temperature')}")
        
        # Get entity count
        states = ha.get_states()
        print(f"  Entities: {len(states)}")
        
        # Get areas
        try:
            areas = ha.get_area_registry()
            print(f"  Areas: {len(areas)}")
        except:
            print(f"  Areas: N/A")
        
        # Get automations
        try:
            automations = ha.get_automations()
            print(f"  Automations: {len(automations)}")
        except:
            print(f"  Automations: N/A")
        
        print("\n" + "=" * 50)
        print("✓ All tests passed! Ready to start the web server.")
        print("\nRun: venv/bin/python web_server.py")
        print("Then open: http://localhost:5000")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Connection failed!")
        print(f"Error: {str(e)}")
        print("\nPlease check:")
        print("  1. Home Assistant is running at http://10.1.100.10:8123")
        print("  2. Your token is correct in .env")
        print("  3. Network connectivity to the HA server")
        return False

if __name__ == "__main__":
    test_connection()
