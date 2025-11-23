# Lutron Switch Automation Setup Guide
Created by Lawrence C. Sullivan, M.D. (c) 2025

## Overview

The HA Admin Agent can now directly modify your `automations.yaml` file to set up Lutron switch automations. This guide shows you how to use natural language to create automations where your Lutron switch controls a specific set of lights.

## New YAML Tools Available

The app now has these tools for editing automations.yaml:
- `get_automation_yaml` - Read the current automations
- `add_automation_to_yaml` - Add new automations
- `update_automation_yaml` - Modify existing automations
- `delete_automation_yaml` - Remove automations

## Complete Setup Process

### Step 1: Find Your Lutron Switch Entity

**Ask the app:**
```
"Show me my automations.yaml file"
```

or

```
"Search for entities with 'lutron' or 'pico' in the name"
```

**What you're looking for:**
- For Pico Remotes: `sensor.pico_[location]_action` or `event.pico_[location]`
- For Caseta switches: `sensor.caseta_[location]_action`
- The entity reports button presses like: `on`, `off`, `raise`, `lower`, `stop`

### Step 2: Identify Your Target Lights

**Ask the app:**
```
"What lights are in the living room?"
```

**Note down the entity IDs**, for example:
- `light.living_room_ceiling`
- `light.living_room_lamp_1`
- `light.living_room_lamp_2`

### Step 3: Create the On/Off Automations

**Example request to the app:**

```
"Add an automation to automations.yaml:
- Name: Lutron Living Room On
- Trigger: When sensor.pico_living_room_action becomes 'on'
- Action: Turn on light.living_room_ceiling, light.living_room_lamp_1, and light.living_room_lamp_2 with 2 second transition"
```

**The app will create YAML like:**
```yaml
- id: '1234567890'
  alias: Lutron Living Room On
  trigger:
    - platform: state
      entity_id: sensor.pico_living_room_action
      to: 'on'
  action:
    - service: light.turn_on
      target:
        entity_id:
          - light.living_room_ceiling
          - light.living_room_lamp_1
          - light.living_room_lamp_2
      data:
        transition: 2
  mode: single
```

**Then create the OFF automation:**

```
"Add an automation to automations.yaml:
- Name: Lutron Living Room Off
- Trigger: When sensor.pico_living_room_action becomes 'off'
- Action: Turn off light.living_room_ceiling, light.living_room_lamp_1, and light.living_room_lamp_2 with 2 second transition"
```

### Step 4: Add Dimming Automations

**For Dim Up (Raise button):**

```
"Add automation to YAML:
- Name: Lutron Living Room Dim Up
- Trigger: When sensor.pico_living_room_action becomes 'raise'
- Action: Increase brightness of living room lights by 25%"
```

**The app will create:**
```yaml
- id: '1234567891'
  alias: Lutron Living Room Dim Up
  trigger:
    - platform: state
      entity_id: sensor.pico_living_room_action
      to: 'raise'
  action:
    - service: light.turn_on
      target:
        entity_id:
          - light.living_room_ceiling
          - light.living_room_lamp_1
          - light.living_room_lamp_2
      data:
        brightness_step_pct: 25
        transition: 2
  mode: single
```

**For Dim Down (Lower button):**

```
"Add automation to YAML:
- Name: Lutron Living Room Dim Down
- Trigger: When sensor.pico_living_room_action becomes 'lower'
- Action: Decrease brightness of living room lights by 25%"
```

### Step 5: Verify and Test

**Check your automations:**
```
"Show me my automations.yaml file"
```

**Test the automations:**
1. Press buttons on your physical Lutron switch
2. Watch the lights respond with smooth 2-second transitions
3. On/off should work immediately
4. Dim up/down should adjust brightness smoothly

## Advanced Options

### Use Event Triggers (for faster response)

If your Lutron switch fires events instead of state changes:

```
"Add automation:
- Name: Lutron Quick On
- Trigger: Event 'lutron_caseta_button_event' with device_id 'pico_living_room' and button 'on'
- Action: Turn on living room lights"
```

### Add Conditions

```
"Add automation with condition:
- Name: Lutron Night Mode
- Trigger: Pico on button
- Condition: Only between sunset and sunrise
- Action: Turn on living room lights to 30% brightness"
```

### Group Multiple Actions

```
"Add automation:
- Name: Lutron Good Morning
- Trigger: Pico on button pressed
- Action: 
  1. Turn on living room lights
  2. Set thermostat to 72 degrees
  3. Open living room blinds"
```

## Common Lutron Button Values

### Pico 5-Button Remote
- `on` - Top button (power on)
- `off` - Bottom button (power off)
- `raise` - Up arrow (dim up)
- `lower` - Down arrow (dim down)
- `stop` - Middle button (favorite/stop)

### Caseta Dimmer
- `on` - On button
- `off` - Off button
- `raise` - Hold up arrow
- `lower` - Hold down arrow
- `release` - Release dimmer button

### Pico 2-Button
- `on` - On button
- `off` - Off button

## Troubleshooting

**Problem: Automation not triggering**
- Ask: "Show me the state history of sensor.pico_living_room_action"
- Verify the entity_id is correct
- Check that the button value matches exactly ('on' vs 'ON')

**Problem: Wrong lights being controlled**
- Ask: "Show me automation ID 1234567890" (from your YAML)
- Ask: "Update automation 1234567890 to use different entity_ids"

**Problem: Want to change timing**
- Ask: "Update automation to use 5 second transition instead of 2"

**Problem: Want to delete and start over**
- Ask: "Delete automation ID 1234567890 from automations.yaml"
- Then create new one

## Example Complete Setup Request

You can ask for everything at once:

```
"Create a complete Lutron automation setup:
- Switch: sensor.pico_office_action
- Lights: light.office_ceiling, light.office_desk_lamp
- Create 4 automations:
  1. On button turns lights on
  2. Off button turns lights off
  3. Raise button increases brightness by 20%
  4. Lower button decreases brightness by 20%
- All transitions should be 2 seconds
- Add these to automations.yaml"
```

The app will create all 4 automations, save them to the YAML file, and reload Home Assistant automatically.

## Benefits of YAML Editing

1. **Persistent** - Changes are written directly to automations.yaml
2. **Version Control** - YAML file can be backed up, versioned in git
3. **Home Assistant Native** - Uses HA's automation engine, not scripts
4. **Fast** - No UI clicking, just natural language
5. **Complete Control** - Access all HA automation features
6. **Automatic Reload** - HA reloads automations after each change

## Next Steps

Once your automations are working:
1. Ask the app to show you the YAML
2. Learn the syntax for future manual edits
3. Create similar automations for other rooms
4. Add conditions for time-of-day behaviors
5. Integrate with other devices (climate, blinds, etc.)

Happy automating! 🎉
