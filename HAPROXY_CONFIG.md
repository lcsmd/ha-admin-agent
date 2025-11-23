# HAProxy Configuration for ham.lcs.ai

## Overview

This configuration will route `ham.lcs.ai` (Home Assistant Manager) to the web application running on web1.q.lcs.ai at port 5000.

## HAProxy Configuration

SSH into your HAProxy server (ubu6.q.lcs.ai):

```bash
ssh -p 2222 lawr@10.1.50.100
# Password: apgar-66
```

### Edit HAProxy Configuration

```bash
sudo nano /etc/haproxy/haproxy.cfg
```

### Add Backend Configuration

Find the `backend` section or add this at the end:

```haproxy
#---------------------------------------------------------------------
# Home Assistant Manager (HA Admin Agent)
#---------------------------------------------------------------------
backend ham_backend
    mode http
    balance roundrobin
    option forwardfor
    http-request set-header X-Forwarded-Port %[dst_port]
    http-request add-header X-Forwarded-Proto https if { ssl_fc }
    server web1 10.1.40.17:5000 check
```

### Add Frontend ACL and Use Backend

Find your frontend section (usually named `frontend http-in` or `frontend https-in`) and add:

```haproxy
frontend http-in
    bind *:80
    
    # Existing ACLs...
    acl is_ollama hdr(host) -i ollama.lcs.ai
    
    # Add this new ACL for HAM
    acl is_ham hdr(host) -i ham.lcs.ai
    
    # Existing use_backend rules...
    use_backend ollama_backend if is_ollama
    
    # Add this new rule
    use_backend ham_backend if is_ham
```

### If Using HTTPS/SSL

If you have an HTTPS frontend, also add to that section:

```haproxy
frontend https-in
    bind *:443 ssl crt /path/to/your/cert.pem
    
    # Add HAM ACL
    acl is_ham hdr(host) -i ham.lcs.ai
    
    # Add use_backend
    use_backend ham_backend if is_ham
```

## Complete Example Configuration

Here's a complete example of what your HAProxy config might look like:

```haproxy
global
    log /dev/log local0
    log /dev/log local1 notice
    chroot /var/lib/haproxy
    stats socket /run/haproxy/admin.sock mode 660 level admin
    stats timeout 30s
    user haproxy
    group haproxy
    daemon

defaults
    log     global
    mode    http
    option  httplog
    option  dontlognull
    timeout connect 5000
    timeout client  50000
    timeout server  50000

#---------------------------------------------------------------------
# Frontend Configuration
#---------------------------------------------------------------------
frontend http-in
    bind *:80
    
    # ACLs for domain routing
    acl is_ollama hdr(host) -i ollama.lcs.ai
    acl is_ham hdr(host) -i ham.lcs.ai
    
    # Route to backends
    use_backend ollama_backend if is_ollama
    use_backend ham_backend if is_ham
    
    # Default backend (optional)
    default_backend ham_backend

#---------------------------------------------------------------------
# Backend Configurations
#---------------------------------------------------------------------
backend ollama_backend
    mode http
    server ubuai 10.1.10.20:11434 check

backend ham_backend
    mode http
    balance roundrobin
    option forwardfor
    http-request set-header X-Forwarded-Port %[dst_port]
    server web1 10.1.40.17:5000 check
```

## Apply Configuration

After editing, test and reload HAProxy:

```bash
# Test configuration syntax
sudo haproxy -c -f /etc/haproxy/haproxy.cfg

# If test passes, reload HAProxy
sudo systemctl reload haproxy

# Check status
sudo systemctl status haproxy
```

## DNS Configuration

Make sure your DNS has an A record pointing to HAProxy:

```
ham.lcs.ai    A    10.1.50.100
```

Or if external:
```
ham.lcs.ai    A    <your_public_ip>
```

## Testing

After configuration:

1. **From your Mac:**
   ```bash
   # Test DNS resolution
   nslookup ham.lcs.ai
   
   # Test HTTP access
   curl http://ham.lcs.ai
   
   # Or open in browser
   open http://ham.lcs.ai
   ```

2. **Check HAProxy logs:**
   ```bash
   sudo tail -f /var/log/haproxy.log
   ```

## Firewall Rules

Ensure ports are open on HAProxy server:

```bash
# Allow HTTP
sudo ufw allow 80/tcp

# Allow HTTPS (if using SSL)
sudo ufw allow 443/tcp

# Check status
sudo ufw status
```

## Troubleshooting

### Connection Refused
```bash
# Check if web server is running on web1
ssh lawr@10.1.40.17
ps aux | grep python
netstat -tuln | grep 5000
```

### HAProxy Not Routing
```bash
# Check HAProxy status
sudo systemctl status haproxy

# View logs
sudo journalctl -u haproxy -f

# Test backend directly
curl http://10.1.40.17:5000
```

### DNS Not Resolving
```bash
# Check DNS from HAProxy server
nslookup ham.lcs.ai

# Test with IP directly
curl http://10.1.50.100 -H "Host: ham.lcs.ai"
```

## Security Considerations

### Add Basic Auth (Optional)

```haproxy
backend ham_backend
    mode http
    acl authorized http_auth(users)
    http-request auth realm "HA Manager" if !authorized
    server web1 10.1.40.17:5000 check
```

Create user list:
```bash
sudo nano /etc/haproxy/users
# Add: username:encrypted_password
```

### Rate Limiting (Optional)

```haproxy
frontend http-in
    stick-table type ip size 100k expire 30s store http_req_rate(10s)
    http-request track-sc0 src
    http-request deny if { sc_http_req_rate(0) gt 100 }
```

## Summary

Once configured:

- **Internal Access**: http://10.1.40.17:5000
- **External Access**: http://ham.lcs.ai
- **Backend Server**: web1.q.lcs.ai (10.1.40.17:5000)
- **Proxy Server**: ubu6.q.lcs.ai (10.1.50.100)

The HA Admin Agent will be accessible via the friendly domain `ham.lcs.ai` from anywhere!
