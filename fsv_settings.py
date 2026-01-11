#!/usr/bin/env python3
"""
Samsung EHS Heat Pump FSV (Field Service Value) Settings Reference

This module contains a comprehensive mapping of Samsung EHS FSV setting IDs
to their descriptions, based on official Samsung documentation and community research.
"""

# FSV Settings lookup table
# Sources:
# - Samsung EHS Installation Manuals
# - Samsung MWR-WW10N Wired Remote Controller Manual
# - OpenEnergyMonitor Community research
# - Samsung EHS Design Guide

FSV_SETTINGS = {
    # ============================================
    # 10xx Series - Temperature Limits
    # ============================================

    # Room Temperature Limits (Cooling)
    "1011": {
        "name": "Cooling Room Temp Upper Limit",
        "description": "Maximum room temperature setpoint for cooling mode",
        "default": 25,
        "unit": "°C",
        "category": "Temperature Limits"
    },
    "1012": {
        "name": "Cooling Room Temp Lower Limit",
        "description": "Minimum room temperature setpoint for cooling mode",
        "default": 16,
        "unit": "°C",
        "category": "Temperature Limits"
    },

    # Room Temperature Limits (Heating)
    "1021": {
        "name": "Heating Room Temp Upper Limit",
        "description": "Maximum room temperature setpoint for heating mode",
        "default": 30,
        "unit": "°C",
        "category": "Temperature Limits"
    },
    "1022": {
        "name": "Heating Room Temp Lower Limit",
        "description": "Minimum room temperature setpoint for heating mode",
        "default": 18,
        "unit": "°C",
        "category": "Temperature Limits"
    },

    # Water Outlet Temperature Limits (Heating)
    "1031": {
        "name": "Heating Water Temp Upper Limit",
        "description": "Maximum water outlet temperature for heating (LWT max)",
        "default": 55,
        "unit": "°C",
        "category": "Temperature Limits"
    },
    "1032": {
        "name": "Heating Water Temp Lower Limit",
        "description": "Minimum water outlet temperature for heating (LWT min)",
        "default": 15,
        "unit": "°C",
        "category": "Temperature Limits"
    },

    # Water Outlet Temperature Limits (Cooling)
    "1041": {
        "name": "Cooling Water Temp Upper Limit",
        "description": "Maximum water outlet temperature for cooling",
        "default": 30,
        "unit": "°C",
        "category": "Temperature Limits"
    },
    "1042": {
        "name": "Cooling Water Temp Lower Limit",
        "description": "Minimum water outlet temperature for cooling (avoid condensation on UFH)",
        "default": 16,
        "unit": "°C",
        "category": "Temperature Limits"
    },

    # DHW Tank Temperature Limits
    "1051": {
        "name": "DHW Tank Temp Upper Limit",
        "description": "Maximum DHW (hot water) tank temperature setpoint",
        "default": 62,
        "unit": "°C",
        "category": "Temperature Limits"
    },
    "1052": {
        "name": "DHW Tank Temp Lower Limit",
        "description": "Minimum DHW (hot water) tank temperature setpoint",
        "default": 40,
        "unit": "°C",
        "category": "Temperature Limits"
    },

    # ============================================
    # 20xx Series - Weather Compensation & Control
    # ============================================

    # Weather Compensation - Heating Curve Points
    "2011": {
        "name": "WC Heating: Low Outdoor Temp",
        "description": "Weather compensation heating curve - low outdoor temperature point",
        "default": -3,
        "unit": "°C",
        "category": "Weather Compensation"
    },
    "2012": {
        "name": "WC Heating: High Outdoor Temp",
        "description": "Weather compensation heating curve - high outdoor temperature point",
        "default": 17,
        "unit": "°C",
        "category": "Weather Compensation"
    },
    "2021": {
        "name": "WC Heating: Water Temp at Low Outside Temp",
        "description": "Target water temperature when outdoor temp is at low point (2011)",
        "default": 40,
        "unit": "°C",
        "category": "Weather Compensation"
    },
    "2022": {
        "name": "WC Heating: Water Temp at High Outside Temp",
        "description": "Target water temperature when outdoor temp is at high point (2012)",
        "default": 30,
        "unit": "°C",
        "category": "Weather Compensation"
    },

    # Weather Compensation - Cooling Curve Points (or Zone 2 Heating)
    "2031": {
        "name": "WC Zone2/Cooling: Water Temp at Low Outside Temp",
        "description": "Zone 2 or cooling water temp at low outdoor temperature",
        "default": 50,
        "unit": "°C",
        "category": "Weather Compensation"
    },
    "2032": {
        "name": "WC Zone2/Cooling: Water Temp at High Outside Temp",
        "description": "Zone 2 or cooling water temp at high outdoor temperature",
        "default": 35,
        "unit": "°C",
        "category": "Weather Compensation"
    },

    # Thermostat/Control Mode Settings
    "2091": {
        "name": "Zone 1 Thermostat Control",
        "description": "External thermostat application for Zone 1 (UFH). 0=None, 1-4=Thermostat control modes",
        "default": 0,
        "unit": "",
        "category": "Control Mode",
        "values": {
            0: "None (no external thermostat)",
            1: "Thermostat controls on/off",
            2: "Thermostat controls on/off (alt)",
            3: "Thermostat with water law",
            4: "Thermostat with water law (alt)"
        }
    },
    "2092": {
        "name": "Zone 2 Thermostat Control",
        "description": "External thermostat application for Zone 2 (FCU/radiators)",
        "default": 0,
        "unit": "",
        "category": "Control Mode",
        "values": {
            0: "None",
            1: "Thermostat controls on/off",
            2: "Thermostat controls on/off (alt)",
            3: "Thermostat with water law",
            4: "Thermostat with water law (alt)"
        }
    },
    "2093": {
        "name": "Samsung Remote Thermostat Mode",
        "description": "How HP cycles when at temp. 1=No cycling (rises until min output), 2-4=Cycles off at setpoint",
        "default": 4,
        "unit": "",
        "category": "Control Mode",
        "values": {
            1: "No cycling - LWT rises until minimum output",
            2: "Cycles at setpoint (short)",
            3: "Cycles at setpoint (medium)",
            4: "Cycles at setpoint (long)"
        }
    },

    # ============================================
    # 30xx Series - DHW (Domestic Hot Water)
    # ============================================

    "3011": {
        "name": "DHW Operation Mode",
        "description": "DHW function enable and mode. 0=Off, 1=Eco (hysteresis), 2=Standard",
        "default": 2,
        "unit": "",
        "category": "DHW Settings",
        "values": {
            0: "DHW disabled",
            1: "Eco mode (hysteresis-based)",
            2: "Standard mode"
        }
    },
    "3021": {
        "name": "DHW Max Setpoint",
        "description": "Maximum DHW temperature setpoint allowed",
        "default": 55,
        "unit": "°C",
        "category": "DHW Settings"
    },
    "3022": {
        "name": "DHW Hysteresis Off",
        "description": "Temperature difference for HP OFF (how far above setpoint before stopping)",
        "default": 0,
        "unit": "°C",
        "category": "DHW Settings"
    },
    "3023": {
        "name": "DHW Hysteresis On",
        "description": "Temperature difference for HP ON (how far below setpoint before reheating)",
        "default": 5,
        "unit": "°C",
        "category": "DHW Settings"
    },
    "3025": {
        "name": "DHW Max Operation Time",
        "description": "Maximum time for DHW heating cycle before switching back to space heating",
        "default": 90,
        "unit": "min",
        "category": "DHW Settings"
    },
    "3031": {
        "name": "DHW Booster Heater Enable",
        "description": "Enable immersion heater as backup for DHW",
        "default": 1,
        "unit": "",
        "category": "DHW Settings",
        "values": {
            0: "Disabled",
            1: "Enabled"
        }
    },
    "3032": {
        "name": "DHW Booster Delay Time",
        "description": "Delay before immersion heater activates during DHW cycle",
        "default": 20,
        "unit": "min",
        "category": "DHW Settings"
    },
    "3041": {
        "name": "Disinfection/Legionella Cycle",
        "description": "Enable periodic high-temperature disinfection cycle",
        "default": 0,
        "unit": "",
        "category": "DHW Settings",
        "values": {
            0: "Disabled",
            1: "Enabled"
        }
    },
    "3071": {
        "name": "3-Way Valve Direction",
        "description": "DHW/Heating valve direction setting",
        "default": 0,
        "unit": "",
        "category": "DHW Settings",
        "values": {
            0: "Tank/Normal Close (A=DHW, B=Heating)",
            1: "Tank/Normal Open (A=Heating, B=DHW)"
        }
    },

    # ============================================
    # 40xx Series - System & Backup Settings
    # ============================================

    "4011": {
        "name": "DHW/Heating Priority",
        "description": "Priority when both DHW and heating are demanded",
        "default": 0,
        "unit": "",
        "category": "System Settings",
        "values": {
            0: "DHW Priority",
            1: "Heating Priority (when outside temp < FSV 4012)"
        }
    },
    "4012": {
        "name": "Heating Priority Outside Temp Threshold",
        "description": "Outdoor temp below which heating gets priority (if 4011=1)",
        "default": 0,
        "unit": "°C",
        "category": "System Settings"
    },
    "4021": {
        "name": "Backup Heater for Space Heating",
        "description": "Enable electric backup heater for space heating",
        "default": 0,
        "unit": "",
        "category": "System Settings",
        "values": {
            0: "Disabled",
            1: "Enabled",
            2: "Emergency only"
        }
    },
    "4041": {
        "name": "Mixing Valve Enable",
        "description": "Enable mixing valve for zone temperature control",
        "default": 0,
        "unit": "",
        "category": "System Settings",
        "values": {
            0: "Disabled",
            1: "Enabled (mode 1)",
            2: "Enabled (mode 2)"
        }
    },
    "4042": {
        "name": "Mixing Valve Temp Difference",
        "description": "Temperature difference between primary and mixed flow",
        "default": 10,
        "unit": "°C",
        "category": "System Settings"
    },
    "4061": {
        "name": "Zone Control Enable",
        "description": "Enable multi-zone control",
        "default": 0,
        "unit": "",
        "category": "System Settings",
        "values": {
            0: "Disabled",
            1: "Enabled"
        }
    },
}


def get_fsv_info(fsv_id: str) -> dict:
    """Get information about an FSV setting by ID."""
    return FSV_SETTINGS.get(str(fsv_id), None)


def format_fsv_value(fsv_id: str, value, include_description: bool = True) -> str:
    """Format an FSV value with its name and description."""
    info = get_fsv_info(fsv_id)
    if not info:
        return f"FSV {fsv_id}: {value} (Unknown setting)"

    unit = info.get("unit", "")
    name = info["name"]

    # Check if there's a value mapping
    if "values" in info and value in info["values"]:
        value_desc = info["values"][value]
        result = f"{name}: {value} ({value_desc})"
    else:
        result = f"{name}: {value}{unit}"

    if include_description:
        result += f"\n    {info['description']}"

    return result


def print_fsv_table(fsv_data: list):
    """Print a formatted table of FSV settings."""
    # Group by category
    categories = {}
    for item in fsv_data:
        fsv_id = str(item.get("id", ""))
        info = get_fsv_info(fsv_id)

        if info:
            category = info.get("category", "Other")
        else:
            category = "Unknown"

        if category not in categories:
            categories[category] = []
        categories[category].append(item)

    # Print by category
    for category, items in sorted(categories.items()):
        print(f"\n{'='*70}")
        print(f" {category}")
        print(f"{'='*70}")
        print(f"{'ID':<6} {'Name':<35} {'Value':<10} {'Range':<15}")
        print(f"{'-'*6} {'-'*35} {'-'*10} {'-'*15}")

        for item in sorted(items, key=lambda x: str(x.get("id", ""))):
            fsv_id = str(item.get("id", ""))
            value = item.get("value", "N/A")
            min_val = item.get("minValue", "")
            max_val = item.get("maxValue", "")

            info = get_fsv_info(fsv_id)
            if info:
                name = info["name"][:35]
                unit = info.get("unit", "")

                # Check for value mapping
                if "values" in info and value in info["values"]:
                    value_str = f"{value} ({info['values'][value][:20]})"
                else:
                    value_str = f"{value}{unit}"
            else:
                name = f"Unknown ({fsv_id})"
                value_str = str(value)

            range_str = f"{min_val}-{max_val}" if min_val != "" else ""

            print(f"{fsv_id:<6} {name:<35} {value_str:<10} {range_str:<15}")


def print_all_fsv_reference():
    """Print a reference of all known FSV settings."""
    categories = {}
    for fsv_id, info in FSV_SETTINGS.items():
        category = info.get("category", "Other")
        if category not in categories:
            categories[category] = []
        categories[category].append((fsv_id, info))

    print("Samsung EHS Heat Pump - FSV Settings Reference")
    print("=" * 70)

    for category, items in sorted(categories.items()):
        print(f"\n{category}")
        print("-" * 70)

        for fsv_id, info in sorted(items, key=lambda x: x[0]):
            unit = info.get("unit", "")
            default = info.get("default", "N/A")
            print(f"\nFSV {fsv_id}: {info['name']}")
            print(f"  Default: {default}{unit}")
            print(f"  {info['description']}")
            if "values" in info:
                print("  Values:")
                for val, desc in info["values"].items():
                    print(f"    {val} = {desc}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--reference":
        print_all_fsv_reference()
    else:
        print("Samsung EHS FSV Settings Module")
        print("Usage:")
        print("  python fsv_settings.py --reference    Show all known FSV settings")
        print("")
        print("Or import and use in your code:")
        print("  from fsv_settings import get_fsv_info, print_fsv_table")
