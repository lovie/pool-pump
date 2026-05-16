---
name: pool-pump
description: >
  Controls the Peraqua / InverterLife pool heat pump via Tuya cloud API.
  Checks status, reads water temperature, and turns the pump on or off.
  If the Tuya app account hasn't been linked yet, runs the one-time QR
  authorisation flow automatically.
user-invocable: true
allowed-tools: Bash, Read, Write, Edit, mcp__playwright__browser_navigate, mcp__playwright__browser_evaluate, mcp__playwright__browser_take_screenshot, mcp__plugin_telegram_telegram__reply
---

# Pool Pump Controller

**Goal:** Run the requested pool pump command (status / on / off / temp) via the Tuya cloud API. Handle the one-time app-account linking automatically if not yet done.

Script: `~/Documents/claude/pool_pump.py`
Credentials: already embedded in the script.
Device ID: `26474800483fda40704a`
Tuya project: Pool Pump — Central Europe Data Center

---

## Step 1 — Parse the command

Read the user's invocation argument. Supported commands:

| Argument | Action |
|----------|--------|
| `status` (default) | Show power state + all temperatures |
| `temp` | Show water temperature only |
| `on` | Turn the heat pump ON |
| `off` | Turn the heat pump OFF |

If no argument given, default to `status`.

---

## Step 2 — Run the command

```bash
python3 ~/Documents/claude/pool_pump.py <command>
```

Capture stdout and stderr. Suppress the `CryptographyDeprecationWarning` line (Python 3.7 noise, not an error).

---

## Step 3 — Check for auth error

If the output contains `'code': 1106` or `permission deny`, the Tuya app account is not yet linked to the project. Proceed to **Step 4 — Link app account**. Otherwise skip to **Step 5**.

---

## Step 4 — Link app account (one-time setup)

This only runs if Step 3 detected a 1106 permission error.

### 4a — Load Playwright tools

Load via ToolSearch: `select:mcp__playwright__browser_navigate,mcp__playwright__browser_evaluate,mcp__playwright__browser_take_screenshot`

### 4b — Navigate to Devices tab

```
navigate: https://eu.platform.tuya.com/cloud/basic?id=p1778943848505yk5gqr&toptab=related&region=EU&deviceTab=4
```

If not logged in, tell the user: *"The Tuya developer portal needs a login. Open platform.tuya.com in a browser and log in, then say 'retry'."*

### 4c — Open the QR dialog

Click "Add App Account" button, then click "Tuya App Account Authorization" from the dropdown:

```javascript
// Click Add App Account
document.querySelectorAll('button').find(b => b.innerText.includes('Add')).click()

// Wait ~500ms, then click the menu item
const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT);
let node;
while (node = walker.nextNode()) {
  if (node.children.length === 0 && node.textContent.trim() === 'Tuya App Account Authorization') {
    node.click(); break;
  }
}
```

### 4d — Extract and send QR code

Extract the canvas QR code as a PNG and send it to Telegram (chat_id 8705108855) with instructions:

> "Scan this QR within 60 seconds:
> 1. Open InverterLife app → Me tab → tap the scan icon (top right)
> 2. Scan this code
> If InverterLife has no scan icon, try the SmartLife app with the same login."

Wait for the user to confirm they've scanned it (via Telegram reply or Claude Code message).

### 4e — Verify and retry

After confirmation, re-run:
```bash
python3 ~/Documents/claude/pool_pump.py status
```

If still 1106, tell the user the scan didn't register and ask them to try again. If successful, continue to Step 5.

---

## Step 5 — Format and report output

Parse the output and present it clearly:

**For `status`:**
```
🏊 Pool Heat Pump
Power: ON / OFF
Water in:  XX°C
Water out: XX°C
Target:    XX°C
Ambient:   XX°C
Mode: [mode if available]
```

**For `temp`:**
```
🌡️ Pool water temp: XX°C
```

**For `on` / `off`:**
```
✅ Heat pump turned ON / OFF
```

If any DP codes come back with unexpected names, show them under "Raw readings:" so the user can see what the device is reporting.

**If the device is offline** (Tuya returns `online: false` or no data for temperature DPs), say:
> "Device appears offline — check the pump has power and the InverterLife app shows it connected."

---

## Notes

- The script uses tinytuya Cloud API (Python 3.7, EU region).
- Known DP codes for this device type: `switch`, `inlet_water_temp`, `outlet_water_temp`, `temp_set`, `air_temp`, `mode`. If the device uses different codes they'll appear in the raw output.
- The pool pump model is a Peraqua InverterLife heat pump (Tuya-based).
- Credentials are stored directly in `~/Documents/claude/pool_pump.py` — do not print them in output.
