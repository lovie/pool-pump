#!/usr/bin/env bash
set -e

SKILL_DIR="$HOME/.claude/skills/pool-pump"
SCRIPT_DIR="$HOME/Documents/claude"

echo "Installing pool-pump skill..."

# Create skill directory and copy skill definition
mkdir -p "$SKILL_DIR"
cp skills-pool-pump/skill.md "$SKILL_DIR/skill.md"
echo "  ✓ Skill installed → $SKILL_DIR/skill.md"

# Copy controller script
mkdir -p "$SCRIPT_DIR"
cp skills-pool-pump/pool_pump.py "$SCRIPT_DIR/pool_pump.py"
echo "  ✓ Script installed → $SCRIPT_DIR/pool_pump.py"

# Check tinytuya
if ! python3 -c "import tinytuya" 2>/dev/null; then
  echo ""
  echo "  Installing tinytuya..."
  pip install tinytuya
  # Fix urllib3 compatibility on Python 3.7
  python3 -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" || pip install "urllib3<2"
fi

echo ""
echo "Done. Edit $SCRIPT_DIR/pool_pump.py to add your Tuya credentials, then run /pool-pump"
