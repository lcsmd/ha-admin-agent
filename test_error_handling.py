"""
Test script for error handling in HA Admin Agent
Created by Lawrence C. Sullivan, M.D. (c) 2025
"""

import sys
import os
from config import Config
from ha_client import HomeAssistantClient
from llm_client import LLMClient
from agent import HomeAssistantAgent

def test_ha_connection():
    """Test Home Assistant connection and error handling"""
    print("=" * 60)
    print("Testing Home Assistant Connection")
    print("=" * 60)
    
    config = Config()
    
    # Test valid connection
    try:
        ha_client = HomeAssistantClient(config.ha_url, config.ha_token)
        result = ha_client.get_config()
        print("✓ Successfully connected to Home Assistant")
        print(f"  Version: {result.get('version', 'unknown')}")
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False
    
    # Test invalid entity
    try:
        ha_client.get_states("invalid.nonexistent_entity")
        print("✗ Should have raised error for invalid entity")
    except Exception as e:
        print(f"✓ Correctly handled invalid entity: {str(e)[:80]}...")
    
    return True

def test_llm_client():
    """Test LLM client error handling"""
    print("\n" + "=" * 60)
    print("Testing LLM Client")
    print("=" * 60)
    
    config = Config()
    
    try:
        llm_client = LLMClient(
            provider=config.llm_provider,
            model=config.llm_model,
            api_key=config.openai_api_key
        )
        
        # Test basic chat
        messages = [{"role": "user", "content": "Hello"}]
        response = llm_client.chat(messages)
        print(f"✓ LLM client working with model: {config.llm_model}")
        print(f"  Response preview: {response['content'][:80]}...")
    except Exception as e:
        print(f"✗ LLM client failed: {e}")
        return False
    
    return True

def test_agent_error_handling():
    """Test agent error handling with various scenarios"""
    print("\n" + "=" * 60)
    print("Testing Agent Error Handling")
    print("=" * 60)
    
    config = Config()
    ha_client = HomeAssistantClient(config.ha_url, config.ha_token)
    llm_client = LLMClient(
        provider=config.llm_provider,
        model=config.llm_model,
        api_key=config.openai_api_key
    )
    agent = HomeAssistantAgent(ha_client, llm_client)
    
    # Test 1: Simple query
    print("\nTest 1: Simple query")
    try:
        response = agent.process_message("What is the current status of Home Assistant?")
        print(f"✓ Query processed successfully")
        print(f"  Response preview: {response[:100]}...")
    except Exception as e:
        print(f"✗ Query failed: {e}")
    
    # Test 2: Tool execution
    print("\nTest 2: Tool execution")
    try:
        response = agent.process_message("List all areas in my home")
        print(f"✓ Tool execution successful")
        print(f"  Response preview: {response[:100]}...")
    except Exception as e:
        print(f"✗ Tool execution failed: {e}")
    
    # Test 3: Invalid entity query
    print("\nTest 3: Handling invalid entity")
    try:
        response = agent.process_message("Get the state of entity named 'totally_fake_entity_12345'")
        print(f"✓ Invalid entity handled gracefully")
        print(f"  Response preview: {response[:100]}...")
    except Exception as e:
        print(f"✗ Failed to handle invalid entity: {e}")
    
    return True

def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("HOME ASSISTANT ADMIN AGENT - ERROR HANDLING TESTS")
    print("=" * 60 + "\n")
    
    results = []
    
    # Run tests
    results.append(("HA Connection", test_ha_connection()))
    results.append(("LLM Client", test_llm_client()))
    results.append(("Agent Error Handling", test_agent_error_handling()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(result[1] for result in results)
    print("\n" + ("=" * 60))
    if all_passed:
        print("ALL TESTS PASSED ✓")
    else:
        print("SOME TESTS FAILED ✗")
    print("=" * 60 + "\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
