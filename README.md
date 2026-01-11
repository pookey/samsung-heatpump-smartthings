# Samsung Heat Pump SmartThings Tools

Python tools to discover, monitor, and control Samsung EHS heat pumps via the SmartThings API. Extracts all available metrics including temperatures, setpoints, power consumption, and installer-level FSV (Field Service Value) settings.

**No external dependencies** - uses only Python standard library.

## What You Get

- **Device Discovery** - Find all SmartThings devices and their capabilities
- **Live Metrics** - Current temperatures, setpoints, operating modes, power consumption
- **FSV Settings Decoder** - Human-readable names for Samsung's installer settings (weather compensation curves, DHW settings, etc.)
- **Monitoring** - Continuous polling with CSV/JSON export for logging
- **Control** - Send commands to your heat pump

## Example Output

```
============================================================
Device: Heat pump
============================================================
  ID: fe9e0fd1-bdc3-41b7-7357-6b693d544e5a
  Name: Samsung EHS
  Manufacturer: Samsung Electronics
  Type: oic.d.thermostat

Capabilities by Component:
----------------------------------------
  Component: main
    - switch (v1)
    - temperatureMeasurement (v1)
    - thermostatCoolingSetpoint (v1)
    - airConditionerMode (v1)
    - powerConsumptionReport (v1)
    - samsungce.ehsFsvSettings (v1)
    - samsungce.ehsThermostat (v1)
    ... and more

  Component: INDOOR1
    - switch (v1)
    - temperatureMeasurement (v1)
    - thermostatCoolingSetpoint (v1)
    - airConditionerMode (v1)
    ...

============================================================
HVAC/Heat Pump Summary
============================================================

Temperature Sensors:
  [main] temperatureMeasurement.temperature: 46C
  [INDOOR1] temperatureMeasurement.temperature: 32.5C

Temperature Setpoints:
  [INDOOR1] thermostatCoolingSetpoint.coolingSetpoint: 35.5C

Operating Modes:
  [main] airConditionerMode.airConditionerMode: std
  [INDOOR1] airConditionerMode.airConditionerMode: heat

Power/Energy Metrics:
  [main] powerConsumptionReport.powerConsumption:
    energy: 1306980
    deltaEnergy: 20
    power: 0

================================================================================
Samsung EHS Field Service Values (FSV Settings)
================================================================================

Temperature Limits
--------------------------------------------------------------------------------
  FSV 1031: Heating Water Temp Upper Limit
           Value: 55°C (range: 37-75°C)
  FSV 1032: Heating Water Temp Lower Limit
           Value: 15°C (range: 15-37°C)
  FSV 1051: DHW Tank Temp Upper Limit
           Value: 62°C (range: 50-70°C)
  FSV 1052: DHW Tank Temp Lower Limit
           Value: 40°C (range: 30-40°C)

Weather Compensation
--------------------------------------------------------------------------------
  FSV 2011: WC Heating: Low Outdoor Temp
           Value: -3°C (range: -20-5°C)
  FSV 2012: WC Heating: High Outdoor Temp
           Value: 17°C (range: 10-20°C)
  FSV 2021: WC Heating: Water Temp at Low Outside Temp
           Value: 40°C (range: 17-75°C)
  FSV 2022: WC Heating: Water Temp at High Outside Temp
           Value: 30°C (range: 17-75°C)

DHW Settings
--------------------------------------------------------------------------------
  FSV 3011: DHW Operation Mode
           Value: 2 = Standard mode (range: 0-2)

Device Health: ONLINE
```

## Quick Start

### 1. Get a Personal Access Token

1. Go to https://account.smartthings.com/tokens
2. Click **"Generate new token"**
3. Select scopes: **Devices** (List, See, Control)
4. Copy the token immediately

> **Note**: New tokens only last 24 hours (as of Dec 2024). Older tokens may have longer expiry.

### 2. Configure

Create `config.json` in the project directory:

```json
{
  "token": "your-token-here"
}
```

Or set environment variable: `export SMARTTHINGS_PAT="your-token"`

### 3. Discover Your Heat Pump

```bash
# List all devices
python smartthings_discover.py

# Find HVAC devices only
python smartthings_discover.py --find-hvac

# Get full details for a specific device
python smartthings_discover.py --device-id <device-id>
```

### 4. Monitor Metrics

```bash
# Continuous monitoring (default: every 60 seconds)
python smartthings_monitor.py <device-id>

# Export to CSV for spreadsheets
python smartthings_monitor.py <device-id> --format csv > metrics.csv

# Single status check
python smartthings_monitor.py <device-id> --once
```

### 5. Control Your Heat Pump

```bash
# Power on/off
python smartthings_control.py <device-id> switch on
python smartthings_control.py <device-id> switch off

# Set heating target temperature
python smartthings_control.py <device-id> thermostatCoolingSetpoint setCoolingSetpoint 40

# Change efficiency mode (eco/std/power/force)
python smartthings_control.py <device-id> airConditionerMode setAirConditionerMode eco

# Control specific component (e.g., INDOOR1)
python smartthings_control.py <device-id> INDOOR1:switch on
```

## Files

| File | Description |
|------|-------------|
| `smartthings_discover.py` | Discover devices, capabilities, and current status |
| `smartthings_monitor.py` | Continuous monitoring with CSV/JSON export |
| `smartthings_control.py` | Send commands to control devices |
| `fsv_settings.py` | FSV settings reference and decoder |
| `config.json` | Your API token (not in repo) |

## Samsung EHS Capabilities

Samsung EHS heat pumps typically expose two components:

| Component | Purpose |
|-----------|---------|
| `main` | Overall system, DHW (hot water), power consumption |
| `INDOOR1` | Heating/cooling circuit |

### Available Metrics

- **Temperatures**: Water outlet, indoor temps
- **Setpoints**: Target temperatures for heating/DHW
- **Modes**: Operating mode (heat/cool/auto), efficiency mode (eco/std/power)
- **Power**: Energy consumption (Wh), current power draw
- **FSV Settings**: Installer-level configuration (weather compensation, DHW settings, etc.)

### FSV Settings Decoded

The tool decodes Samsung's FSV (Field Service Value) settings into human-readable names:

| FSV | Name | Description |
|-----|------|-------------|
| 1031/1032 | Water Temp Limits | Min/max flow temperature |
| 1051/1052 | DHW Temp Limits | Min/max hot water temperature |
| 2011-2032 | Weather Compensation | Heating curve settings |
| 2091-2093 | Thermostat Control | External thermostat configuration |
| 3011 | DHW Mode | Hot water operation mode |
| 3071 | 3-Way Valve | DHW/heating valve direction |
| 4011/4012 | Priority Settings | DHW vs heating priority |
| 4021 | Backup Heater | Electric backup heater enable |

Run `python fsv_settings.py --reference` to see all documented settings.

> **Note**: SmartThings only exposes a subset of FSV settings (~20 values). Your physical controller panel has access to many more settings that aren't available via the API. For example, FSV 1062 and other settings visible on the panel may not appear here.

## Glossary

| Abbreviation | Meaning |
|--------------|---------|
| **WC** | Weather Compensation - automatically adjusts flow temperature based on outside temperature |
| **DHW** | Domestic Hot Water - your hot water tank/cylinder |
| **LWT** | Leaving Water Temperature - the temperature of water leaving the heat pump |
| **FSV** | Field Service Value - installer-level settings |

### Weather Compensation Explained

Weather compensation adjusts how hot your heating water is based on the outside temperature. The colder it is outside, the hotter the water needs to be.

Your heat pump has two points that define this curve:
- **Low point** (FSV 2011/2021): When outside temp is -3°C → heat water to 40°C
- **High point** (FSV 2012/2022): When outside temp is 17°C → heat water to 30°C

The heat pump interpolates between these points. This saves energy because you're not heating water hotter than necessary.

## Troubleshooting

**"No token found"**
- Create `config.json` with your token, or set `SMARTTHINGS_PAT` environment variable

**"API Error: 401 Unauthorized"**
- Token expired - generate a new one at https://account.smartthings.com/tokens

**"API Error: 403 Forbidden"**
- Token missing permissions - regenerate with "Control all devices" scope

**Device not showing expected capabilities**
- Samsung EHS has multiple components - check both `main` and `INDOOR1`
- Run with `--device-id` to see all capabilities

## Tested With

- Samsung Gen 7 R290 EHS Monobloc Heat Pump
- Samsung ClimateHub

Should work with other Samsung EHS models connected to SmartThings.

## Resources

- [SmartThings API Documentation](https://developer.smartthings.com/docs/api/public)
- [OpenEnergyMonitor Samsung EHS Discussion](https://community.openenergymonitor.org/t/samsung-ehs-mono-5kw-settings/24540)
- [SmartThings Community](https://community.smartthings.com/)

## License

MIT License - feel free to use, modify, and share.

## Contributing

Issues and PRs welcome! If you have a different Samsung heat pump model, please share what capabilities it exposes.
