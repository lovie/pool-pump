# pool-pump

Claude Code skill for controlling a Peraqua / InverterLife pool heat pump via the Tuya cloud API.

## What it does

- Check heat pump status (power, water temp, target temp, ambient)
- Read water temperature
- Turn the pump on or off
- Handles one-time Tuya app account linking automatically

## Usage

```
/pool-pump          → full status
/pool-pump temp     → water temperature only
/pool-pump on       → turn on
/pool-pump off      → turn off
```

## Install

```bash
bash install.sh
```

This copies the skill into `~/.claude/skills/pool-pump/` and the controller script into `~/Documents/claude/pool_pump.py`.

## Setup

You need a Tuya IoT Platform project with:
- **Access ID** and **Access Secret** (from platform.tuya.com → your project → Overview)
- **Device ID** (from your InverterLife app → device → settings → Device Information)
- **Region**: `eu` (Central Europe Data Center)

Edit `skills-pool-pump/pool_pump.py` and fill in the three credentials before installing.

The first time you run `/pool-pump`, if the Tuya app account isn't linked yet the skill will generate a QR code and walk you through the one-time authorisation scan.

## Files

| File | Purpose |
|------|---------|
| `skills-pool-pump/skill.md` | Claude Code skill definition |
| `skills-pool-pump/pool_pump.py` | Python controller script (tinytuya) |
| `install.sh` | Installs skill + script to correct locations |

## Requirements

- Python 3.7+
- `tinytuya` (`pip install tinytuya`)
- If on Python 3.7: `pip install "urllib3<2"` (OpenSSL compatibility fix)
