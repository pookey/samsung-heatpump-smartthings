#!/usr/bin/env python3
"""
SmartThings Device Control Tool

Send commands to SmartThings devices.

Usage:
    python smartthings_control.py <device-id> <capability> <command> [args...]

Examples:
    # Turn device on/off
    python smartthings_control.py abc123 switch on
    python smartthings_control.py abc123 switch off

    # Set thermostat cooling setpoint
    python smartthings_control.py abc123 thermostatCoolingSetpoint setCoolingSetpoint 22

    # Set air conditioner mode
    python smartthings_control.py abc123 airConditionerMode setAirConditionerMode heat
"""

import os
import sys
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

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
    sys.exit(1)


def send_command(token: str, device_id: str, capability: str, command: str,
                 args: list = None, component: str = "main") -> dict:
    """Send a command to a device."""
    url = f"{API_BASE}/devices/{device_id}/commands"

    command_body = {
        "component": component,
        "capability": capability,
        "command": command,
    }
    if args:
        # Try to parse args as JSON types (numbers, booleans, etc.)
        parsed_args = []
        for arg in args:
            try:
                parsed_args.append(json.loads(arg))
            except json.JSONDecodeError:
                parsed_args.append(arg)
        command_body["arguments"] = parsed_args

    payload = json.dumps({"commands": [command_body]}).encode()

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    req = Request(url, data=payload, headers=headers, method="POST")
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


def print_common_commands():
    """Print common HVAC commands."""
    print("""
Common HVAC Commands:
---------------------

Switch:
  switch on                    - Turn device on
  switch off                   - Turn device off

Thermostat Mode:
  thermostatMode setThermostatMode heat
  thermostatMode setThermostatMode cool
  thermostatMode setThermostatMode auto
  thermostatMode setThermostatMode off

Air Conditioner Mode:
  airConditionerMode setAirConditionerMode heat
  airConditionerMode setAirConditionerMode cool
  airConditionerMode setAirConditionerMode auto
  airConditionerMode setAirConditionerMode dry
  airConditionerMode setAirConditionerMode wind

Setpoints:
  thermostatCoolingSetpoint setCoolingSetpoint 22
  thermostatHeatingSetpoint setHeatingSetpoint 20

Fan Mode:
  thermostatFanMode setThermostatFanMode auto
  thermostatFanMode setThermostatFanMode on
  airConditionerFanMode setFanMode auto
  airConditionerFanMode setFanMode low
  airConditionerFanMode setFanMode medium
  airConditionerFanMode setFanMode high

Note: Available commands depend on your specific device.
Use smartthings_discover.py to see your device's capabilities.
""")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print_common_commands()
        sys.exit(1)

    if sys.argv[1] in ["-h", "--help", "help"]:
        print(__doc__)
        print_common_commands()
        sys.exit(0)

    if len(sys.argv) < 4:
        print("Error: Not enough arguments")
        print("Usage: smartthings_control.py <device-id> <capability> <command> [args...]")
        print("\nUse --help for more information")
        sys.exit(1)

    device_id = sys.argv[1]
    capability = sys.argv[2]
    command = sys.argv[3]
    args = sys.argv[4:] if len(sys.argv) > 4 else None

    # Check for component specification (format: component:capability)
    component = "main"
    if ":" in capability:
        component, capability = capability.split(":", 1)

    token = get_token()

    print(f"Sending command to device {device_id}:")
    print(f"  Component: {component}")
    print(f"  Capability: {capability}")
    print(f"  Command: {command}")
    if args:
        print(f"  Arguments: {args}")

    result = send_command(token, device_id, capability, command, args, component)

    print(f"\nResult: {json.dumps(result, indent=2)}")


if __name__ == "__main__":
    main()
