#!/usr/bin/env python3
"""
SmartThings Heat Pump Monitor

Continuously monitors a heat pump device and reports metrics.
Can output to console, JSON lines, or CSV format.

Usage:
    python smartthings_monitor.py <device-id> [--interval 60] [--format csv|json|text]
"""

import os
import sys
import json
import time
import argparse
from pathlib import Path
from datetime import datetime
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

    print("Error: No token found.", file=sys.stderr)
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
        with urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode())
    except HTTPError as e:
        raise Exception(f"API Error: {e.code} {e.reason}")
    except URLError as e:
        raise Exception(f"Network Error: {e.reason}")


def get_device_status(token: str, device_id: str) -> dict:
    """Get the current status of all device capabilities."""
    return api_request(f"/devices/{device_id}/status", token)


def extract_metrics(status: dict) -> dict:
    """Extract key metrics from device status."""
    metrics = {
        "timestamp": datetime.now().isoformat(),
        "temperatures": {},
        "setpoints": {},
        "modes": {},
        "switches": {},
        "power": {},
    }

    components = status.get("components", {})

    for comp_name, capabilities in components.items():
        prefix = "" if comp_name == "main" else f"{comp_name}."

        for cap_name, attributes in capabilities.items():
            for attr_name, attr_data in attributes.items():
                value = attr_data.get("value")
                unit = attr_data.get("unit", "")
                key = f"{prefix}{cap_name}.{attr_name}"

                # Categorize the metric
                if "temperature" in cap_name.lower() or "temperature" in attr_name.lower():
                    if value is not None:
                        metrics["temperatures"][key] = {"value": value, "unit": unit}
                elif "setpoint" in cap_name.lower() or "setpoint" in attr_name.lower():
                    if value is not None:
                        metrics["setpoints"][key] = {"value": value, "unit": unit}
                elif "mode" in cap_name.lower() or "mode" in attr_name.lower():
                    if value is not None:
                        metrics["modes"][key] = value
                elif cap_name == "switch" or "switch" in attr_name.lower():
                    if value is not None:
                        metrics["switches"][key] = value
                elif "power" in cap_name.lower() or "energy" in cap_name.lower():
                    if value is not None:
                        if isinstance(value, dict):
                            for k, v in value.items():
                                metrics["power"][f"{key}.{k}"] = v
                        else:
                            metrics["power"][key] = {"value": value, "unit": unit}

    return metrics


def flatten_metrics(metrics: dict) -> dict:
    """Flatten metrics into a single-level dict for CSV output."""
    flat = {"timestamp": metrics["timestamp"]}

    for category in ["temperatures", "setpoints", "modes", "switches", "power"]:
        for key, value in metrics.get(category, {}).items():
            if isinstance(value, dict):
                flat[key] = value.get("value")
                if value.get("unit"):
                    flat[f"{key}_unit"] = value.get("unit")
            else:
                flat[key] = value

    return flat


def print_text_output(metrics: dict):
    """Print metrics in human-readable format."""
    print(f"\n[{metrics['timestamp']}]")

    if metrics["switches"]:
        print("  Switches:")
        for k, v in metrics["switches"].items():
            print(f"    {k}: {v}")

    if metrics["modes"]:
        print("  Modes:")
        for k, v in metrics["modes"].items():
            print(f"    {k}: {v}")

    if metrics["temperatures"]:
        print("  Temperatures:")
        for k, v in metrics["temperatures"].items():
            print(f"    {k}: {v['value']}{v.get('unit', '')}")

    if metrics["setpoints"]:
        print("  Setpoints:")
        for k, v in metrics["setpoints"].items():
            print(f"    {k}: {v['value']}{v.get('unit', '')}")

    if metrics["power"]:
        print("  Power/Energy:")
        for k, v in metrics["power"].items():
            if isinstance(v, dict):
                print(f"    {k}: {v['value']}{v.get('unit', '')}")
            else:
                print(f"    {k}: {v}")


def print_json_output(metrics: dict):
    """Print metrics as JSON line."""
    print(json.dumps(metrics))


def print_csv_header(metrics: dict):
    """Print CSV header based on first metrics."""
    flat = flatten_metrics(metrics)
    print(",".join(flat.keys()))


def print_csv_output(metrics: dict):
    """Print metrics as CSV line."""
    flat = flatten_metrics(metrics)
    values = [str(v) if v is not None else "" for v in flat.values()]
    print(",".join(values))


def main():
    parser = argparse.ArgumentParser(
        description="Monitor SmartThings heat pump metrics"
    )
    parser.add_argument(
        "device_id",
        help="The device ID to monitor"
    )
    parser.add_argument(
        "--interval", "-i",
        type=int,
        default=60,
        help="Polling interval in seconds (default: 60)"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["text", "json", "csv"],
        default="text",
        help="Output format (default: text)"
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Only poll once and exit"
    )

    args = parser.parse_args()
    token = get_token()

    first_run = True

    while True:
        try:
            status = get_device_status(token, args.device_id)
            metrics = extract_metrics(status)

            if args.format == "text":
                print_text_output(metrics)
            elif args.format == "json":
                print_json_output(metrics)
            elif args.format == "csv":
                if first_run:
                    print_csv_header(metrics)
                print_csv_output(metrics)

            sys.stdout.flush()
            first_run = False

            if args.once:
                break

            time.sleep(args.interval)

        except KeyboardInterrupt:
            print("\nMonitoring stopped.", file=sys.stderr)
            break
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            if args.once:
                sys.exit(1)
            time.sleep(args.interval)


if __name__ == "__main__":
    main()
