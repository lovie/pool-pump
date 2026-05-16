#!/usr/bin/env python3
"""
Peraqua / InverterLife pool heat pump controller via Tuya cloud.
Usage:
  python pool_pump.py status
  python pool_pump.py on
  python pool_pump.py off
  python pool_pump.py temp
"""
import sys
import json
import tinytuya

# --- Config (fill in after Tuya setup) ---
ACCESS_ID     = "YOUR_ACCESS_ID"
ACCESS_SECRET = "YOUR_ACCESS_SECRET"
DEVICE_ID     = "YOUR_DEVICE_ID"
REGION        = "eu"   # Central Europe data centre
# -----------------------------------------

def get_device():
    cloud = tinytuya.Cloud(
        apiRegion=REGION,
        apiKey=ACCESS_ID,
        apiSecret=ACCESS_SECRET,
    )
    return cloud

def get_status():
    cloud = get_device()
    result = cloud.getstatus(DEVICE_ID)
    if "result" not in result:
        print(f"Error: {result}")
        return None
    dps = {item["code"]: item["value"] for item in result["result"]}
    return dps

def print_status():
    dps = get_status()
    if not dps:
        return
    print("\n=== Pool Heat Pump Status ===")
    print(f"Power:       {'ON' if dps.get('switch', False) else 'OFF'}")
    # Common Tuya DP codes for pool heat pumps
    inlet  = dps.get("inlet_water_temp") or dps.get("temp_current")
    outlet = dps.get("outlet_water_temp")
    target = dps.get("temp_set") or dps.get("temperature_set")
    ambient = dps.get("air_temp")
    if inlet:   print(f"Inlet temp:  {inlet}°C")
    if outlet:  print(f"Outlet temp: {outlet}°C")
    if target:  print(f"Target temp: {target}°C")
    if ambient: print(f"Ambient:     {ambient}°C")
    mode = dps.get("mode")
    if mode: print(f"Mode:        {mode}")
    print("\nRaw DPs:", json.dumps(dps, indent=2))

def set_power(on: bool):
    cloud = get_device()
    result = cloud.sendcommand(DEVICE_ID, [{"code": "switch", "value": on}])
    if result.get("success"):
        print(f"Heat pump turned {'ON' if on else 'OFF'} ✓")
    else:
        print(f"Command failed: {result}")

if __name__ == "__main__":
    cmd = sys.argv[1].lower() if len(sys.argv) > 1 else "status"
    if cmd == "status":
        print_status()
    elif cmd == "on":
        set_power(True)
    elif cmd == "off":
        set_power(False)
    elif cmd == "temp":
        dps = get_status()
        if dps:
            t = dps.get("inlet_water_temp") or dps.get("temp_current") or dps.get("T1")
            print(f"Water temp: {t}°C" if t else f"All readings: {dps}")
    else:
        print(f"Unknown command: {cmd}. Use: status | on | off | temp")
