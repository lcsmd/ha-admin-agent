#!/bin/bash

# Installation script for HA Admin Agent service

PROJECT_DIR="/Users/lawr/Projects/ha"
PLIST_FILE="com.lawr.ha-admin-agent.plist"
LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"

echo "Installing HA Admin Agent service..."

# Create logs directory if it doesn't exist
mkdir -p "$PROJECT_DIR/logs"

# Create LaunchAgents directory if it doesn't exist
mkdir -p "$LAUNCH_AGENTS_DIR"

# Copy plist file to LaunchAgents
echo "Copying service configuration..."
cp "$PROJECT_DIR/$PLIST_FILE" "$LAUNCH_AGENTS_DIR/"

# Set proper permissions
chmod 644 "$LAUNCH_AGENTS_DIR/$PLIST_FILE"

# Unload if already loaded (ignore errors)
launchctl unload "$LAUNCH_AGENTS_DIR/$PLIST_FILE" 2>/dev/null

# Load the service
echo "Loading service..."
launchctl load "$LAUNCH_AGENTS_DIR/$PLIST_FILE"

# Check if loaded successfully
if launchctl list | grep -q "com.lawr.ha-admin-agent"; then
    echo "✓ Service installed and loaded successfully!"
    echo ""
    echo "The service will now:"
    echo "  - Start automatically at boot"
    echo "  - Restart automatically if it crashes"
    echo "  - Run on http://0.0.0.0:5000"
    echo ""
    echo "Useful commands:"
    echo "  - Check status:  launchctl list | grep ha-admin-agent"
    echo "  - View logs:     tail -f $PROJECT_DIR/logs/service.log"
    echo "  - View errors:   tail -f $PROJECT_DIR/logs/service.error.log"
    echo "  - Stop service:  launchctl unload ~/Library/LaunchAgents/$PLIST_FILE"
    echo "  - Start service: launchctl load ~/Library/LaunchAgents/$PLIST_FILE"
else
    echo "✗ Failed to load service"
    echo "Check logs at: $PROJECT_DIR/logs/"
    exit 1
fi
