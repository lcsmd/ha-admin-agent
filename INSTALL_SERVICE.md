# Install HA Admin Agent Service on web1

## Quick Install (One Command)

SSH into web1 and run this single command:

```bash
cd ~/ha-admin-agent && mkdir -p logs && cat > ha-admin-agent.service << 'EOF'
[Unit]
Description=Home Assistant Admin Agent Web Server
After=network.target

[Service]
Type=simple
User=lawr
WorkingDirectory=/home/lawr/ha-admin-agent
ExecStart=/home/lawr/ha-admin-agent/venv/bin/python /home/lawr/ha-admin-agent/web_server.py
Restart=always
RestartSec=10
StandardOutput=append:/home/lawr/ha-admin-agent/logs/service.log
StandardError=append:/home/lawr/ha-admin-agent/logs/service.error.log
Environment="PATH=/home/lawr/ha-admin-agent/venv/bin:/usr/local/bin:/usr/bin:/bin"

[Install]
WantedBy=multi-user.target
EOF
sudo cp ha-admin-agent.service /etc/systemd/system/ && sudo chmod 644 /etc/systemd/system/ha-admin-agent.service && sudo systemctl daemon-reload && sudo systemctl enable ha-admin-agent && sudo systemctl stop ha-admin-agent 2>/dev/null; sudo systemctl start ha-admin-agent && sleep 2 && sudo systemctl status ha-admin-agent --no-pager
```

## Or use the setup script

```bash
sshpass -p 'apgar-66' ssh lawr@10.1.47.17
cd ~/ha-admin-agent
./setup_service.sh
```

## Service Commands

```bash
# Check status
sudo systemctl status ha-admin-agent

# View logs
sudo journalctl -u ha-admin-agent -f
tail -f ~/ha-admin-agent/logs/service.log

# Start/Stop/Restart
sudo systemctl start ha-admin-agent
sudo systemctl stop ha-admin-agent
sudo systemctl restart ha-admin-agent

# Disable auto-start
sudo systemctl disable ha-admin-agent
```
