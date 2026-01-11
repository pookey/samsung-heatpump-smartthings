#!/usr/bin/env python3
"""
SmartThings Device Discovery Tool

Discovers all devices, capabilities, and current status from your SmartThings account.
Particularly useful for Samsung heat pumps and HVAC devices.

Usage:
    python smartthings_discover.py [--device-id DEVICE_ID] [--json]
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# Import FSV settings lookup
try:
    from fsv_settings import FSV_SETTINGS, get_fsv_info
    HAS_FSV_SETTINGS = True
except ImportError:
    HAS_FSV_SETTINGS = False
    FSV_SETTINGS = {}

API_BASE = "https://api.smartthings.com/v1"
CONFIG_FILE = Path(__file__).parent / "config.json"


def get_token() -> str:
    """Get the SmartThings Personal Access Token from config file or environment."""
    # Try config file first
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE) as f:
                config = json.load(f)
                token = config.get("token")
                if token:
                    return token
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not read config file: {e}", file=sys.stderr)

    # Fall back to environment variable
    token = os.environ.get("SMARTTHINGS_PAT")
    if token:
        return token

    print("Error: No token found.")
    print(f"\nCreate a config.json file in {CONFIG_FILE.parent} with:")
    print('  {"token": "your-token-here"}')
    print("\nOr set the SMARTTHINGS_PAT environment variable.")
    sys.exit(1)


def api_request(endpoint: str, token: str) -> dict:
    """Make a request to the SmartThings API."""
    url = f"{API_BASE}{endpoint}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    }

    req = Request(url, headers=headers)
    try:
        with urlopen(req) as response:
            return json.loads(response.read().decode())
    except HTTPError as e:
        error_body = e.read().decode() if e.fp else ""
        print(f"API Error: {e.code} {e.reason}")
        if error_body:
            try:
                error_json = json.loads(error_body)
                print(f"Details: {json.dumps(error_json, indent=2)}")
            except json.JSONDecodeError:
                print(f"Details: {error_body}")
        sys.exit(1)
    except URLError as e:
        print(f"Network Error: {e.reason}")
        sys.exit(1)


def list_devices(token: str) -> list:
    """List all devices in the SmartThings account."""
    data = api_request("/devices", token)
    return data.get("items", [])


def get_device(token: str, device_id: str) -> dict:
    """Get detailed information about a specific device."""
    return api_request(f"/devices/{device_id}", token)


def get_device_status(token: str, device_id: str) -> dict:
    """Get the current status of all device capabilities."""
    return api_request(f"/devices/{device_id}/status", token)


def get_device_health(token: str, device_id: str) -> dict:
    """Get the health status of a device."""
    return api_request(f"/devices/{device_id}/health", token)


def format_capability_status(component_name: str, capability_name: str, attributes: dict) -> list:
    """Format capability status for display."""
    lines = []
    for attr_name, attr_data in attributes.items():
        value = attr_data.get("value")
        unit = attr_data.get("unit", "")
        timestamp = attr_data.get("timestamp", "")

        # Format the value nicely
        if isinstance(value, dict):
            value_str = json.dumps(value, indent=6)
        elif isinstance(value, list):
            value_str = json.dumps(value)
        else:
            value_str = str(value)

        unit_str = f" {unit}" if unit else ""
        lines.append(f"    {attr_name}: {value_str}{unit_str}")
        if timestamp:
            lines.append(f"      (updated: {timestamp})")
    return lines


def print_device_summary(device: dict):
    """Print a summary of a device."""
    print(f"\n{'='*60}")
    print(f"Device: {device.get('label', device.get('name', 'Unknown'))}")
    print(f"{'='*60}")
    print(f"  ID: {device.get('deviceId')}")
    print(f"  Name: {device.get('name')}")
    print(f"  Label: {device.get('label')}")
    print(f"  Manufacturer: {device.get('manufacturerName', 'Unknown')}")
    print(f"  Type: {device.get('deviceTypeName', 'Unknown')}")

    # Location info
    if device.get('roomId'):
        print(f"  Room ID: {device.get('roomId')}")
    if device.get('locationId'):
        print(f"  Location ID: {device.get('locationId')}")


def print_device_capabilities(device: dict):
    """Print the capabilities of a device."""
    components = device.get("components", [])

    print(f"\nCapabilities by Component:")
    print("-" * 40)

    for component in components:
        comp_id = component.get("id", "main")
        capabilities = component.get("capabilities", [])

        print(f"\n  Component: {comp_id}")
        for cap in capabilities:
            cap_id = cap.get("id", "unknown")
            version = cap.get("version", 1)
            print(f"    - {cap_id} (v{version})")


def print_device_status(status: dict, verbose: bool = True):
    """Print the current status of all device capabilities."""
    components = status.get("components", {})

    print(f"\nCurrent Status:")
    print("-" * 40)

    for comp_name, capabilities in components.items():
        print(f"\n  Component: {comp_name}")

        for cap_name, attributes in capabilities.items():
            print(f"\n    [{cap_name}]")
            lines = format_capability_status(comp_name, cap_name, attributes)
            for line in lines:
                print(line)


def discover_hvac_controls(device: dict, status: dict) -> dict:
    """Extract HVAC-specific controls and metrics from the device."""
    hvac_info = {
        "temperatures": [],
        "setpoints": [],
        "modes": [],
        "switches": [],
        "power": [],
        "other": []
    }

    components = status.get("components", {})

    # Known HVAC-related capabilities
    temp_caps = ["temperatureMeasurement", "thermostatCoolingSetpoint",
                 "thermostatHeatingSetpoint", "samsungce.ehsThermostat"]
    mode_caps = ["thermostatMode", "airConditionerMode", "thermostatOperatingState",
                 "samsungce.airConditionerBeep"]
    switch_caps = ["switch", "remoteControlStatus"]
    power_caps = ["powerConsumptionReport", "powerMeter", "energyMeter"]

    for comp_name, capabilities in components.items():
        for cap_name, attributes in capabilities.items():
            entry = {
                "component": comp_name,
                "capability": cap_name,
                "attributes": attributes
            }

            if cap_name in temp_caps or "temperature" in cap_name.lower() or "setpoint" in cap_name.lower():
                if "setpoint" in cap_name.lower():
                    hvac_info["setpoints"].append(entry)
                else:
                    hvac_info["temperatures"].append(entry)
            elif cap_name in mode_caps or "mode" in cap_name.lower():
                hvac_info["modes"].append(entry)
            elif cap_name in switch_caps:
                hvac_info["switches"].append(entry)
            elif cap_name in power_caps or "power" in cap_name.lower() or "energy" in cap_name.lower():
                hvac_info["power"].append(entry)
            else:
                hvac_info["other"].append(entry)

    return hvac_info


def print_hvac_summary(hvac_info: dict):
    """Print a summary of HVAC-specific information."""
    print(f"\n{'='*60}")
    print("HVAC/Heat Pump Summary")
    print(f"{'='*60}")

    if hvac_info["temperatures"]:
        print("\nTemperature Sensors:")
        for item in hvac_info["temperatures"]:
            for attr_name, attr_data in item["attributes"].items():
                value = attr_data.get("value")
                unit = attr_data.get("unit", "")
                print(f"  [{item['component']}] {item['capability']}.{attr_name}: {value}{unit}")

    if hvac_info["setpoints"]:
        print("\nTemperature Setpoints:")
        for item in hvac_info["setpoints"]:
            for attr_name, attr_data in item["attributes"].items():
                value = attr_data.get("value")
                unit = attr_data.get("unit", "")
                print(f"  [{item['component']}] {item['capability']}.{attr_name}: {value}{unit}")

    if hvac_info["modes"]:
        print("\nOperating Modes:")
        for item in hvac_info["modes"]:
            for attr_name, attr_data in item["attributes"].items():
                value = attr_data.get("value")
                supported = attr_data.get("data", {})
                print(f"  [{item['component']}] {item['capability']}.{attr_name}: {value}")
                if supported:
                    print(f"    Supported values: {supported}")

    if hvac_info["switches"]:
        print("\nSwitch/Control Status:")
        for item in hvac_info["switches"]:
            for attr_name, attr_data in item["attributes"].items():
                value = attr_data.get("value")
                print(f"  [{item['component']}] {item['capability']}.{attr_name}: {value}")

    if hvac_info["power"]:
        print("\nPower/Energy Metrics:")
        for item in hvac_info["power"]:
            for attr_name, attr_data in item["attributes"].items():
                value = attr_data.get("value")
                unit = attr_data.get("unit", "")
                if isinstance(value, dict):
                    print(f"  [{item['component']}] {item['capability']}.{attr_name}:")
                    for k, v in value.items():
                        print(f"    {k}: {v}")
                else:
                    print(f"  [{item['component']}] {item['capability']}.{attr_name}: {value}{unit}")


def print_fsv_settings(status: dict):
    """Print Samsung EHS FSV (Field Service Value) settings with descriptions."""
    if not HAS_FSV_SETTINGS:
        print("\nNote: FSV settings lookup not available. Run from the smartthings directory.")
        return

    components = status.get("components", {})

    # Look for FSV settings in any component
    fsv_data = None
    for comp_name, capabilities in components.items():
        if "samsungce.ehsFsvSettings" in capabilities:
            fsv_attr = capabilities["samsungce.ehsFsvSettings"]
            fsv_data = fsv_attr.get("fsvSettings", {}).get("value", [])
            break

    if not fsv_data:
        return

    print(f"\n{'='*80}")
    print("Samsung EHS Field Service Values (FSV Settings)")
    print(f"{'='*80}")

    # Group by category
    categories = {}
    unknown = []

    for item in fsv_data:
        fsv_id = str(item.get("id", ""))
        info = get_fsv_info(fsv_id) if HAS_FSV_SETTINGS else None

        if info:
            category = info.get("category", "Other")
            if category not in categories:
                categories[category] = []
            categories[category].append((fsv_id, item, info))
        else:
            unknown.append((fsv_id, item))

    # Print by category
    for category in ["Temperature Limits", "Weather Compensation", "Control Mode", "DHW Settings", "System Settings"]:
        if category not in categories:
            continue

        items = categories[category]
        print(f"\n{category}")
        print("-" * 80)

        for fsv_id, item, info in sorted(items, key=lambda x: x[0]):
            value = item.get("value", "N/A")
            min_val = item.get("minValue", "")
            max_val = item.get("maxValue", "")
            unit = info.get("unit", "")
            temp_unit = item.get("temperatureUnit", "")

            # Use the item's temperature unit if available
            if temp_unit:
                unit = f"°{temp_unit}"

            name = info["name"]

            # Check for value mapping
            if "values" in info and value in info["values"]:
                value_str = f"{value} = {info['values'][value]}"
            else:
                value_str = f"{value}{unit}"

            range_str = f"(range: {min_val}-{max_val}{unit})" if min_val != "" else ""

            print(f"  FSV {fsv_id}: {name}")
            print(f"           Value: {value_str} {range_str}")

    # Print unknown settings
    if unknown:
        print(f"\nOther/Unknown Settings")
        print("-" * 80)
        for fsv_id, item in sorted(unknown, key=lambda x: x[0]):
            value = item.get("value", "N/A")
            min_val = item.get("minValue", "")
            max_val = item.get("maxValue", "")
            temp_unit = item.get("temperatureUnit", "")
            unit = f"°{temp_unit}" if temp_unit else ""
            range_str = f"(range: {min_val}-{max_val}{unit})" if min_val != "" else ""
            print(f"  FSV {fsv_id}: {value}{unit} {range_str}")


def find_heat_pump_devices(devices: list) -> list:
    """Find devices that are likely heat pumps or HVAC units."""
    hvac_keywords = ["heat", "pump", "hvac", "climate", "thermostat", "air",
                     "conditioning", "ehs", "ashp", "ac"]
    hvac_capabilities = ["thermostatMode", "airConditionerMode", "thermostatCoolingSetpoint",
                         "thermostatHeatingSetpoint", "temperatureMeasurement"]

    found = []
    for device in devices:
        name = (device.get("label", "") + device.get("name", "")).lower()
        manufacturer = device.get("manufacturerName", "").lower()

        # Check name/manufacturer
        if any(kw in name for kw in hvac_keywords) or "samsung" in manufacturer:
            found.append(device)
            continue

        # Check capabilities
        for component in device.get("components", []):
            caps = [c.get("id", "") for c in component.get("capabilities", [])]
            if any(hc in caps for hc in hvac_capabilities):
                found.append(device)
                break

    return found


def main():
    parser = argparse.ArgumentParser(
        description="Discover SmartThings devices and their capabilities"
    )
    parser.add_argument(
        "--device-id", "-d",
        help="Show detailed info for a specific device ID"
    )
    parser.add_argument(
        "--json", "-j",
        action="store_true",
        help="Output raw JSON instead of formatted text"
    )
    parser.add_argument(
        "--find-hvac",
        action="store_true",
        help="Only show devices that appear to be HVAC/heat pump units"
    )
    parser.add_argument(
        "--all-status",
        action="store_true",
        help="Show status for all devices (may be slow)"
    )

    args = parser.parse_args()
    token = get_token()

    if args.device_id:
        # Show detailed info for a specific device
        device = get_device(token, args.device_id)
        status = get_device_status(token, args.device_id)

        if args.json:
            print(json.dumps({
                "device": device,
                "status": status
            }, indent=2))
        else:
            print_device_summary(device)
            print_device_capabilities(device)
            print_device_status(status)

            # Show HVAC-specific summary
            hvac_info = discover_hvac_controls(device, status)
            if any(hvac_info.values()):
                print_hvac_summary(hvac_info)

            # Show FSV settings for Samsung EHS devices
            print_fsv_settings(status)

            # Try to get health status
            try:
                health = get_device_health(token, args.device_id)
                print(f"\nDevice Health: {health.get('state', 'Unknown')}")
            except:
                pass
    else:
        # List all devices
        devices = list_devices(token)

        if args.find_hvac:
            devices = find_heat_pump_devices(devices)
            print(f"Found {len(devices)} HVAC/heat pump device(s)")

        if args.json:
            print(json.dumps(devices, indent=2))
        else:
            print(f"Found {len(devices)} device(s)\n")

            for device in devices:
                print_device_summary(device)
                print_device_capabilities(device)

                if args.all_status:
                    try:
                        status = get_device_status(token, device["deviceId"])
                        print_device_status(status)
                    except Exception as e:
                        print(f"  Error getting status: {e}")

                print()

        # Hint about heat pump detection
        if not args.find_hvac and not args.json:
            hvac_devices = find_heat_pump_devices(devices)
            if hvac_devices:
                print(f"\nTip: Found {len(hvac_devices)} potential HVAC device(s).")
                print("Run with --find-hvac to filter, or use --device-id <ID> for details.")


if __name__ == "__main__":
    main()
