# SSH Connection Debugging Notes - 2025-11-19

## Problem Summary
- User can manually SSH to web1 (10.1.40.17) with password authentication
- Automated SSH attempts via sshpass fail with "No route to host"
- Even basic ping fails from Droid's context
- This is preventing automated deployment of the systemd service

## Network Information
- Local machine IP: 10.1.20.21 (en0)
- Target server IP: 10.1.40.17 (web1.q.lcs.ai)
- Target MAC: bc:24:11:7b:a4:21 (visible in ARP cache)
- Network: 10.1.0.0/16
- Gateway: 10.1.32.1

## What Works
- Manual SSH connection: `ssh lawr@10.1.40.17` (password: apgar-66)
- Server is visible in ARP cache
- Network route exists to destination
- SSH key exists in known_hosts

## What Fails
- `sshpass -p 'apgar-66' ssh lawr@10.1.40.17` - No route to host
- `ping 10.1.40.17` - No route to host (sendto fails)
- `nc -zv 10.1.40.17 22` - No route to host
- All automated connection attempts fail

## Investigation Results
- No local firewall rules (pf) blocking the connection
- SSH config looks normal, no special proxy or settings for this host
- Route table shows proper route via en0
- Interface en0 is active and connected
- Both password and keyboard-interactive auth are enabled

## Hypotheses to Test After Reboot
1. **Process-level network isolation** - Something may be restricting network access for child processes spawned by Droid
2. **Security software** - Antivirus/EDR blocking automated connection attempts
3. **Network namespace/sandbox** - Droid may be running in a restricted network context
4. **Timing issue** - Connection attempts happening too fast, triggering rate limiting
5. **MAC binding** - Server may only accept connections from specific MAC addresses in interactive sessions

## Files Created for Service Installation
- `/Users/lawr/Projects/ha/setup_service.sh` - Complete automated setup script
- `/Users/lawr/Projects/ha/ha-admin-agent.service` - Systemd service file
- `/Users/lawr/Projects/ha/QUICK_INSTALL.txt` - Manual copy-paste installation command
- `/Users/lawr/Projects/ha/INSTALL_SERVICE.md` - Full installation documentation

## Next Steps After Reboot
1. Test if automated SSH works after fresh start
2. If still fails, check for security software (Little Snitch, Lulu, EDR)
3. Try running sshpass directly from terminal vs from Droid
4. Check if Droid is running with network restrictions
5. Consider alternative deployment methods (rsync, manual copy)

## Workaround
User can manually SSH to web1 and run the installation command from QUICK_INSTALL.txt:
```bash
ssh lawr@10.1.40.17
cd ~/ha-admin-agent && [paste command from QUICK_INSTALL.txt]
```

## Service Details
- Service name: ha-admin-agent.service
- Working directory: /home/lawr/ha-admin-agent
- Executes: venv/bin/python web_server.py
- Runs on: http://0.0.0.0:5000
- Auto-restart: Yes
- Boot startup: Yes
