#!/bin/bash

# Installation script for HA Admin Agent service on web1

PROJECT_DIR="/home/lawr/ha-admin-agent"
SERVICE_NAME="ha-admin-agent.service"

echo "Installing HA Admin Agent service on web1.q.lcs.ai..."

# Create logs directory if it doesn't exist
mkdir -p "$PROJECT_DIR/logs"

# Copy service file to systemd
echo "Installing systemd service..."
sudo cp "$PROJECT_DIR/$SERVICE_NAME" /etc/systemd/system/

# Set proper permissions
sudo chmod 644 /etc/systemd/system/$SERVICE_NAME

# Reload systemd daemon
echo "Reloading systemd..."
sudo systemctl daemon-reload

# Enable service to start at boot
echo "Enabling service..."
sudo systemctl enable $SERVICE_NAME

# Start the service
echo "Starting service..."
sudo systemctl start $SERVICE_NAME

# Check status
echo ""
echo "Service status:"
sudo systemctl status $SERVICE_NAME --no-pager

echo ""
echo "✓ Service installation complete!"
echo ""
echo "Useful commands:"
echo "  - Check status:  sudo systemctl status ha-admin-agent"
echo "  - View logs:     sudo journalctl -u ha-admin-agent -f"
echo "  - View app logs: tail -f $PROJECT_DIR/logs/service.log"
echo "  - Stop service:  sudo systemctl stop ha-admin-agent"
echo "  - Start service: sudo systemctl start ha-admin-agent"
echo "  - Restart:       sudo systemctl restart ha-admin-agent"
echo "  - Disable boot:  sudo systemctl disable ha-admin-agent"
