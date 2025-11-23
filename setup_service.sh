#!/bin/bash

# All-in-one script to set up HA Admin Agent as a systemd service on web1
# Run this script ON the web1 server after SSHing in

set -e

PROJECT_DIR="$HOME/ha-admin-agent"
SERVICE_NAME="ha-admin-agent.service"

echo "=== HA Admin Agent Service Setup ==="
echo ""

# Check if we're in the right directory
if [ ! -f "$PROJECT_DIR/web_server.py" ]; then
    echo "Error: web_server.py not found in $PROJECT_DIR"
    exit 1
fi

cd "$PROJECT_DIR"

# Create logs directory
echo "Creating logs directory..."
mkdir -p logs

# Create systemd service file
echo "Creating systemd service file..."
cat > "$SERVICE_NAME" << 'EOF'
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

# Install the service
echo "Installing systemd service..."
sudo cp "$SERVICE_NAME" /etc/systemd/system/
sudo chmod 644 /etc/systemd/system/$SERVICE_NAME

# Reload systemd
echo "Reloading systemd daemon..."
sudo systemctl daemon-reload

# Enable service
echo "Enabling service to start at boot..."
sudo systemctl enable $SERVICE_NAME

# Stop any existing instance
echo "Stopping any existing service instance..."
sudo systemctl stop $SERVICE_NAME 2>/dev/null || true

# Start the service
echo "Starting service..."
sudo systemctl start $SERVICE_NAME

# Wait a moment for startup
sleep 2

# Check status
echo ""
echo "=== Service Status ==="
sudo systemctl status $SERVICE_NAME --no-pager || true

echo ""
echo "=== Installation Complete! ==="
echo ""
echo "The service will:"
echo "  ✓ Start automatically at boot"
echo "  ✓ Restart automatically if it crashes"
echo "  ✓ Run on http://0.0.0.0:5000"
echo ""
echo "Useful commands:"
echo "  sudo systemctl status ha-admin-agent     # Check status"
echo "  sudo systemctl stop ha-admin-agent       # Stop service"
echo "  sudo systemctl start ha-admin-agent      # Start service"
echo "  sudo systemctl restart ha-admin-agent    # Restart service"
echo "  sudo systemctl disable ha-admin-agent    # Disable auto-start"
echo "  sudo journalctl -u ha-admin-agent -f     # View system logs"
echo "  tail -f ~/ha-admin-agent/logs/service.log        # View app logs"
echo "  tail -f ~/ha-admin-agent/logs/service.error.log  # View error logs"
