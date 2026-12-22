import sys
from pathlib import Path

GUIDES = Path(__file__).resolve().parents[2] / ".opencode/skills/engineering-craft/references/checkpickerupper"
for scripts in GUIDES.glob("*/scripts"):
    sys.path.insert(0, str(scripts))
