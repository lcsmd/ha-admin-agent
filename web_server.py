"""
Home Assistant AI Admin Agent - Web Server
Created by Lawrence C. Sullivan, M.D. (c) 2025
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import threading
import json
from config import Config
from ha_client import HomeAssistantClient
from llm_client import LLMClient
from agent import HomeAssistantAgent
from file_manager import HAFileManager


app = Flask(__name__)
app.config['SECRET_KEY'] = 'ha-admin-agent-secret-key'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

config = None
ha_client = None
llm_client = None
file_manager = None
agents = {}


def init_clients():
    global config, ha_client, llm_client, file_manager
    
    config = Config()
    ha_client = HomeAssistantClient(config.ha_url, config.ha_token)
    
    if config.llm_provider == "openai":
        llm_client = LLMClient("openai", config.llm_model, api_key=config.openai_api_key)
    else:
        llm_client = LLMClient("ollama", config.llm_model, base_url=config.ollama_url)
    
    if hasattr(config, 'ssh_host') and config.ssh_host:
        try:
            file_manager = HAFileManager(
                host=config.ssh_host,
                username=config.ssh_username,
                password=config.ssh_password if hasattr(config, 'ssh_password') else None,
                key_path=config.ssh_key_path if hasattr(config, 'ssh_key_path') else None,
                port=config.ssh_port if hasattr(config, 'ssh_port') else 22
            )
        except Exception as e:
            print(f"Failed to initialize file manager: {e}")
            file_manager = None


def get_agent(session_id: str) -> HomeAssistantAgent:
    if session_id not in agents:
        agents[session_id] = HomeAssistantAgent(ha_client, llm_client, file_manager)
    return agents[session_id]


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/health')
def health():
    try:
        ha_config = ha_client.get_config()
        return jsonify({
            "status": "ok",
            "ha_version": ha_config.get("version"),
            "ha_location": ha_config.get("location_name"),
            "llm_provider": config.llm_provider,
            "llm_model": config.llm_model,
            "ssh_enabled": file_manager is not None
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/entities')
def get_entities():
    try:
        entities = ha_client.get_states()
        return jsonify(entities)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/areas')
def get_areas():
    try:
        areas = ha_client.get_area_registry()
        return jsonify(areas)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/automations')
def get_automations():
    try:
        automations = ha_client.get_automations()
        return jsonify(automations)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/config')
def get_config():
    try:
        ha_config = ha_client.get_config()
        return jsonify(ha_config)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    emit('connected', {'session_id': request.sid})


@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected: {request.sid}')
    if request.sid in agents:
        del agents[request.sid]


@socketio.on('message')
def handle_message(data):
    session_id = request.sid
    user_message = data.get('message', '')
    
    if not user_message:
        emit('error', {'message': 'Empty message'})
        return
    
    emit('thinking', {'status': 'processing'})
    
    def process_in_background():
        try:
            print(f"[BG] Processing message for session {session_id}", flush=True)
            agent = get_agent(session_id)
            print(f"[BG] Calling process_message", flush=True)
            response = agent.process_message(user_message)
            print(f"[BG] Got response (length: {len(response)})", flush=True)
            socketio.emit('response', {'message': response}, to=session_id)
            print(f"[BG] Response emitted", flush=True)
        except Exception as e:
            print(f"[BG] ERROR: {e}", flush=True)
            import traceback
            traceback.print_exc()
            socketio.emit('error', {'message': str(e)}, to=session_id)
    
    socketio.start_background_task(process_in_background)


@socketio.on('reset')
def handle_reset():
    session_id = request.sid
    if session_id in agents:
        agents[session_id].reset_conversation()
    emit('reset_complete', {'message': 'Conversation history cleared'})


if __name__ == '__main__':
    init_clients()
    print(f"Starting HA Admin Agent Web Server...")
    print(f"Connected to: {config.ha_url}")
    print(f"LLM Provider: {config.llm_provider} ({config.llm_model})")
    print(f"SSH File Access: {'Enabled' if file_manager else 'Disabled'}")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
