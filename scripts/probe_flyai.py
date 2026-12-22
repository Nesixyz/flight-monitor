"""Diagnostic: try several spellings / parameter combinations of one flyai search and record what the API says.
Writes state/probe.json. Used from the workflow (probe input); never part of the normal monitor run."""
import json, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("MANUAL_RUN", "1")
import monitor  # noqa: E402

date = os.environ.get("PROBE_DATE", "2027-03-28")
variants = [
    ("PAR", "YMQ", None), ("PAR", "YUL", None), ("CDG", "YUL", None),
    ("巴黎", "蒙特利尔", None), ("Paris", "Montreal", None),
    ("PAR", "YMQ", "30000"), ("PAR", "SHA", None),   # SHA = control: known to work
]
out = []
for o, d, mp in variants:
    cmd = monitor.get_flyai_cmd() + ["search-flight", "--origin", o, "--destination", d, "--dep-date", date]
    if mp:
        cmd += ["--max-price", mp]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=str(ROOT))
        try:
            j = json.loads(p.stdout)
            items = (j.get("data") or {}).get("itemList") or []
            rec = {"status": j.get("status"), "message": (j.get("message") or "")[:200], "items": len(items)}
            if items:
                sg = items[0]["journeys"][0]["segments"]
                rec["first"] = {"price": items[0].get("ticketPrice"), "airline": sg[0].get("marketingTransportName"),
                                "no": sg[0].get("marketingTransportNo"), "route": f'{sg[0].get("depCityCode")}>{sg[-1].get("arrCityCode")}',
                                "segments": len(sg)}
        except Exception:
            rec = {"raw_stdout": p.stdout[:200], "stderr": p.stderr[:200], "rc": p.returncode}
    except Exception as e:
        rec = {"error": str(e)}
    out.append({"origin": o, "destination": d, "max_price": mp, "date": date, **rec})
    time.sleep(6)
(ROOT / "state").mkdir(exist_ok=True)
(ROOT / "state" / "probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
