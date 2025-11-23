#!/bin/bash

# Automated deployment script for HA Admin Agent to web1.q.lcs.ai
# Usage: ./deploy.sh

set -e

echo "========================================"
echo "HA Admin Agent Deployment Script"
echo "Target: web1.q.lcs.ai (10.1.40.17)"
echo "========================================"
echo ""

# Configuration
WEB_SERVER="lawr@10.1.40.17"
REMOTE_DIR="~/ha-admin-agent"
PROJECT_NAME="ha-admin-agent"

echo "Step 1: Creating tarball..."
cd ~/Projects/ha
tar -czf /tmp/${PROJECT_NAME}.tar.gz \
    --exclude='venv' \
    --exclude='.DS_Store' \
    --exclude='.factory' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    .

echo "✓ Tarball created"
echo ""

echo "Step 2: Transferring to web1..."
scp /tmp/${PROJECT_NAME}.tar.gz ${WEB_SERVER}:/tmp/
echo "✓ Transfer complete"
echo ""

echo "Step 3: Setting up on server..."
ssh ${WEB_SERVER} << 'ENDSSH'
    # Create directory
    mkdir -p ~/ha-admin-agent
    cd ~/ha-admin-agent
    
    # Extract
    echo "Extracting files..."
    tar -xzf /tmp/ha-admin-agent.tar.gz
    rm /tmp/ha-admin-agent.tar.gz
    
    # Check if venv exists, if not create it
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Install/update dependencies
    echo "Installing dependencies..."
    source venv/bin/activate
    pip install --upgrade pip > /dev/null 2>&1
    pip install -r requirements.txt > /dev/null 2>&1
    
    echo "✓ Setup complete"
ENDSSH

echo ""
echo "Step 4: Checking .env configuration..."
ssh ${WEB_SERVER} << 'ENDSSH'
    cd ~/ha-admin-agent
    
    if grep -q "your_long_lived_access_token_here" .env; then
        echo "⚠️  WARNING: You need to add your Home Assistant token to .env"
        echo ""
        echo "Run this command to edit:"
        echo "  ssh lawr@10.1.40.17"
        echo "  cd ~/ha-admin-agent"
        echo "  nano .env"
        echo ""
        echo "Get token from: http://10.1.100.10:8123"
        echo "(Profile → Long-Lived Access Tokens → Create Token)"
    else
        echo "✓ HA token appears to be configured"
    fi
ENDSSH

echo ""
echo "========================================"
echo "Deployment Summary"
echo "========================================"
echo "Location: ${WEB_SERVER}:${REMOTE_DIR}"
echo "Access: http://10.1.40.17:5000"
echo ""
echo "To start the server:"
echo "  ssh lawr@10.1.40.17"
echo "  cd ~/ha-admin-agent"
echo "  source venv/bin/activate"
echo "  python web_server.py"
echo ""
echo "Or run in background:"
echo "  ssh lawr@10.1.40.17"
echo "  screen -S ha-admin"
echo "  cd ~/ha-admin-agent && source venv/bin/activate && python web_server.py"
echo "  # Press Ctrl+A then D to detach"
echo ""
echo "✓ Deployment complete!"
echo "========================================"

# Clean up local tarball
rm /tmp/${PROJECT_NAME}.tar.gz
