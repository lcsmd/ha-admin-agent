# Quick Start Guide

## Automated Deployment (Easiest!)

```bash
cd ~/Projects/ha
./deploy.sh
```

This will automatically:
1. Package the project
2. Transfer to web1.q.lcs.ai
3. Setup Python environment
4. Install dependencies

Then just add your HA token (see Step 1 below) and start the server!

---

## Manual Setup

### Step 1: Get Your Home Assistant Token

1. Open http://10.1.100.10:8123 in your browser
2. Log in to Home Assistant
3. Click your **profile icon** (bottom left)
4. Scroll to **"Long-Lived Access Tokens"**
5. Click **"Create Token"**
6. Name it: "HA Admin Agent"
7. **Copy the token** (you won't see it again!)

### Step 2: Add Token to Configuration

**If deployed to web1.q.lcs.ai:**
```bash
ssh lawr@10.1.40.17
# Password: apgar-66
cd ~/ha-admin-agent
nano .env
# Add your HA_TOKEN, save and exit
```

**If running locally on Mac:**
```bash
cd ~/Projects/ha
nano .env
# Add your HA_TOKEN, save and exit
```

**Everything else is already configured!**
- ✅ OpenAI API key
- ✅ Home Assistant URL (10.1.100.10)
- ✅ Ollama URL (ollama.lcs.ai)
- ✅ SSH credentials

### Step 3: Start the Agent

**On web1.q.lcs.ai (Recommended):**
```bash
ssh lawr@10.1.40.17
cd ~/ha-admin-agent
source venv/bin/activate
python web_server.py
```
Access: 
- Direct: **http://10.1.40.17:5000**
- Via HAProxy: **http://ham.lcs.ai** (after HAProxy configured)

**Or locally on Mac:**
```bash
cd ~/Projects/ha
venv/bin/python web_server.py
```
Access: **http://localhost:5000**

## Step 4: Try It Out!

Example commands to try:

```
"Show me all my lights"
"Create a new area called Office"
"Turn on the living room light"
"Create an automation to turn on porch light at sunset"
"List all my automations"
"What version of Home Assistant am I running?"
```

## Troubleshooting

**Can't connect to Home Assistant:**
- Check that HA is running at http://10.1.10.20:8123
- Verify your token is correct in `.env`

**LLM errors:**
- OpenAI: Check your API key has credits
- Ollama: Make sure it's running (`ollama serve`)

**SSH not working:**
- This is optional - only needed for creating automations
- Check SSH credentials in `.env`
- Make sure SSH is enabled on your HA VM

## What's Next?

The agent can:
- ✅ Control all your devices
- ✅ Create and manage automations
- ✅ Manage areas and entities
- ✅ Query system status
- ✅ Modify configuration files (with SSH)

Just ask in natural language!
