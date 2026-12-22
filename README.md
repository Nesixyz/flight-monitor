# ✈️ Flight Price Monitor

**English** · [中文](README.zh-CN.md) · [Français](README.fr.md)

Automatically tracks flight prices through the Fliggy `flyai-cli` API, pushes WeChat alerts via ServerChan when a cheap fare appears, and publishes a live dashboard on GitHub Pages. Supports one-way and round-trip (with a min/max stay length). All settings live in one JSON file, so changing route or dates needs no code change.

## Features

| Feature | Description |
|---|---|
| 🔍 Full date scan | Queries every date in the configured window, business and economy |
| 🧳 Round-trip pairing | Pairs the cheapest outbound with the cheapest return that satisfies your stay length (nights) |
| 🏷️ Change tracking | Marks 🆕 new / ⬇ drop / ⬆ rise / ❌ no longer matching versus the previous run |
| 📱 WeChat push | Via ServerChan, with a daily push quota per phase; long messages are truncated safely |
| 📊 Dashboard | GitHub Pages page with tables, recommendations and a list of dates that could not be queried |
| 💰 Quota friendly | Three-phase schedule; warns when cumulative API calls pass 4500 (the free grant is 5000) |
| 🔒 Secrets stay out of git | Keys come from environment variables / GitHub Secrets |

## How it works

GitHub Actions cron → `monitor.py` → `flyai search-flight` for each date → filter by price and transfers → diff against `notified.json` → push + `dashboard.html` → state files committed back to the repo.

## Configuration

Copy `config.example.json` to `config.json` for local runs. **In GitHub Actions the workflow copies `config.example.json` over `config.json` on every run, so edit `config.example.json` to change the cloud configuration.**

```jsonc
{
  "origin": "PAR",              // IATA city code (city code covers all airports)
  "destination": "SHA",
  "origin_name": "Paris",       // display names
  "destination_name": "Shanghai",
  "date_start": "2026-12-23",   // outbound window
  "date_end": "2027-01-01",
  "return_date_start": "2027-01-01",  // optional: set both to enable round-trip mode
  "return_date_end": "2027-01-10",
  "min_nights": 8,              // stay length = return departure date − outbound arrival date
  "max_nights": 17,
  "business_max_price": 20000,  // price caps, tax included, in CNY
  "economy_max_price": 10000,
  "max_transfers": 1,           // 0 = direct only
  "max_round_trip_price": 5000, // optional: cap on outbound + return total (0 = no cap)
  "notify_only_when_match": true, // only push WeChat when a pair meets ALL conditions (dashboard always updates)
  "baggage": { "require_checked_return": true, "prefer_checked_outbound": true },
  "serverchan_key": "",         // prefer env var SERVERCHAN_KEY
  "flyai_api_key": "",          // prefer env var FLYAI_API_KEY
  "query_interval_sec": 12,     // keep >= 10
  "query_timeout_sec": 30,
  "schedule": { "phase1_end": "2026-12-21", "phase2_end": "2026-12-21", "monitor_end": "2026-12-31" },
  "push": { "urgent_drop_pct": 5, "urgent_drop_abs": 500 },
  "recommend": { "business_max_price": 10000, "economy_max_price": 5000,
                 "date_start": "2026-12-23", "date_end": "2027-01-10" }
}
```

Leave out `return_date_*` for a one-way search. Use city codes (`PAR`, `SHA`, `TPE`) rather than city names; airport codes (`CDG`, `PVG`) query a single airport.

**Baggage filter.** Fliggy's search API does not return baggage allowance, so the filter is an *estimate by airline*: carriers listed in `baggage.no_checked_bag_airlines` (low-cost carriers such as Scoot, AirAsia, French bee, Spring, Tigerair, Jetstar by default; override the list in the config) are treated as "no free checked bag", all others as "usually includes a checked bag". With `require_checked_return`, the return leg must not be a no-bag carrier; the outbound leg may be, but pairs with a likely checked bag rank first on equal price. Always confirm the allowance on the booking page before paying.

## Schedule phases (Beijing time)

| Phase | Until | Run hours | Max pushes/day |
|---|---|---|---|
| 1 – catch early lows | `phase1_end` | 12 | 1 |
| 2 – steady watch | `phase2_end` | 0, 12 | 2 |
| 3 – final sprint | `monitor_end` | 0, 12, 18 | 3 |
| Stopped | after `monitor_end` | – | – |

Beijing time is UTC+8, so the workflow cron is `0 4,10,16 * * *`. If you change the hour sets in `get_current_phase()` in `monitor.py`, update the cron too. A manual run (`MANUAL_RUN=1`) skips the time check.

## Quick start (GitHub Actions)

1. Fork this repository (it must be public for free GitHub Pages).
2. **Settings → Secrets and variables → Actions**: add secrets `FLYAI_API_KEY` and `SERVERCHAN_KEY`, and a variable `DASHBOARD_URL` = `https://<you>.github.io/flight-monitor/` (trailing slash).
3. **Settings → Pages → Source**: choose **GitHub Actions**.
4. Edit `config.example.json` for your route and dates.
5. **Actions → 机票价格监控 → Run workflow** with `manual_run = true`. It takes roughly 5–10 minutes.

## Run locally

```bash
npm install
cp config.example.json config.json   # then fill in your keys
MANUAL_RUN=1 python3 monitor.py      # Python 3.9+, standard library only
```

Requirements: Python ≥ 3.9, Node.js ≥ 20, a Fliggy flyai API key, a ServerChan SendKey.

## Files

| File | Purpose |
|---|---|
| `monitor.py` | query, filter, pair, diff, push, dashboard |
| `config.example.json` | configuration template, used by CI |
| `notified.json` | de-duplication state (committed by the bot) |
| `push_history.json` | daily push counts and cumulative API calls (committed by the bot) |
| `.github/workflows/monitor.yml` | cron, manual trigger, Pages deployment |

When you change route, **reset `notified.json` to `{}`**; its keys do not contain the route, so old records would be reported as "no longer matching".

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The regression tests cover the booking-URL allowlist, tax-inclusive price handling and the "no longer matching" logic. CI runs them before every monitoring run.

## Troubleshooting

- **Every date shows "not queried"**: check the Actions log for lines starting with `flyai`. Usual causes are an invalid or expired `FLYAI_API_KEY`, a code the API does not recognise, or Fliggy rate limiting (403).
- **Price links open a search page**: the script extracts the inner `url` parameter of Fliggy's webview wrapper; make sure all places (push, recommendations, tables) use it.
- **Dashboard did not update**: Pages source must be "GitHub Actions", and `DASHBOARD_URL` must end with `/`.

## License

MIT.
