# Zigbee Setup - Step-by-Step Walkthrough
Created by Lawrence C. Sullivan, M.D. (c) 2025

## Prerequisites ✅
- ✅ Zigbee USB controller plugged into Proxmox server
- ✅ USB passthrough configured to Home Assistant VM (completed)
- ✅ Device available as `/dev/ttyUSB0` in VM

## Step-by-Step Instructions

### Step 1: Open Home Assistant
1. Open your web browser
2. Navigate to: **http://10.1.100.10:8123**
3. You should see the Home Assistant login screen or dashboard

**What you see:**
- Home Assistant interface with sidebar on the left
- Dashboard with your existing devices/entities

---

### Step 2: Navigate to Settings
1. Look at the **left sidebar**
2. Scroll down if needed
3. Click on **"Settings"** (gear icon ⚙️)

**What you see:**
- Settings menu opens
- Multiple options like "System", "Devices & Services", etc.

---

### Step 3: Open Devices & Services
1. In the Settings menu, find **"Devices & Services"**
2. Click on **"Devices & Services"**

**What you see:**
- A page titled "Devices & Services"
- Tabs at the top: "Integrations", "Devices", "Entities", "Labels", "Areas"
- You're on the "Integrations" tab by default
- List of your current integrations (if any)

---

### Step 4: Add Integration
1. Look at the **bottom-right corner** of the screen
2. You'll see a blue button: **"+ ADD INTEGRATION"**
3. Click the **"+ ADD INTEGRATION"** button

**What you see:**
- A search dialog/modal pops up
- Title: "Set up a new integration"
- Search box at the top
- List of available integrations below

---

### Step 5: Search for Zigbee
1. Click in the **search box** at the top
2. Type: **zigbee** (or just **zha**)
3. Wait for results to filter

**What you see:**
- List filters as you type
- You should see: **"Zigbee Home Automation"**
- It has a Zigbee logo/icon next to it

---

### Step 6: Select Zigbee Home Automation
1. Click on **"Zigbee Home Automation"** from the list

**What you see:**
- A new configuration screen appears
- Title: "Select the serial device"
- A dropdown or list showing available serial ports

**Important:** If you see a message like "Already configured" or "This integration is already set up", that means ZHA is already installed. Skip to Step 10 to check if it's working.

---

### Step 7: Select Serial Device
1. You should see a **dropdown menu** or **radio button list** with serial ports
2. Look for one of these options:
   - `/dev/ttyUSB0`
   - `/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_[some_numbers]`
   - Something with "Silicon Labs" or "CP210x" in the name

3. **Select the device** (usually `/dev/ttyUSB0` is at the top)

**What you see:**
- The serial port is now highlighted/selected
- A "Submit" button appears or becomes active

**Troubleshooting:**
- **If you don't see any devices**: The USB might not be detected yet
  - Click "Cancel"
  - Restart Home Assistant: Settings → System → Restart
  - Wait 2-3 minutes for restart
  - Try again from Step 2

---

### Step 8: Submit Device Selection
1. Click the **"Submit"** button

**What you see:**
- A loading spinner or progress indicator
- Message: "Setting up Zigbee Home Automation"
- This takes 10-30 seconds

---

### Step 9: Radio Type Configuration (if prompted)
**Note:** You might not see this step - ZHA often auto-detects. If you do see it:

1. A screen asks: "Select your radio type"
2. Options might include:
   - EZSP (Silicon Labs)
   - ZNP (Texas Instruments)
   - deCONZ (ConBee/RaspBee)
   - Others

3. Select **"EZSP"** (this matches your Silicon Labs CP210x device)
4. Click **"Submit"**

**What you see:**
- Another loading screen
- "Initializing Zigbee coordinator..."
- This takes 20-60 seconds

---

### Step 10: Success!
**What you see:**
- Success message: "Zigbee Home Automation has been successfully configured"
- Or you're automatically taken back to "Devices & Services" page
- You now see **"Zigbee Home Automation"** in your list of integrations
- It shows status: "1 device" (the coordinator itself)

**Confirmation:**
- Click on **"Zigbee Home Automation"** to see details
- You should see the coordinator device listed
- Status should show as "Available" or similar

---

## Step 11: Test Device Discovery (Optional)

To make sure it's working:

1. Stay on the Zigbee Home Automation integration page
2. Click **"ADD DEVICE"** or **"Configure"**
3. Click **"Add device via this device"**
4. The coordinator enters pairing mode for 60 seconds
5. Put a Zigbee device (light, sensor, etc.) in pairing mode
6. It should discover and appear automatically

**To pair most Zigbee devices:**
- Hold the button/switch for 5-10 seconds until it blinks
- Or follow device-specific pairing instructions

---

## Verification Checklist

After setup, verify these:

✅ **Integration Shows in List**
- Settings → Devices & Services
- "Zigbee Home Automation" appears
- Shows "X devices" (at minimum 1 - the coordinator)

✅ **Coordinator Device Exists**
- Click on the integration
- You see a device (usually named after the USB device)
- Status is "Available" or "Online"

✅ **Can Add Devices**
- "ADD DEVICE" button is clickable
- Clicking it shows "Permit join" or similar

---

## Common Issues & Solutions

### Issue 1: No Serial Devices Show Up

**Solution:**
1. Go to: Settings → System → Restart
2. Wait 3 minutes for full restart
3. Try adding integration again
4. If still nothing, the USB passthrough might need adjustment

**Check via terminal:**
```bash
ssh root@10.1.33.1
qm config 7000 | grep usb
# Should show: usb0: host=10c4:ea60
```

### Issue 2: "Already Configured" Message

**Solution:**
- ZHA is already set up!
- Go to: Settings → Devices & Services
- Find "Zigbee Home Automation"
- Click on it to see if it's working

### Issue 3: Configuration Fails

**Error:** "Failed to initialize"

**Solution:**
1. Remove the integration:
   - Settings → Devices & Services → Zigbee Home Automation
   - Click three dots (⋮) → Delete
   - Confirm deletion
2. Restart Home Assistant
3. Try setup again

### Issue 4: Wrong Radio Type Selected

**Error:** "Unable to connect" or "Radio initialization failed"

**Solution:**
- Delete integration and try again
- Select **EZSP** when asked for radio type
- Silicon Labs CP210x = EZSP

---

## After Successful Setup

### Add Your First Zigbee Device

1. Have a Zigbee device ready (light, sensor, plug, etc.)
2. Go to: Settings → Devices & Services → Zigbee Home Automation
3. Click: **"ADD DEVICE"**
4. Put your Zigbee device in pairing mode
5. Wait for discovery (usually 10-30 seconds)
6. Give it a name and assign to an area

### Use the App for Naming

Once you have devices paired, use **https://ham.lcs.ai**:

```
"Help me name my lights"
```

The wizard will blink each light and let you name them interactively!

### Create Automations

Also via the app:

```
"Create automation where living room switch controls living room lights"
```

---

## Quick Reference

**Home Assistant URL:** http://10.1.100.10:8123

**Navigation Path:**
Settings → Devices & Services → + ADD INTEGRATION → Zigbee Home Automation → Select /dev/ttyUSB0 → Submit

**Expected Time:** 2-3 minutes total

**Device Type:** Silicon Labs CP210x (EZSP protocol)

---

## Need Help?

If you get stuck at any step:

1. **Take a screenshot** of what you see
2. **Note the exact error message** if any
3. Use the app at **https://ham.lcs.ai** and describe the issue
4. Or check Home Assistant logs:
   - Settings → System → Logs
   - Look for errors related to "zha" or "zigbee"

---

**Ready to start? Go to http://10.1.100.10:8123 and begin with Step 2!** 🎯
