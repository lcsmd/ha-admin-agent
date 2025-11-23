# Deployment Guide - web1.q.lcs.ai

This guide will help you deploy the HA Admin Agent to your Ubuntu server.

## Prerequisites

- SSH access to web1.q.lcs.ai (10.1.40.17)
- Home Assistant running at 10.1.100.10:8123
- Home Assistant long-lived access token

## Step 1: Transfer Project to Server

From your Mac:

```bash
# Create tarball of the project (excluding venv and temp files)
cd ~/Projects
tar -czf ha-admin-agent.tar.gz ha --exclude=ha/venv --exclude=ha/.DS_Store --exclude=ha/.factory

# Transfer to web1 (username: lawr, password: <YOUR_PASSWORD>)
scp ha-admin-agent.tar.gz lawr@10.1.40.17:/tmp/

# Or use the automated deploy script (see bottom of this file)
```

## Step 2: Setup on Server

SSH into the server:

```bash
ssh lawr@10.1.40.17
# Password: <YOUR_PASSWORD>
```

Extract and setup:

```bash
# Create directory (use lawr's home directory for easier management)
mkdir -p ~/ha-admin-agent
cd ~/ha-admin-agent

# Extract project
tar -xzf /tmp/ha-admin-agent.tar.gz --strip-components=1
rm /tmp/ha-admin-agent.tar.gz

# Install Python and dependencies
sudo apt update
sudo apt install -y python3 python3-pip python3-venv

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

## Step 3: Configure Environment

Edit the `.env` file:

```bash
cd ~/ha-admin-agent
nano .env
```

**Required Configuration:**

The `.env` is already configured with most settings. You only need to add your **Home Assistant token**:

```env
# Home Assistant
HA_URL=http://10.1.100.10:8123
HA_TOKEN=YOUR_HA_TOKEN_HERE  # ← ADD YOUR TOKEN HERE

# LLM - Using OpenAI (already configured with your key)
OPENAI_API_KEY=sk-YOUR_OPENAI_API_KEY_HERE
LLM_PROVIDER=openai
LLM_MODEL=gpt-4-turbo-preview

# Alternative: Use local Ollama (3x GPU server at ubuai.q.lcs.ai)
# LLM_PROVIDER=ollama
# OLLAMA_URL=http://ollama.lcs.ai
# LLM_MODEL=llama3.1:70b

# SSH (already configured with credentials)
SSH_HOST=10.1.100.10
SSH_PORT=22
SSH_USERNAME=root
SSH_PASSWORD=<YOUR_PASSWORD>
```

## Step 4: Get Home Assistant Token

1. Open: http://10.1.100.10:8123
2. Login to Home Assistant
3. Click profile (bottom left)
4. Scroll to "Long-Lived Access Tokens"
5. Click "Create Token" → Name it "HA Admin Agent"
6. Copy the token
7. Paste it into `.env` as `HA_TOKEN`

## Step 5: Test the Application

```bash
cd ~/ha-admin-agent
source venv/bin/activate
python web_server.py
```

You should see:
```
Starting HA Admin Agent Web Server...
Connected to: http://10.1.100.10:8123
LLM Provider: openai (gpt-4-turbo-preview)
SSH File Access: Enabled/Disabled
```

**Test it:** Open http://10.1.40.17:5000 in your browser

Press `Ctrl+C` to stop the test.

## Step 6: Create Systemd Service (Optional - Run as Background Service)

Create a service file to run the app automatically:

```bash
sudo nano /etc/systemd/system/ha-admin-agent.service
```

Add this content:

```ini
[Unit]
Description=Home Assistant Admin Agent Web Server
After=network.target

[Service]
Type=simple
User=lawr
Group=lawr
WorkingDirectory=/home/lawr/ha-admin-agent
Environment="PATH=/home/lawr/ha-admin-agent/venv/bin"
ExecStart=/home/lawr/ha-admin-agent/venv/bin/python web_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Start the service:

```bash
# Reload systemd
sudo systemctl daemon-reload

# Start the service
sudo systemctl start ha-admin-agent

# Enable on boot
sudo systemctl enable ha-admin-agent

# Check status
sudo systemctl status ha-admin-agent
```

**Alternative**: Run in a screen session:
```bash
screen -S ha-admin
cd ~/ha-admin-agent
source venv/bin/activate
python web_server.py
# Press Ctrl+A then D to detach
# Reconnect with: screen -r ha-admin
```

## Step 7: Configure Reverse Proxy (Optional)

If you want to access via a domain name through HAProxy:

### Option A: Direct Access (No HAProxy)
Just use: **http://10.1.40.17:5000**

### Option B: Setup HAProxy Route

On ubu6.q.lcs.ai (10.1.50.100), add to HAProxy config:

```haproxy
frontend http-in
    # ... existing config ...
    acl is_haadmin hdr(host) -i haadmin.lcs.ai
    use_backend haadmin if is_haadmin

backend haadmin
    server web1 10.1.40.17:5000 check
```

Then reload HAProxy:
```bash
sudo systemctl reload haproxy
```

Access via: **http://haadmin.lcs.ai**

## Step 8: Verify Everything Works

1. **Open the web interface**:
   - Direct: http://10.1.40.17:5000
   - Or via HAProxy: http://haadmin.lcs.ai

2. **Test commands**:
   - "Show me all my lights"
   - "What version of Home Assistant?"
   - "Create a new area called Test"

3. **Check logs**:
   ```bash
   sudo journalctl -u ha-admin-agent -f
   ```

## Troubleshooting

### Can't connect to Home Assistant
```bash
# Test from server
curl http://10.1.100.10:8123/api/

# Should return error about authentication (that's expected)
# If connection refused, check HA is running
```

### Service won't start
```bash
# Check logs
sudo journalctl -u ha-admin-agent -n 50

# Run manually to see errors
cd /var/www/ha-admin-agent
source venv/bin/activate
python web_server.py
```

### OpenAI API errors
- Verify the API key is valid
- Check you have credits on your OpenAI account

### Switch to Ollama (Local LLM)
Edit `.env`:
```env
LLM_PROVIDER=ollama
OLLAMA_URL=http://ollama.lcs.ai
LLM_MODEL=llama3.1:70b
```

Restart:
```bash
sudo systemctl restart ha-admin-agent
```

## Useful Commands

```bash
# View logs (if using systemd)
sudo journalctl -u ha-admin-agent -f

# Restart service
sudo systemctl restart ha-admin-agent

# Stop service
sudo systemctl stop ha-admin-agent

# Check status
sudo systemctl status ha-admin-agent

# Edit config
cd ~/ha-admin-agent
nano .env

# Manual run (for testing)
cd ~/ha-admin-agent
source venv/bin/activate
python web_server.py
```

## Security Notes

- The `.env` file contains sensitive credentials
- Make sure permissions are correct: `chmod 600 .env`
- Consider using SSH keys instead of passwords
- The OpenAI API key is already in the `.env` file
- Keep the Home Assistant token secure

## Next Steps

Once deployed:
1. Access the beautiful web interface
2. Start managing your Home Assistant with natural language
3. Create automations by just asking!
4. Monitor the system via the dashboard
