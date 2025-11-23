#!/bin/bash

# Quick HAProxy Configuration Script for ham.lcs.ai
# Run this on the HAProxy server (ubu6.q.lcs.ai)

echo "=========================================="
echo "HAProxy Configuration for ham.lcs.ai"
echo "=========================================="
echo ""

# Check if running on HAProxy server
if [ ! -f /etc/haproxy/haproxy.cfg ]; then
    echo "Error: HAProxy config not found. Are you on the HAProxy server?"
    echo "Run this script on ubu6.q.lcs.ai (10.1.50.100)"
    exit 1
fi

# Backup existing config
echo "Creating backup of haproxy.cfg..."
sudo cp /etc/haproxy/haproxy.cfg /etc/haproxy/haproxy.cfg.backup.$(date +%Y%m%d_%H%M%S)
echo "✓ Backup created"
echo ""

# Check if ham_backend already exists
if grep -q "ham_backend" /etc/haproxy/haproxy.cfg; then
    echo "⚠️  ham_backend already exists in config!"
    echo "Skipping configuration addition."
    exit 0
fi

# Add backend configuration
echo "Adding ham_backend configuration..."
sudo tee -a /etc/haproxy/haproxy.cfg > /dev/null << 'EOF'

#---------------------------------------------------------------------
# Home Assistant Manager (HA Admin Agent)
#---------------------------------------------------------------------
backend ham_backend
    mode http
    balance roundrobin
    option forwardfor
    http-request set-header X-Forwarded-Port %[dst_port]
    server web1 10.1.40.17:5000 check
EOF

echo "✓ Backend configuration added"
echo ""

# Instructions for frontend configuration
echo "=========================================="
echo "MANUAL STEP REQUIRED"
echo "=========================================="
echo ""
echo "You need to manually add the ACL and routing to your frontend section:"
echo ""
echo "1. Edit the config:"
echo "   sudo nano /etc/haproxy/haproxy.cfg"
echo ""
echo "2. Find your 'frontend http-in' section and add:"
echo ""
echo "   acl is_ham hdr(host) -i ham.lcs.ai"
echo "   use_backend ham_backend if is_ham"
echo ""
echo "3. Save and exit (Ctrl+X, Y, Enter)"
echo ""
echo "4. Test the configuration:"
echo "   sudo haproxy -c -f /etc/haproxy/haproxy.cfg"
echo ""
echo "5. If test passes, reload HAProxy:"
echo "   sudo systemctl reload haproxy"
echo ""
echo "=========================================="
echo ""
echo "After configuration, access your app at:"
echo "  http://ham.lcs.ai"
echo ""
echo "See HAPROXY_CONFIG.md for detailed instructions."
