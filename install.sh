#!/usr/bin/env bash
# Pool Pump skill installer
#
# Usage:
#   bash install.sh                          # auto-detect agent
#   bash install.sh --skills-dir ~/.claude/skills   # Claude Code
#   bash install.sh --skills-dir ~/.openclaw/skills # OpenClaw

set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

# Parse --skills-dir argument
SKILLS_DIR=""
while [[ $# -gt 0 ]]; do
  case $1 in
    --skills-dir) SKILLS_DIR="$2"; shift 2 ;;
    *) echo "Unknown argument: $1"; exit 1 ;;
  esac
done

# Auto-detect if not specified
if [[ -z "$SKILLS_DIR" ]]; then
  if [[ -d "$HOME/.claude/skills" ]]; then
    SKILLS_DIR="$HOME/.claude/skills"
    echo "Detected Claude Code — installing to $SKILLS_DIR"
  elif [[ -d "$HOME/.openclaw/skills" ]]; then
    SKILLS_DIR="$HOME/.openclaw/skills"
    echo "Detected OpenClaw — installing to $SKILLS_DIR"
  else
    SKILLS_DIR="$HOME/.claude/skills"
    echo "No agent detected — defaulting to $SKILLS_DIR"
  fi
fi

mkdir -p "$SKILLS_DIR"

echo "Installing pool-pump skill..."
cp -r "$REPO_DIR/skills-pool-pump" "$SKILLS_DIR/pool-pump"
echo "  ✓ Skill installed → $SKILLS_DIR/pool-pump"

# Config setup
CONFIG_DIR="$HOME/.config/pool-pump"
CONFIG_FILE="$CONFIG_DIR/config.json"
mkdir -p "$CONFIG_DIR"

if [[ ! -f "$CONFIG_FILE" ]]; then
  cp "$REPO_DIR/pool-pump-config.example.json" "$CONFIG_FILE"
  echo "  ✓ Config template copied → $CONFIG_FILE"
  echo ""
  echo "⚠️  Edit $CONFIG_FILE and fill in your Tuya credentials before using the skill."
else
  echo "  ℹ️  Config already exists at $CONFIG_FILE — not overwritten."
fi

# Check tinytuya
if ! python3 -c "import tinytuya" 2>/dev/null; then
  echo ""
  echo "  Installing tinytuya..."
  pip install tinytuya
  # Python 3.7 requires urllib3 <2 for OpenSSL 1.1.0 compatibility
  python3 -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" 2>/dev/null || pip install "urllib3<2"
fi

echo ""
echo "✅ Done. Next steps:"
echo "   1. Edit $CONFIG_FILE — add your Access ID, Secret, Device ID, and Project ID"
echo "   2. Run: /pool-pump"
