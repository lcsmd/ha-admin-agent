# Synonym Search Feature
Created by Lawrence C. Sullivan, M.D. (c) 2025

## Overview

The HA Admin Agent now automatically searches for synonyms when you use common terms. This makes natural language queries much more powerful and flexible.

## How It Works

When you search for entities using a term like "blinds", the system automatically searches for:
- The original term: "blinds"
- All related synonyms: "blind", "shade", "shades", "curtain", "curtains", "window_covering", "window_cover", "roller", "drape", "drapes"

This happens automatically - you don't need to do anything special!

## Supported Synonym Groups

### Window Coverings
- **blinds** ↔ blind, shade, shades, window_covering, window_cover, roller, curtain, curtains, drape, drapes
- **shades** ↔ shade, blind, blinds, window_covering, window_cover, roller, curtain, curtains
- **curtains** ↔ curtain, drape, drapes, blind, blinds, shade, shades, window_covering

### Lighting
- **lights** ↔ light, lamp, lamps, bulb, bulbs, lighting, fixture, fixtures
- **lamp** ↔ lamps, light, lights, bulb, lighting

### Climate Control
- **thermostat** ↔ thermostats, temperature, temp, hvac, climate, heating, cooling, ac, air_conditioning
- **ac** ↔ air_conditioner, air_conditioning, cooling, hvac, climate, thermostat
- **heater** ↔ heating, heat, radiator, hvac, climate

### Security
- **camera** ↔ cameras, cam, cams, webcam, surveillance
- **lock** ↔ locks, door_lock, deadbolt, smart_lock
- **alarm** ↔ alarms, security, siren, alert

### Sensors
- **motion** ↔ motion_sensor, movement, occupancy, presence
- **door** ↔ doors, door_sensor, entry, contact
- **window** ↔ windows, window_sensor, contact
- **smoke** ↔ smoke_detector, smoke_alarm, fire

### Entertainment
- **tv** ↔ television, telly, media_player, smart_tv
- **speaker** ↔ speakers, audio, sound, media_player
- **music** ↔ audio, sound, media, player

### Appliances
- **fan** ↔ fans, ceiling_fan, ventilator, blower
- **plug** ↔ plugs, outlet, outlets, socket, sockets, power
- **switch** ↔ switches, power_switch, toggle

### Rooms
- **living_room** ↔ livingroom, lounge, family_room, den
- **bedroom** ↔ bed_room, sleeping, master, guest_room
- **bathroom** ↔ bath_room, bath, restroom, wc, toilet
- **kitchen** ↔ cooking, galley
- **garage** ↔ car_port, carport
- **office** ↔ study, workspace, den
- **basement** ↔ cellar, downstairs
- **attic** ↔ loft, upstairs

## Example Queries

### Before Synonym Feature:
- "Show me the blinds" → Finds only entities with "blind" in the name
- "Turn on the lamps" → Finds only entities with "lamp" in the name
- "What's the temperature?" → May not find thermostat entities

### After Synonym Feature:
- "Show me the blinds" → Finds entities with: blind, shade, curtain, window_covering, etc.
- "Turn on the lamps" → Finds entities with: lamp, light, bulb, fixture, etc.
- "What's the temperature?" → Finds: thermostat, climate, hvac, heating, cooling entities

## Technical Details

- Synonym expansion happens in the `search_entities` tool
- The original search term is always included
- Up to all synonyms in a group are searched
- Case-insensitive matching
- Works for both entity_id and friendly_name fields
- Results include a note showing which terms were searched

## Response Information

When synonyms are used, the response includes:
```json
{
  "found": 5,
  "filters": {
    "domain": "cover",
    "name_pattern": "blinds",
    "searched_terms": ["blinds", "blind", "shade", "shades", "curtain", "curtains", "window_covering", ...]
  },
  "synonym_info": "Searched for 'blinds' and synonyms: blinds, blind, shade, shades, curtain",
  "entities": [...]
}
```

## Benefits

1. **More Natural Language**: Use the terms you naturally think of
2. **Better Discovery**: Find entities even if they're named differently than you expect
3. **Reduced Frustration**: No need to guess the exact naming convention used
4. **Automatic**: No special syntax or commands needed
5. **Comprehensive**: Covers 60+ common entity types and room names

## Adding New Synonyms

Synonyms are defined in `agent.py` in the `ENTITY_SYNONYMS` dictionary. To add new ones:

1. Edit `/Users/lawr/Projects/ha/agent.py`
2. Add to the `ENTITY_SYNONYMS` dictionary:
   ```python
   'new_term': ['synonym1', 'synonym2', 'synonym3'],
   ```
3. Redeploy the agent
4. Restart the service

## Examples in Action

**Query:** "What blinds are in the living room?"

**What happens:**
1. Agent extracts search term: "blinds"
2. System expands to: [blinds, blind, shade, shades, curtain, curtains, window_covering, window_cover, roller, drape, drapes]
3. Searches for entities matching any of these terms
4. Returns all matches with a note about which terms were searched

**Query:** "Turn on the lamps in the bedroom"

**What happens:**
1. Agent extracts: "lamps" and "bedroom"
2. Expands "lamps" to: [lamps, lamp, light, lights, bulb, lighting, fixture, fixtures]
3. Expands "bedroom" to: [bedroom, bed_room, sleeping, master, guest_room]
4. Finds all matching entities
5. Executes the turn_on action

## Tips for Best Results

1. Use common, natural terms (the system will find synonyms)
2. Be specific when needed (e.g., "bedroom lamp" instead of just "lamp")
3. Check the response's "synonym_info" to see what was searched
4. If results are too broad, add more specific terms or use domain filters
