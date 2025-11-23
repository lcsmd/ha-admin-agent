# Light Identification & Naming Wizard - User Guide
Created by Lawrence C. Sullivan, M.D. (c) 2025

## Overview

The Light Naming Wizard is an interactive feature that cycles through your lights, blinks each one to identify it, suggests a name, and lets you name them one by one. It learns from your naming choices and applies consistent patterns to subsequent suggestions.

## How It Works

1. **Start the wizard** - Select which lights to identify (by room, area, or all lights)
2. **Light blinks** - The current light blinks 3 times (on/off/on/off/on/off)
3. **Get suggestion** - App suggests a friendly name based on the entity ID
4. **You decide** - Accept the suggestion, modify it, or skip
5. **Pattern learning** - App detects your naming pattern (e.g., "Living Room X") and applies it to remaining lights
6. **Repeat** - Moves to next light automatically
7. **Complete** - Shows summary of lights named

## Starting the Wizard

### Identify All Lights in a Room

**Go to https://ham.lcs.ai and ask:**

```
"I want to name my living room lights"
```

or

```
"Help me identify and name my bedroom lights"
```

or

```
"Start light naming wizard for kitchen"
```

**The app will:**
- Search for lights matching "living room" (with synonyms)
- Find all related lights
- Start blinking the first one
- Suggest a name

### Identify Specific Lights

```
"Name these lights: light.lamp_1, light.lamp_2, light.ceiling_fan"
```

### Identify All Lights

```
"I want to name all my lights"
```

or

```
"Help me identify every light in my house"
```

## During the Wizard

### Example Wizard Session

```
You: "Help me name my living room lights"

App: "🔦 Light naming wizard started! Found 5 lights to identify.
     Light 1/5 is now blinking.
     Current name: 'living_room_lamp_1'
     Suggested name: 'Living Room Lamp 1'
     What would you like to name this light?"

You: "Living Room Floor Lamp"

App: "✓ Named as 'Living Room Floor Lamp'. Moving to light 2/5.
     This light is now blinking.
     Suggested name: 'Living Room Lamp 2'
     What would you like to name it?"

You: "Living Room Table Lamp"

App: "✓ Named as 'Living Room Table Lamp'. Moving to light 3/5.
     This light is now blinking.
     Suggested name: 'Living Room Ceiling Fan'
     What would you like to name it?"

You: "Living Room Ceiling Light"

App: "✓ Named as 'Living Room Ceiling Light'. Moving to light 4/5.
     This light is now blinking.
     Suggested name: 'Living Room Lamp 3'
     What would you like to name it?"

You: "Living Room Corner Lamp"

App: "✓ Named as 'Living Room Corner Lamp'. Moving to light 5/5.
     This light is now blinking.
     Suggested name: 'Living Room Tv'
     What would you like to name it?"

You: "Living Room TV Backlight"

App: "✅ Wizard complete! Named 5 out of 5 lights."
```

## Smart Name Suggestions

### How Pattern Learning Works

The wizard analyzes your naming choices and applies patterns:

**Example 1: Location Prefix**
- You name first light: "Living Room Floor Lamp"
- App detects pattern: prefix = "Living Room"
- Next suggestions automatically include "Living Room":
  - `light.lamp_2` → "Living Room Lamp 2"
  - `light.ceiling` → "Living Room Ceiling"

**Example 2: Descriptive Names**
- You name first light: "Bedroom Main Light"
- You name second light: "Bedroom Reading Light"
- App detects: prefix = "Bedroom", suffix includes descriptive word + "Light"
- Next suggestions follow pattern:
  - `light.lamp_1` → "Bedroom Lamp 1 Light"

**Example 3: Simple Names**
- You name first light: "Kitchen Ceiling"
- You name second light: "Kitchen Counter"
- App keeps it simple with location + description

### Suggestion Algorithm

1. **Initial suggestion**: Converts entity_id to title case
   - `light.living_room_lamp_1` → "Living Room Lamp 1"

2. **After first naming**: Detects any location prefix you used

3. **After 2+ namings**: Identifies consistent patterns and applies them

4. **You can always override**: Type whatever name you want

## Wizard Commands

### Name the Current Light

Just type the name you want:
```
"Floor Lamp"
"Ceiling Light"  
"Reading Lamp"
"TV Backlight"
```

The app will name it and move to the next light automatically.

### Accept Suggested Name

```
"Yes, use that"
"Accept the suggestion"
"That's good"
"OK"
```

### Skip Current Light

```
"Skip"
"Skip this one"
"Move to next"
"Pass"
```

The light won't be renamed and wizard moves to next.

### Cancel Wizard

```
"Cancel"
"Stop the wizard"
"I'm done"
```

Exits the wizard. Already-named lights keep their new names.

## Advanced Features

### Filter by Room/Area

```
"Name lights in the living room"
"Identify bedroom lights"
"Help me name kitchen lights"
```

Uses synonym search to find matching lights.

### Multiple Rooms

Run the wizard multiple times:
```
You: "Name living room lights"
[Complete wizard]

You: "Now name bedroom lights"  
[Complete wizard]

You: "Now name kitchen lights"
[Complete wizard]
```

### Resume After Cancel

If you cancel mid-wizard, start a new session:
```
You: "Name living room lights"
[Wizard starts, you name 2 out of 5]
You: "Cancel"

[Later]
You: "Name living room lights"
[Wizard starts fresh, but lights 1-2 already have new names]
```

## Tips for Best Results

1. **Use consistent naming** - Start with room/location first
   - Good: "Living Room Floor Lamp", "Living Room Table Lamp"
   - Less good: "Floor Lamp", "The lamp by the couch"

2. **Be descriptive** - Help yourself remember which is which
   - Good: "Bedroom Reading Light", "Bedroom Closet Light"
   - Less good: "Bedroom Light 1", "Bedroom Light 2"

3. **Don't skip too many** - Name at least the first 2-3 to establish pattern

4. **Let it blink** - Wait for the full 3 blinks to identify the light

5. **Check the blinking** - If wrong light blinks, skip and report issue

## Troubleshooting

**Problem: Wrong light is blinking**
- Make sure lights are working
- Check Home Assistant entity states
- Skip that light and continue

**Problem: Light doesn't blink**
- Light might be offline or unavailable
- Check bulb/power
- Skip and continue with others

**Problem: Can't see which light is blinking**
- Turn off other lights first
- Make sure you're in the right room
- Increase blink count (future feature)

**Problem: Suggestion doesn't match my pattern**
- Just type the name you want
- App learns from your actual choices, not suggestions

**Problem: Want to restart wizard**
- Say "cancel" to stop current wizard
- Start fresh with "name [room] lights"

## What Happens to Named Lights

1. **Stored in Home Assistant** - Names saved to entity registry
2. **Persist across restarts** - Names don't disappear
3. **Visible everywhere** - Shows in HA UI, app, automations
4. **Used in automations** - Reference by friendly name
5. **Can be changed anytime** - Use wizard again or rename manually

## Integration with Automation Setup

After naming your lights with the wizard, automation setup becomes easier:

```
You: "Create automation where Living Room Pico Switch controls Living Room Floor Lamp and Living Room Table Lamp"
```

The app knows exactly which lights you mean because you named them!

## Comparison with Manual Naming

**Old way (Manual):**
1. Go to Home Assistant → Settings → Devices & Services
2. Find integration (e.g., Hue, LIFX, etc.)
3. Click through to each device
4. Click entity
5. Click settings icon
6. Edit name
7. Save
8. Repeat for each light (5-10 minutes per light)

**New way (Wizard):**
1. Tell app: "Name my living room lights"
2. Watch lights blink
3. Say names
4. Done! (1-2 minutes for 5 lights)

**Time saved: 90%** ⏱️

## Future Enhancements

Potential improvements being considered:
- Adjustable blink count/speed
- Blink multiple lights simultaneously with different patterns
- Import/export naming schemes
- Bulk operations (e.g., "prefix all with 'House 1'")
- Room auto-detection
- Voice confirmation of names
- Undo last naming

---

**Ready to name your lights?** Go to https://ham.lcs.ai and say:

```
"Help me name my lights"
```

🔦 Happy naming!
