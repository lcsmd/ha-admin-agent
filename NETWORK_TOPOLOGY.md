# Network Topology

## Infrastructure Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Internet                                 │
│                  *.lcs.ai (via HAProxy)                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  HAProxy Reverse Proxy Server                                    │
│  Hostname: ubu6.q.lcs.ai                                         │
│  IP: 10.1.50.100                                                 │
│  SSH Port: 2222 (non-standard)                                   │
│                                                                   │
│  Routes:                                                         │
│  • ollama.lcs.ai → 10.1.10.20:11434                             │
│  • (other services TBD)                                          │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
┌─────────────────┐  ┌──────────────┐  ┌──────────────┐
│ Home Assistant  │  │ Web Server    │  │ Ollama AI    │
│ VM (Proxmox)    │  │               │  │ Server       │
├─────────────────┤  ├──────────────┤  ├──────────────┤
│ IP: 10.1.100.10 │  │ web1.q.lcs.ai│  │ ubuai.q.lcs.ai│
│ Port: 8123      │  │ 10.1.40.17   │  │ 10.1.10.20   │
│ SSH: 22         │  │ Ubuntu 24.04 │  │ Port: 11434  │
│                 │  │              │  │ 3x NVIDIA GPU│
│ Services:       │  │ Services:    │  │              │
│ • HA Core       │  │ • Flask Web  │  │ Services:    │
│ • REST API      │  │ • SocketIO   │  │ • Ollama     │
│ • Automations   │  │ • HA Agent   │  │ • LLM Models │
└─────────────────┘  └──────────────┘  └──────────────┘
```

## Server Details

### 1. HAProxy Server (ubu6.q.lcs.ai)
- **IP**: 10.1.50.100
- **SSH**: Port 2222 (non-standard)
- **Credentials**: lawr / <YOUR_PASSWORD>
- **Role**: Reverse proxy and SSL termination
- **Routes**: 
  - `ollama.lcs.ai` → `10.1.10.20:11434`

### 2. Proxmox Hypervisor
- **IP**: 10.1.33.1
- **Credentials**: root / <YOUR_PASSWORD>
- **Role**: Virtualization host for all VMs

### 3. Home Assistant VM (Proxmox)
- **IP**: 10.1.100.10
- **Port**: 8123 (HTTP)
- **SSH**: Port 22
- **Credentials**: root / <YOUR_PASSWORD>
- **Access**: Direct IP or via HAProxy
- **Services**:
  - Home Assistant Core
  - REST API
  - WebSocket API
  - Automation Engine

### 4. Web Server (web1.q.lcs.ai)
- **IP**: 10.1.40.17
- **OS**: Ubuntu Server 24.04
- **SSH**: Port 22
- **Credentials**: lawr / <YOUR_PASSWORD>
- **Role**: Host the HA Admin Agent Web Interface
- **Services**:
  - Flask web server (port 5000)
  - WebSocket for real-time chat
  - HA Agent orchestration

### 5. Ollama AI Server (ubuai.q.lcs.ai)
- **IP**: 10.1.10.20
- **Port**: 11434
- **SSH**: Port 22
- **Credentials**: Passwordless SSH from MacPro (lawr user)
- **Hardware**: 3x NVIDIA GPUs
- **Public URL**: http://ollama.lcs.ai (via HAProxy)
- **Direct URL**: http://10.1.10.20:11434
- **Models**: Llama 3.1 (70B and other sizes)

## Network Configuration

### Current Setup (.env)
```env
# Home Assistant
HA_URL=http://10.1.100.10:8123

# LLM (Using OpenAI)
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-YOUR_OPENAI_API_KEY_HERE

# Alternative: Ollama (3x GPU server)
# LLM_PROVIDER=ollama
# OLLAMA_URL=http://ollama.lcs.ai

# SSH to HA VM
SSH_HOST=10.1.100.10
SSH_PORT=22
SSH_USERNAME=root
```

## Deployment Plan

### Option 1: Deploy on web1.q.lcs.ai (Recommended)
```bash
# On web1.q.lcs.ai (10.1.40.17)
cd /var/www/ha-admin-agent
source venv/bin/activate
python web_server.py

# Access via: http://10.1.40.17:5000
# Or setup HAProxy route: haadmin.lcs.ai → 10.1.40.17:5000
```

### Option 2: Run Locally (Mac)
```bash
# On your Mac
cd ~/Projects/ha
venv/bin/python web_server.py

# Access via: http://localhost:5000
```

## Security Notes

1. **API Keys**: OpenAI key is configured in `.env`
2. **HA Token**: Needs to be generated and added to `.env`
3. **SSH Access**: Direct to HA VM at 10.1.100.10:22
4. **HAProxy SSH**: Uses non-standard port 2222
5. **Internal Network**: All servers on 10.1.x.x subnet

## Next Steps

1. Transfer project to web1.q.lcs.ai
2. Install Python dependencies on web1
3. Configure `.env` with HA token
4. Start web server
5. (Optional) Configure HAProxy route for public access
