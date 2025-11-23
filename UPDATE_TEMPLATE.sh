#!/bin/bash

# Simple script to update just the HTML template with copyright

echo "Updating web template with copyright..."
echo ""

# Create a temporary file with just the template
mkdir -p /tmp/ha-update
cp templates/index.html /tmp/ha-update/

# Create the update package
cd /tmp/ha-update
tar -czf /tmp/template-update.tar.gz index.html

echo "Package created: /tmp/template-update.tar.gz"
echo ""
echo "Now run these commands to update web1:"
echo ""
echo "# Copy the file"
echo "scp /tmp/template-update.tar.gz lawr@10.1.40.17:/tmp/"
echo ""
echo "# SSH to web1 and extract"
echo "ssh lawr@10.1.40.17"
echo "cd ~/ha-admin-agent/templates"
echo "tar -xzf /tmp/template-update.tar.gz"
echo "rm /tmp/template-update.tar.gz"
echo ""
echo "# Restart the web server"
echo "# If running in screen: screen -r ha-admin"
echo "# Then Ctrl+C to stop, and run again:"
echo "cd ~/ha-admin-agent && source venv/bin/activate && python web_server.py"
