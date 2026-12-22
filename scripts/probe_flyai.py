"""Diagnostic: try several spellings / parameter combinations of one flyai search and record what the API says.
Writes state/probe.json. Used from the workflow (probe input); never part of the normal monitor run."""
import json, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("MANUAL_RUN", "1")
import monitor  # noqa: E402

V = [  # (label, extra args)
    ("RT PAR>YUL 3/29-5/31 (app dates)", ["--origin", "PAR", "--destination", "YUL", "--dep-date", "2027-03-29", "--back-date", "2027-05-31"]),
    ("RT CDG>YUL 3/29-5/31", ["--origin", "CDG", "--destination", "YUL", "--dep-date", "2027-03-29", "--back-date", "2027-05-31"]),
    ("RT PAR>YMQ 3/29-5/31", ["--origin", "PAR", "--destination", "YMQ", "--dep-date", "2027-03-29", "--back-date", "2027-05-31"]),
    ("OW PAR>YUL 3/29", ["--origin", "PAR", "--destination", "YUL", "--dep-date", "2027-03-29"]),
    ("OW PAR>YUL 3/29 direct", ["--origin", "PAR", "--destination", "YUL", "--dep-date", "2027-03-29", "--journey-type", "1"]),
    ("OW PAR>YUL 2027-01-20", ["--origin", "PAR", "--destination", "YUL", "--dep-date", "2027-01-20"]),
    ("OW PAR>YUL 2027-02-20", ["--origin", "PAR", "--destination", "YUL", "--dep-date", "2027-02-20"]),
    ("RANGE PAR>YUL 3/27-3/31", ["--origin", "PAR", "--destination", "YUL", "--dep-date-start", "2027-03-27", "--dep-date-end", "2027-03-31"]),
    ("CONTROL OW PAR>SHA 3/29", ["--origin", "PAR", "--destination", "SHA", "--dep-date", "2027-03-29"]),
    ("CONTROL OW PAR>SHA 2027-01-20", ["--origin", "PAR", "--destination", "SHA", "--dep-date", "2027-01-20"]),
]
out = []
for label, args in V:
    cmd = monitor.get_flyai_cmd() + ["search-flight"] + args
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=str(ROOT))
        try:
            j = json.loads(p.stdout)
            items = (j.get("data") or {}).get("itemList") or []
            rec = {"status": j.get("status"), "message": (j.get("message") or "")[:160], "items": len(items)}
            if items:
                rec["keys"] = sorted(items[0].keys())
                rec["samples"] = []
                for it in items[:3]:
                    jn = it["journeys"]
                    legs = []
                    for jj in jn:
                        sg = jj["segments"]
                        legs.append(f'{sg[0].get("depDateTime","")[:16]} {sg[0].get("marketingTransportName")}{sg[0].get("marketingTransportNo")} {sg[0].get("depCityCode")}>{sg[-1].get("arrCityCode")} x{len(sg)}')
                    rec["samples"].append({"price": it.get("ticketPrice"), "legs": legs})
        except Exception:
            rec = {"raw_stdout": p.stdout[:200], "stderr": p.stderr[:200], "rc": p.returncode}
    except Exception as e:
        rec = {"error": str(e)}
    out.append({"probe": label, **rec})
    time.sleep(6)
(ROOT / "state").mkdir(exist_ok=True)
(ROOT / "state" / "probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
