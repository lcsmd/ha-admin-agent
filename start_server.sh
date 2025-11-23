#!/bin/bash

# Simple script to start the HA Admin Agent server on web1.q.lcs.ai

echo "Starting HA Admin Agent on web1.q.lcs.ai..."
echo ""
echo "This will:"
echo "  1. SSH into web1.q.lcs.ai"
echo "  2. Start the web server in a screen session"
echo "  3. You can detach with Ctrl+A then D"
echo ""
echo "Press Enter to continue..."
read

ssh -t lawr@10.1.40.17 "cd ~/ha-admin-agent && source venv/bin/activate && python web_server.py"
