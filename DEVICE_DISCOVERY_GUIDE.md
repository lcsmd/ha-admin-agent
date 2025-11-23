# Device Discovery by Button Press - User Guide
Created by Lawrence C. Sullivan, M.D. (c) 2025

## Overview

The HA Admin Agent now has a "discovery mode" feature that identifies unknown devices/switches by monitoring for state changes when you press a button. This is perfect for finding the entity ID of Lutron switches, Pico remotes, or any other device where you don't know the entity name.

## How It Works

1. The app captures the current state of all entities
2. You press the button on your physical switch
3. The app waits for a specified duration (default: 15 seconds)
4. The app compares states and shows what changed
5. You can then give the discovered device a friendly name

## Usage Instructions

### Basic Discovery

**Go to https://ham.lcs.ai and ask:**

```
"I want to identify a switch by pressing its button"
```

or

```
"Start discovery mode - I'm going to press a button"
```

**The app will:**
1. Tell you monitoring has started
2. Ask you to press the button NOW
3. Wait 15 seconds
4. Show you what entity changed

**Example Response:**
```
Monitoring 965 entities for 15 seconds. Press the button NOW!

[After 15 seconds]

Found 1 entity change:
- entity_id: sensor.pico_12a3b4_action
- friendly_name: ""
- old_state: ""
- new_state: "on"
- domain: sensor

This is likely your device: sensor.pico_12a3b4_action
```

### With Filtering

If you have many entities and want to narrow the search:

```
"Start discovery mode for sensor entities"
```

or

```
"Monitor for button press - only watch lutron entities"
```

or

```
"Discover device by button press - filter to pico entities"
```

**The app will only watch entities matching your filter.**

### Longer Monitoring Period

If you need more time to physically reach the switch:

```
"Start discovery mode for 30 seconds"
```

or

```
"Monitor for button changes - give me 45 seconds"
```

### Naming the Discovered Device

Once you've identified the entity ID, give it a friendly name:

```
"Rename sensor.pico_12a3b4_action to 'Living Room Pico Switch'"
```

or

```
"Set friendly name of sensor.pico_12a3b4_action to 'Office Light Switch'"
```

**The new name will:**
- Appear in Home Assistant UI
- Be usable in automations
- Make future automation setup easier

## Complete Workflow Example

Here's a full conversation to discover and set up a Lutron switch:

```
You: "I want to identify my Lutron switch by pressing its button"

App: "Starting discovery mode. Monitoring for 15 seconds. Press the button NOW!"

[You press the button on your Lutron switch]

[15 seconds pass]

App: "Found 1 entity change:
- entity_id: sensor.pico_ab12cd_action  
- old_state: ''
- new_state: 'on'

This is likely your device: sensor.pico_ab12cd_action"

You: "Rename sensor.pico_ab12cd_action to 'Kitchen Pico Switch'"

App: "Successfully renamed sensor.pico_ab12cd_action to 'Kitchen Pico Switch'"

You: "Now create automations where that switch controls light.kitchen_ceiling and light.kitchen_pendant"

App: [Creates on/off/dim automations]
```

## Advanced Usage

### Discover Multiple Devices

You can run discovery mode multiple times for different switches:

```
You: "Start discovery for sensor entities - I'll press the living room switch"
[Press living room switch]
App: "Found sensor.pico_living_room_action"

You: "Start discovery again - now pressing bedroom switch"
[Press bedroom switch]
App: "Found sensor.pico_bedroom_action"

You: "Rename sensor.pico_living_room_action to 'Living Room Switch' and sensor.pico_bedroom_action to 'Bedroom Switch'"
```

### Troubleshooting

**No changes detected?**
```
You: "Start discovery for 30 seconds"
[Press button multiple times during the 30 seconds]
```

**Too many changes detected?**
```
You: "Start discovery for lutron entities only"
[Narrows the search]
```

**Wrong entity detected?**
```
You: "Show me all sensor entities with 'pico' in the name"
[Browse the list manually]
```

## What Entities Can Be Discovered

This works for any entity that changes state when activated:
- ✅ Lutron Pico remotes (sensor or event)
- ✅ Lutron Caseta switches (sensor)
- ✅ Zigbee buttons
- ✅ Z-Wave switches
- ✅ Physical switches
- ✅ Motion sensors
- ✅ Door/window sensors
- ✅ Any device that reports state changes

## Technical Details

**How the monitoring works:**
1. Captures all entity states at T=0
2. Waits for specified duration
3. Captures all entity states at T=duration
4. Compares states and reports differences

**What counts as a "change":**
- State value changed (e.g., "off" → "on")
- last_changed timestamp updated
- last_updated timestamp updated

**Filtering:**
- Filters are applied to entity_id
- Case-insensitive matching
- Partial matches work (e.g., "pico" matches "sensor.pico_living_room_action")

**Friendly name updates:**
- Uses Home Assistant entity registry
- Name persists across restarts
- Visible in all Home Assistant UIs
- Can be changed anytime

## Tips for Best Results

1. **Start monitoring BEFORE pressing the button** - The app captures initial states first
2. **Press button during the monitoring window** - Default is 15 seconds
3. **Use filters for large systems** - If you have 1000+ entities, filter by domain or keyword
4. **Press button clearly** - Single firm press is better than multiple taps
5. **Give descriptive names** - "Kitchen Pico Switch" is better than "Switch 1"
6. **Document your setup** - Ask the app to "show my renamed switches" to keep track

## Integration with Automation Setup

Once discovered and named, use the friendly setup:

```
You: "Create automation where Kitchen Pico Switch controls light.kitchen_ceiling"
```

The app knows that "Kitchen Pico Switch" refers to `sensor.pico_ab12cd_action` and will create the proper YAML.

## Comparison with Manual Discovery

**Old way:**
1. Go to Home Assistant → Developer Tools → States
2. Search through hundreds/thousands of entities
3. Guess which one might be your switch
4. Try creating test automations
5. Delete failed attempts
6. Repeat until you find the right one

**New way:**
1. Ask app to start discovery
2. Press button
3. App tells you the entity ID
4. Give it a name
5. Done!

**Time saved: 10-30 minutes per device** ⏱️

## Future Enhancements

Potential improvements being considered:
- Real-time monitoring with instant feedback
- WebSocket streaming for live updates
- Auto-suggestion of device names based on location
- Batch discovery for multiple devices
- History playback to find previously pressed buttons

---

**Ready to discover your devices?** Go to https://ham.lcs.ai and say:

```
"I want to identify a switch by pressing its button"
```

🔍 Happy discovering!
