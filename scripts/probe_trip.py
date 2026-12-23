"""Diagnostic: call Trip.com's public MCP endpoint (search_flights) and record what it returns.
Standard library only (MCP Streamable HTTP = JSON-RPC over POST). Writes state/trip_probe.json."""
import json, time, urllib.request, urllib.error
from pathlib import Path

URL = "https://ext-agent-api.trip.com/mcp"
ROOT = Path(__file__).resolve().parent.parent
SESSION = {"id": None}
LOG = []


def rpc(method, params=None, notify=False, rid=[0]):
    body = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        body["params"] = params
    if not notify:
        rid[0] += 1
        body["id"] = rid[0]
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
               "User-Agent": "flight-monitor-probe/1.0"}
    if SESSION["id"]:
        headers["Mcp-Session-Id"] = SESSION["id"]
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            sid = r.headers.get("Mcp-Session-Id")
            if sid:
                SESSION["id"] = sid
            raw = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        return {"http_error": e.code, "body": e.read().decode("utf-8", "replace")[:500]}
    except Exception as e:
        return {"error": str(e)}
    if notify or not raw.strip():
        return {"status": status}
    if raw.lstrip().startswith("{"):
        return json.loads(raw)
    for line in raw.splitlines():          # SSE: data: {...}
        if line.startswith("data:"):
            try:
                return json.loads(line[5:].strip())
            except Exception:
                pass
    return {"unparsed": raw[:800]}


out = {"started": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
out["initialize"] = rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                       "clientInfo": {"name": "flight-monitor-probe", "version": "1.0"}})
rpc("notifications/initialized", notify=True)
tl = rpc("tools/list")
out["tools_list"] = tl


def call(label, args):
    time.sleep(6)
    res = rpc("tools/call", {"name": "search_flights", "arguments": args})
    text = json.dumps(res, ensure_ascii=False)
    out.setdefault("calls", []).append({"label": label, "args": args, "response_chars": len(text),
                                        "response": text[:30000]})


head = {"locale": "en-US", "language": "en", "currency": "CNY"}
pax = {"adults": 1, "children": 0, "infants": 0}
call("RT PAR>YMQ app dates 3/29-5/31 nonstop", {
    "head": head, "route": {"departureCity": "PAR", "arrivalCity": "YMQ"},
    "dates": {"departureStart": "2027-03-29", "departureEnd": "2027-03-29", "returnStart": "2027-05-31", "returnEnd": "2027-05-31"},
    "tripType": "RT", "cabin": "Y", "passengers": pax, "limit": 10, "filters": {"nonstopOnly": True}})
call("RT PAR>YMQ window 3/27-3/31 x 5/29-5/31", {
    "head": head, "route": {"departureCity": "PAR", "arrivalCity": "YMQ"},
    "dates": {"departureStart": "2027-03-27", "departureEnd": "2027-03-31", "returnStart": "2027-05-29", "returnEnd": "2027-05-31"},
    "tripType": "RT", "cabin": "Y", "passengers": pax, "limit": 20})
call("CONTROL OW PAR>SHA 2027-01-05..07", {
    "head": head, "route": {"departureCity": "PAR", "arrivalCity": "SHA"},
    "dates": {"departureStart": "2027-01-05", "departureEnd": "2027-01-07"},
    "tripType": "OW", "cabin": "Y", "passengers": pax, "limit": 5})
(ROOT / "state").mkdir(exist_ok=True)
(ROOT / "state" / "trip_probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("done")
