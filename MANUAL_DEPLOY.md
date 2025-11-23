# Manual Deployment to web1.q.lcs.ai

Since the automated script is having SSH issues, here's a simple manual approach:

## Step 1: Create the Package

```bash
cd ~/Projects/ha
tar -czf ~/ha-admin-agent.tar.gz \
    --exclude='venv' \
    --exclude='.DS_Store' \
    --exclude='.factory' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    .
```

## Step 2: Copy to Server

Try one of these methods:

### Method A: Direct SCP
```bash
scp ~/ha-admin-agent.tar.gz lawr@10.1.40.17:/tmp/
# Password: apgar-66
```

### Method B: If SSH key needed
```bash
# First check if you can SSH
ssh lawr@10.1.40.17
# Password: apgar-66

# If that works, exit and try SCP again
```

### Method C: Use rsync (alternative)
```bash
rsync -avz --exclude='venv' --exclude='.DS_Store' --exclude='.factory' \
    ~/Projects/ha/ lawr@10.1.40.17:~/ha-admin-agent/
```

## Step 3: Setup on Server

```bash
# SSH into the server
ssh lawr@10.1.40.17
# Password: apgar-66

# Create directory and extract
mkdir -p ~/ha-admin-agent
cd ~/ha-admin-agent
tar -xzf /tmp/ha-admin-agent.tar.gz
rm /tmp/ha-admin-agent.tar.gz

# Setup Python environment
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Verify .env is correct
cat .env | grep HA_TOKEN
# Should show your token

# Test the connection
python test_connection.py
```

## Step 4: Run the Server

```bash
cd ~/ha-admin-agent
source venv/bin/activate
python web_server.py
```

Access at: **http://10.1.40.17:5000**

## Alternative: Run in Screen Session

To keep it running after you disconnect:

```bash
ssh lawr@10.1.40.17

# Start a screen session
screen -S ha-admin

# Navigate and run
cd ~/ha-admin-agent
source venv/bin/activate
python web_server.py

# Detach with: Ctrl+A then D
# Reattach with: screen -r ha-admin
```

## Troubleshooting SSH

If you're having SSH connection issues:

```bash
# Test basic connectivity
ping 10.1.40.17

# Test SSH with verbose output
ssh -v lawr@10.1.40.17

# Check if SSH keys need to be added
ssh-add -l
```

If SSH keeps closing, you might need to:
1. Check if password authentication is enabled on web1
2. Verify the user 'lawr' exists on web1
3. Check SSH server logs on web1: `sudo tail -f /var/log/auth.log`
