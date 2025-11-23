# Zigbee Controller Setup Guide
Created by Lawrence C. Sullivan, M.D. (c) 2025

## What Was Done

✅ **Zigbee USB Controller Identified**
- Device: Silicon Labs CP210x UART Bridge (ID: 10c4:ea60)
- Location: Bus 003 Device 012 on Proxmox host
- Common device: Sonoff Zigbee 3.0 USB Dongle Plus or similar

✅ **USB Passthrough Configured**
- Proxmox VM: 7000 (has1)
- Configuration: `usb0: host=10c4:ea60`
- The USB device is now passed through to your Home Assistant VM

## Next Steps: Configure Zigbee in Home Assistant

### Step 1: Install Zigbee Integration

1. **Open Home Assistant**
   - Go to: http://10.1.100.10:8123
   - Or: https://ham.lcs.ai (via HAProxy)

2. **Navigate to Settings**
   - Click "Settings" in the sidebar
   - Click "Devices & Services"

3. **Add Integration**
   - Click "+ ADD INTEGRATION" (bottom right)
   - Search for: **"Zigbee Home Automation"** (ZHA)
   - Click on it

### Step 2: Configure the USB Device

4. **Select Serial Device**
   - The wizard will auto-detect available serial ports
   - You should see something like:
     - `/dev/ttyUSB0` or
     - `/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_xxxxx`
   - Select the device

5. **Radio Type**
   - If asked, select: **"EZSP"** (for Silicon Labs/Sonoff devices)
   - Or let it auto-detect

6. **Port Settings** (usually defaults are fine)
   - Baudrate: 115200
   - Flow control: Hardware

7. **Create Network**
   - Click "Submit"
   - HA will initialize the Zigbee coordinator
   - This takes 30-60 seconds

### Step 3: Verify Setup

8. **Check Zigbee Integration**
   - You should now see "Zigbee Home Automation" in Devices & Services
   - Status should show "Connected" or "Running"
   - Should show coordinator device

9. **Test Discovery**
   - Click on the ZHA integration
   - Click "ADD DEVICE" or "Configure"
   - Click "Add device via this device"
   - The coordinator will enter pairing mode (60 seconds)

## Alternative: Zigbee2MQTT

If you prefer Zigbee2MQTT instead of ZHA:

### Install Zigbee2MQTT Add-on

1. **Go to Add-on Store**
   - Settings → Add-ons → Add-on Store
   - Search for: "Zigbee2MQTT"
   - Click "Install"

2. **Configure Zigbee2MQTT**
   - Go to Configuration tab
   - Edit the serial port:
   ```yaml
   serial:
     port: /dev/ttyUSB0
     adapter: ezsp
   ```

3. **Start the Add-on**
   - Click "Start"
   - Enable "Start on boot"
   - Enable "Watchdog"

4. **Access Web UI**
   - Click "Open Web UI"
   - Or go to: http://10.1.100.10:8099

## Device Path Details

Your Zigbee controller should appear as:
- **Generic**: `/dev/ttyUSB0`
- **By-ID**: `/dev/serial/by-id/usb-Silicon_Labs_CP2102N_USB_to_UART_Bridge_Controller_[serial]`

Use the by-id path for more stable configuration (survives reboots if you add more USB devices).

## Pairing Zigbee Devices

Once Zigbee integration is running:

### Using ZHA:
1. Go to Settings → Devices & Services → Zigbee Home Automation
2. Click "ADD DEVICE"
3. Put your Zigbee device in pairing mode (usually hold button for 5-10 seconds)
4. Device appears in HA automatically
5. Give it a name and assign to area

### Using Zigbee2MQTT:
1. Open Zigbee2MQTT Web UI
2. Click "Permit join" (top right)
3. Put Zigbee device in pairing mode
4. Device appears in the UI
5. Name it and it auto-syncs to Home Assistant

## Supported Devices

Your Silicon Labs coordinator supports:
- ✅ Zigbee 3.0 devices
- ✅ Lights (Philips Hue, IKEA, Sengled, etc.)
- ✅ Switches and buttons (Aqara, Sonoff, etc.)
- ✅ Sensors (temperature, motion, door/window)
- ✅ Smart plugs
- ✅ Thermostats
- ✅ Most Zigbee certified devices

## Troubleshooting

### Device Not Detected in HA

**Check if device is visible:**
```bash
ssh root@10.1.100.10
ls -la /dev/ttyUSB*
ls -la /dev/serial/by-id/
```

If you get permission denied with SSH, the device is still passed through correctly - Home Assistant OS just has restricted SSH access.

**Verify in Proxmox:**
```bash
ssh root@10.1.33.1
qm config 7000 | grep usb
# Should show: usb0: host=10c4:ea60
```

### Device Path Changed

If you add more USB devices and path changes from `/dev/ttyUSB0` to `/dev/ttyUSB1`:

1. Go to Settings → Devices & Services → ZHA
2. Click "Configure"
3. Update the serial port path
4. Restart integration

Or use the `/dev/serial/by-id/` path which doesn't change.

### Integration Won't Start

- **Restart Home Assistant**: Settings → System → Restart
- **Re-pass the USB**: In Proxmox, remove and re-add USB device
- **Check USB Controller**: Make sure it's plugged in firmly on Proxmox host

### Want to Reset Everything

To start fresh:
1. Remove ZHA integration from Home Assistant
2. Unplug USB controller from Proxmox host
3. Wait 10 seconds
4. Plug it back in
5. Reconfigure as described above

## Performance Tips

1. **Place coordinator centrally** - USB extension cable can help
2. **Avoid USB 3.0 interference** - USB 2.0 ports work better for Zigbee
3. **Router devices** - Powered Zigbee devices (plugs, lights) act as mesh routers
4. **Network size** - Can handle 100+ devices with good routers

## Next Steps After Setup

Once Zigbee is working:

1. **Pair your devices** - Lights, sensors, switches
2. **Use the naming wizard** - Go to https://ham.lcs.ai and say:
   ```
   "Help me name my lights"
   ```
3. **Create automations** - Use natural language:
   ```
   "Create automation where living room Pico switch controls living room lights"
   ```

## Configuration Details

**Proxmox Host**: 10.1.33.1
**Home Assistant VM**: 7000 (has1) at 10.1.100.10
**USB Device**: 10c4:ea60 (Silicon Labs CP210x)
**Passthrough**: Configured as `usb0: host=10c4:ea60`

## Current Status

- ✅ USB controller identified on Proxmox
- ✅ Passthrough configured to VM 7000
- ⏸️ Zigbee integration setup needed (manual step in HA UI)
- ⏸️ Device pairing (after integration setup)

**Ready to configure! Go to http://10.1.100.10:8123 and follow Step 1 above.** 🎉
