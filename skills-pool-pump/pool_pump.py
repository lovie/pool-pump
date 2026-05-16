#!/usr/bin/env python3
"""
Peraqua / InverterLife pool heat pump controller via Tuya cloud.

Usage:
  python pool_pump.py status   — power state + all temperatures
  python pool_pump.py temp     — water temperature only
  python pool_pump.py on       — turn pump ON
  python pool_pump.py off      — turn pump OFF

Config: ~/.config/pool-pump/config.json
"""
import sys
import json
import os
import tinytuya

CONFIG_PATH = os.path.expanduser("~/.config/pool-pump/config.json")


def load_config():
    if not os.path.exists(CONFIG_PATH):
        print(f"Config not found: {CONFIG_PATH}")
        print("Copy config.example.json to ~/.config/pool-pump/config.json and fill in your credentials.")
        sys.exit(1)
    with open(CONFIG_PATH) as f:
        return json.load(f)


def get_cloud(cfg):
    return tinytuya.Cloud(
        apiRegion=cfg["tuya_region"],
        apiKey=cfg["tuya_access_id"],
        apiSecret=cfg["tuya_access_secret"],
    )


def get_status(cfg):
    cloud = get_cloud(cfg)
    result = cloud.getstatus(cfg["tuya_device_id"])
    if "result" not in result:
        print(f"Error: {result}")
        return None
    return {item["code"]: item["value"] for item in result["result"]}


def print_status(cfg):
    dps = get_status(cfg)
    if not dps:
        return
    print("\n=== Pool Heat Pump Status ===")
    print(f"Power:     {'ON' if dps.get('switch', False) else 'OFF'}")
    inlet   = dps.get("inlet_water_temp") or dps.get("temp_current")
    outlet  = dps.get("outlet_water_temp")
    target  = dps.get("temp_set") or dps.get("temperature_set")
    ambient = dps.get("air_temp")
    if inlet:   print(f"Water in:  {inlet}°C")
    if outlet:  print(f"Water out: {outlet}°C")
    if target:  print(f"Target:    {target}°C")
    if ambient: print(f"Ambient:   {ambient}°C")
    mode = dps.get("mode")
    if mode:    print(f"Mode:      {mode}")
    print("\nRaw DPs:", json.dumps(dps, indent=2))


def set_power(cfg, on: bool):
    cloud = get_cloud(cfg)
    result = cloud.sendcommand(cfg["tuya_device_id"], [{"code": "switch", "value": on}])
    if result.get("success"):
        print(f"Heat pump turned {'ON' if on else 'OFF'} ✓")
    else:
        print(f"Command failed: {result}")


if __name__ == "__main__":
    cfg = load_config()
    cmd = sys.argv[1].lower() if len(sys.argv) > 1 else "status"

    if cmd == "status":
        print_status(cfg)
    elif cmd == "temp":
        dps = get_status(cfg)
        if dps:
            t = dps.get("inlet_water_temp") or dps.get("temp_current") or dps.get("T1")
            print(f"Water temp: {t}°C" if t else f"All readings: {dps}")
    elif cmd == "on":
        set_power(cfg, True)
    elif cmd == "off":
        set_power(cfg, False)
    else:
        print(f"Unknown command: {cmd}. Use: status | temp | on | off")
        sys.exit(1)
