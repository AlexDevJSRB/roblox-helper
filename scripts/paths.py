from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTORY = ROOT / "GameFactory"
LIBRARY = FACTORY / "RobloxLibrary"
MARKET = LIBRARY / "market"
SCOUT = FACTORY / "DesignLibrary/scout"
SNAPSHOTS = SCOUT / "snapshots"
HISTORY = SNAPSHOTS / "rowatcher"
