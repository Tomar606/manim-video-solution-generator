import sys
from pathlib import Path

# The tools are plain scripts that import each other by name (retime_lines does
# `from align import ...`), so tests import them the same way.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
