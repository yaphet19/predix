"""predix command line.  `predix dashboard` | `predix check <chain> <address>` | `predix health`"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else "help"
    if cmd == "dashboard":
        app = Path(__file__).with_name("dashboard") / "app.py"
        return subprocess.call([sys.executable, "-m", "streamlit", "run", str(app), *argv[1:]])
    if cmd == "check" and len(argv) == 3:
        from .safety.checks import fetch_facts, verdict
        facts = fetch_facts(argv[1], argv[2])
        v = verdict(facts)
        print(f"{v.verdict}  score={v.score}  symbol={facts.get('symbol')}")
        for x in v.fails: print("  FAIL:", x)
        for x in v.warns: print("  WARN:", x)
        for x in v.unknown: print("  UNKNOWN:", x)
        return 0 if v.verdict != "FAIL" else 2
    if cmd == "health":
        from .dashboard.views.health import PROBES, _probe
        for row in PROBES:
            r = _probe(row)
            print(f"{r['status']:<5} {r['latency_ms']:>5}ms  {r['source']}")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
