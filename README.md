<div align="center">

<h1>✈️ Flight Price Monitor</h1>

<p><b>Track flight prices automatically · 自动监控机票价格 · Surveillez les prix des vols</b></p>

<p>Fliggy <code>flyai-cli</code> + ServerChan WeChat alerts + GitHub Actions + a live GitHub Pages dashboard.<br>
一次配置，定时查价，命中低价推送微信，看板随时查看。</p>

<p>
<a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-blue"></a>
<img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-green?logo=python&logoColor=white">
<a href="https://github.com/Nesixyz/flight-monitor/actions/workflows/monitor.yml"><img alt="Monitor" src="https://img.shields.io/github/actions/workflow/status/Nesixyz/flight-monitor/monitor.yml?label=monitor&logo=githubactions&logoColor=white"></a>
<img alt="Last commit" src="https://img.shields.io/github/last-commit/Nesixyz/flight-monitor">
</p>

<p>
<a href="https://nesixyz.github.io/flight-monitor/">📊 Live dashboard · 在线看板</a> ·
<a href="CONTRIBUTING.md">Contributing</a> ·
<a href="https://github.com/Nesixyz/flight-monitor/issues">Issues</a>
</p>

<sub>Click a language below to expand · 点击下方语言展开 · Cliquez sur une langue ci-dessous</sub>

</div>

<details open>
<summary><b>English</b></summary>

Automatically tracks flight prices through the Fliggy `flyai-cli` API, pushes WeChat alerts via ServerChan when a cheap fare appears, and publishes a live dashboard on GitHub Pages. Supports one-way and round-trip (with a min/max stay length). All settings live in one JSON file, so changing route or dates needs no code change.

### Features

| Feature | Description |
|---|---|
| 🔍 Full date scan | Queries every date in the configured window, business and economy |
| 🧳 Round-trip pairing | Pairs the cheapest outbound with the cheapest return that satisfies your stay length (nights) |
| 🏷️ Change tracking | Marks 🆕 new / ⬇ drop / ⬆ rise / ❌ no longer matching versus the previous run |
| 📱 WeChat push | Via ServerChan, with a daily push quota per phase; long messages are truncated safely |
| 📊 Dashboard | GitHub Pages page with tables, recommendations and a list of dates that could not be queried |
| 💰 Quota friendly | Three-phase schedule; warns when cumulative API calls pass 4500 (the free grant is 5000) |
| 🔒 Secrets stay out of git | Keys come from environment variables / GitHub Secrets |

### How it works

GitHub Actions cron → `monitor.py` → `flyai search-flight` for each date → filter by price and transfers → diff against `notified.json` → push + `dashboard.html` → state files committed back to the repo.

### Configuration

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

### Schedule phases (Beijing time)

| Phase | Until | Run hours | Max pushes/day |
|---|---|---|---|
| 1 – catch early lows | `phase1_end` | 12 | 1 |
| 2 – steady watch | `phase2_end` | 0, 12 | 2 |
| 3 – final sprint | `monitor_end` | 0, 12, 18 | 3 |
| Stopped | after `monitor_end` | – | – |

Beijing time is UTC+8, so the workflow cron is `0 4,10,16 * * *`. If you change the hour sets in `get_current_phase()` in `monitor.py`, update the cron too. A manual run (`MANUAL_RUN=1`) skips the time check.

### Quick start (GitHub Actions)

1. Fork this repository (it must be public for free GitHub Pages).
2. **Settings → Secrets and variables → Actions**: add secrets `FLYAI_API_KEY` and `SERVERCHAN_KEY`, and a variable `DASHBOARD_URL` = `https://<you>.github.io/flight-monitor/` (trailing slash).
3. **Settings → Pages → Source**: choose **GitHub Actions**.
4. Edit `config.example.json` for your route and dates.
5. **Actions → 机票价格监控 → Run workflow** with `manual_run = true`. It takes roughly 5–10 minutes.

### Run locally

```bash
npm install
cp config.example.json config.json   # then fill in your keys
MANUAL_RUN=1 python3 monitor.py      # Python 3.9+, standard library only
```

Requirements: Python ≥ 3.9, Node.js ≥ 20, a Fliggy flyai API key, a ServerChan SendKey.

### Files

| File | Purpose |
|---|---|
| `monitor.py` | query, filter, pair, diff, push, dashboard |
| `config.example.json` | configuration template, used by CI |
| `notified.json` | de-duplication state (committed by the bot) |
| `push_history.json` | daily push counts and cumulative API calls (committed by the bot) |
| `.github/workflows/monitor.yml` | cron, manual trigger, Pages deployment |
| `routes/*.json` | extra routes (e.g. `montreal.json`, `egypt.json`); set `"enabled": true` to run. State goes to `state/<route>/`, dashboard to `<route>.html` |
| `tests/` | regression tests, run by CI before every monitoring run |
| `scripts/probe_flyai.py` | diagnostic: tries several flyai query variants (workflow input `probe_date`) |

When you change route, **reset `notified.json` to `{}`**; its keys do not contain the route, so old records would be reported as "no longer matching".

### Tests

```bash
python3 -m unittest discover -s tests -v
```

The regression tests cover the booking-URL allowlist, tax-inclusive price handling and the "no longer matching" logic. CI runs them before every monitoring run.

### Troubleshooting

- **Every date shows "not queried"**: check the Actions log for lines starting with `flyai`. Usual causes are an invalid or expired `FLYAI_API_KEY`, a code the API does not recognise, or Fliggy rate limiting (403).
- **Price links open a search page**: the script extracts the inner `url` parameter of Fliggy's webview wrapper; make sure all places (push, recommendations, tables) use it.
- **Dashboard did not update**: Pages source must be "GitHub Actions", and `DASHBOARD_URL` must end with `/`.

### License

MIT.

</details>

<details>
<summary><b>中文</b></summary>

基于飞猪 `flyai-cli` API 自动监控机票价格，发现低价通过 Server酱 推送微信通知，并在 GitHub Pages 上展示在线看板。支持单程与往返（可设置停留晚数范围）。所有参数都在一个 JSON 配置里，换航线、换日期无需改代码。

### 功能

| 功能 | 说明 |
|---|---|
| 🔍 全量日期查询 | 每次查询时间窗口内的所有日期，公务舱与经济舱 |
| 🧳 往返组合 | 把最便宜的去程与满足停留晚数的最便宜回程配对 |
| 🏷️ 变化对比 | 与上次结果对比，标注 🆕新增 / ⬇降价 / ⬆涨价 / ❌不再符合条件 |
| 📱 微信推送 | 通过 Server酱，按阶段限制每天推送条数，超长内容自动截断 |
| 📊 在线看板 | GitHub Pages 页面：表格、推荐航班、未能查询的日期 |
| 💰 额度友好 | 三阶段调度，累计 API 调用超过 4500 次告警（免费首赠 5000 次） |
| 🔒 密钥不入库 | key 来自环境变量 / GitHub Secrets |

### 工作流程

GitHub Actions 定时触发 → `monitor.py` → 逐日期调用 `flyai search-flight` → 按价格与中转次数筛选 → 与 `notified.json` 对比 → 推送并生成 `dashboard.html` → 状态文件提交回仓库。

### 配置

本地运行时把 `config.example.json` 复制为 `config.json`。**GitHub Actions 每次运行都会用 `config.example.json` 覆盖 `config.json`，所以云端要改配置，请改 `config.example.json`。**

```jsonc
{
  "origin": "PAR",              // 城市三字码（城市码覆盖该城市所有机场）
  "destination": "SHA",
  "origin_name": "巴黎",        // 展示用名称
  "destination_name": "上海",
  "date_start": "2026-12-23",   // 去程日期范围
  "date_end": "2027-01-01",
  "return_date_start": "2027-01-01",  // 可选：两项都填则开启往返模式
  "return_date_end": "2027-01-10",
  "min_nights": 8,              // 停留晚数 = 回程出发日期 − 去程到达日期
  "max_nights": 17,
  "business_max_price": 20000,  // 含税价格上限（人民币）
  "economy_max_price": 10000,
  "max_transfers": 1,           // 0 = 只看直飞
  "max_round_trip_price": 5000, // 可选：往返总价（去程+回程）上限，0 = 不限
  "notify_only_when_match": true, // 仅当存在满足全部条件的往返组合时才推送微信（看板始终更新）
  "baggage": { "require_checked_return": true, "prefer_checked_outbound": true },
  "serverchan_key": "",         // 建议用环境变量 SERVERCHAN_KEY
  "flyai_api_key": "",          // 建议用环境变量 FLYAI_API_KEY
  "query_interval_sec": 12,     // 建议 ≥ 10
  "query_timeout_sec": 30,
  "schedule": { "phase1_end": "2026-12-21", "phase2_end": "2026-12-21", "monitor_end": "2026-12-31" },
  "push": { "urgent_drop_pct": 5, "urgent_drop_abs": 500 },
  "recommend": { "business_max_price": 10000, "economy_max_price": 5000,
                 "date_start": "2026-12-23", "date_end": "2027-01-10" }
}
```

只查单程就不要填 `return_date_*`。请使用城市三字码（`PAR`、`SHA`、`TPE`），不要用城市名；机场码（`CDG`、`PVG`）只查单个机场。

**行李筛选**：飞猪搜索接口不返回行李额度，所以这是**按航司估算**：`baggage.no_checked_bag_airlines` 里的航司（默认是酷航、亚航、法国蓝色航空、春秋、虎航、捷星等廉航，可在配置里覆盖）视为"无免费托运"，其余视为"通常含托运行李"。开启 `require_checked_return` 后，回程不能是无托运航司；去程可以是，但价格相同时优先含托运的组合。付款前请务必在购票页确认行李额度。

### 调度阶段（北京时间）

| 阶段 | 截止日期 | 执行时刻 | 每天最多推送 |
|---|---|---|---|
| ① 抓低价 | `phase1_end` | 12 点 | 1 条 |
| ② 稳观察 | `phase2_end` | 0、12 点 | 2 条 |
| ③ 冲刺期 | `monitor_end` | 0、12、18 点 | 3 条 |
| 停止 | `monitor_end` 之后 | – | – |

北京时间 = UTC+8，所以 workflow 的 cron 是 `0 4,10,16 * * *`。如果修改 `monitor.py` 里 `get_current_phase()` 的小时集合，必须同步修改 cron。手动运行（`MANUAL_RUN=1`）会跳过时段检查。

### 快速开始（GitHub Actions）

1. Fork 本仓库（免费版 GitHub Pages 需要公开仓库）。
2. **Settings → Secrets and variables → Actions**：添加 Secrets `FLYAI_API_KEY`、`SERVERCHAN_KEY`，以及变量 `DASHBOARD_URL` = `https://<你的用户名>.github.io/flight-monitor/`（末尾带 `/`）。
3. **Settings → Pages → Source**：选择 **GitHub Actions**。
4. 修改 `config.example.json` 中的航线和日期。
5. **Actions → 机票价格监控 → Run workflow**，`manual_run` 选 `true`，约 5–10 分钟跑完。

### 本地运行

```bash
npm install
cp config.example.json config.json   # 然后填入 key
MANUAL_RUN=1 python3 monitor.py      # Python 3.9+，仅标准库
```

环境要求：Python ≥ 3.9、Node.js ≥ 20、飞猪 flyai API Key、Server酱 SendKey。

### 文件说明

| 文件 | 作用 |
|---|---|
| `monitor.py` | 查询、筛选、配对、对比、推送、生成看板 |
| `config.example.json` | 配置模板，CI 使用它 |
| `notified.json` | 去重状态（由机器人提交） |
| `push_history.json` | 每日推送计数与 API 累计调用（由机器人提交） |
| `.github/workflows/monitor.yml` | 定时、手动触发、Pages 部署 |
| `routes/*.json` | 额外航线（如 `montreal.json`），把 `"enabled"` 设为 `true` 才会运行；状态存 `state/<航线>/`，看板为 `<航线>.html` |
| `tests/` | 回归测试，CI 每次监控前先跑 |
| `scripts/probe_flyai.py` | 诊断脚本：用多种写法测试飞猪查询（workflow 输入 `probe_date`） |

**换航线时请把 `notified.json` 重置为 `{}`**：它的 key 不含航线信息，旧记录会被误报为"不再符合条件"。

### 测试

```bash
python3 -m unittest discover -s tests -v
```

回归测试覆盖购票链接域名白名单、含税价处理和"不再符合条件"的判定逻辑。CI 每次运行监控前都会先跑一遍。

### 常见问题

- **所有日期都显示"未查询"**：看 Actions 日志里以 `flyai` 开头的行。常见原因：`FLYAI_API_KEY` 失效、三字码不被识别、触发飞猪风控（403）。
- **购票链接打开的是搜索页**：脚本会提取飞猪 webview 外层链接里的 `url` 参数，推送、推荐卡片、表格三处都要经过这个处理。
- **看板没更新**：Pages 的 Source 必须是 "GitHub Actions"，`DASHBOARD_URL` 必须以 `/` 结尾。

### 许可证

MIT。

</details>

<details>
<summary><b>Français</b></summary>

Surveille automatiquement les prix des billets d'avion via l'API Fliggy `flyai-cli`, envoie une alerte WeChat (ServerChan) dès qu'un tarif intéressant apparaît et publie un tableau de bord sur GitHub Pages. Gère l'aller simple et l'aller-retour (avec durée de séjour minimale et maximale). Tous les réglages sont dans un seul fichier JSON : changer de trajet ou de dates ne demande aucune modification du code.

### Fonctionnalités

| Fonctionnalité | Description |
|---|---|
| 🔍 Scan complet des dates | Interroge chaque date de la fenêtre configurée, classes affaires et économique |
| 🧳 Appariement aller-retour | Associe l'aller le moins cher au retour le moins cher respectant la durée de séjour (nuits) |
| 🏷️ Suivi des variations | Indique 🆕 nouveau / ⬇ baisse / ⬆ hausse / ❌ ne correspond plus, par rapport au passage précédent |
| 📱 Notification WeChat | Via ServerChan, avec un quota d'envois quotidien par phase ; les messages longs sont tronqués proprement |
| 📊 Tableau de bord | Page GitHub Pages : tableaux, recommandations, dates non interrogées |
| 💰 Quota maîtrisé | Calendrier en trois phases ; alerte au-delà de 4500 appels API cumulés (crédit gratuit : 5000) |
| 🔒 Secrets hors du dépôt | Les clés viennent des variables d'environnement / GitHub Secrets |

### Fonctionnement

Déclenchement cron GitHub Actions → `monitor.py` → `flyai search-flight` pour chaque date → filtre par prix et correspondances → comparaison avec `notified.json` → notification + `dashboard.html` → fichiers d'état renvoyés dans le dépôt.

### Configuration

En local, copiez `config.example.json` vers `config.json`. **Dans GitHub Actions, le workflow écrase `config.json` par `config.example.json` à chaque exécution : pour modifier la configuration du cloud, éditez `config.example.json`.**

```jsonc
{
  "origin": "PAR",              // code IATA de ville (couvre tous les aéroports)
  "destination": "SHA",
  "origin_name": "Paris",       // noms affichés
  "destination_name": "Shanghai",
  "date_start": "2026-12-23",   // fenêtre de dates à l'aller
  "date_end": "2027-01-01",
  "return_date_start": "2027-01-01",  // facultatif : les deux champs activent l'aller-retour
  "return_date_end": "2027-01-10",
  "min_nights": 8,              // séjour = date de départ du retour − date d'arrivée de l'aller
  "max_nights": 17,
  "business_max_price": 20000,  // plafonds de prix, taxes incluses, en CNY
  "economy_max_price": 10000,
  "max_transfers": 1,           // 0 = vols directs uniquement
  "max_round_trip_price": 5000, // facultatif : plafond du total aller + retour (0 = sans plafond)
  "notify_only_when_match": true, // notifier seulement si une combinaison remplit TOUTES les conditions (le tableau de bord est toujours mis à jour)
  "baggage": { "require_checked_return": true, "prefer_checked_outbound": true },
  "serverchan_key": "",         // de préférence via la variable SERVERCHAN_KEY
  "flyai_api_key": "",          // de préférence via la variable FLYAI_API_KEY
  "query_interval_sec": 12,     // garder >= 10
  "query_timeout_sec": 30,
  "schedule": { "phase1_end": "2026-12-21", "phase2_end": "2026-12-21", "monitor_end": "2026-12-31" },
  "push": { "urgent_drop_pct": 5, "urgent_drop_abs": 500 },
  "recommend": { "business_max_price": 10000, "economy_max_price": 5000,
                 "date_start": "2026-12-23", "date_end": "2027-01-10" }
}
```

Pour un aller simple, omettez `return_date_*`. Utilisez des codes de ville (`PAR`, `SHA`, `TPE`) plutôt que des noms ; un code d'aéroport (`CDG`, `PVG`) n'interroge qu'un seul aéroport.

**Filtre bagages.** L'API de recherche de Fliggy ne renvoie pas la franchise de bagages : le filtre est donc une *estimation par compagnie*. Les compagnies listées dans `baggage.no_checked_bag_airlines` (par défaut des low-cost : Scoot, AirAsia, French bee, Spring, Tigerair, Jetstar… modifiable) sont considérées sans bagage en soute gratuit, les autres comme « incluant en général un bagage en soute ». Avec `require_checked_return`, le vol retour ne peut pas être sur une compagnie sans bagage ; l'aller le peut, mais à prix égal les combinaisons avec bagage probable passent en premier. Vérifiez toujours la franchise sur la page d'achat avant de payer.

### Phases du calendrier (heure de Pékin)

| Phase | Jusqu'au | Heures d'exécution | Notifications max / jour |
|---|---|---|---|
| 1 – repérer les bas prix | `phase1_end` | 12 h | 1 |
| 2 – veille régulière | `phase2_end` | 0 h, 12 h | 2 |
| 3 – dernière ligne droite | `monitor_end` | 0 h, 12 h, 18 h | 3 |
| Arrêt | après `monitor_end` | – | – |

L'heure de Pékin est UTC+8, d'où le cron `0 4,10,16 * * *`. Si vous modifiez les ensembles d'heures dans `get_current_phase()` de `monitor.py`, mettez aussi le cron à jour. Une exécution manuelle (`MANUAL_RUN=1`) ignore la vérification horaire.

### Démarrage rapide (GitHub Actions)

1. Faites un fork du dépôt (il doit être public pour GitHub Pages gratuit).
2. **Settings → Secrets and variables → Actions** : ajoutez les secrets `FLYAI_API_KEY` et `SERVERCHAN_KEY`, et la variable `DASHBOARD_URL` = `https://<utilisateur>.github.io/flight-monitor/` (avec la barre oblique finale).
3. **Settings → Pages → Source** : choisissez **GitHub Actions**.
4. Modifiez `config.example.json` (trajet et dates).
5. **Actions → 机票价格监控 → Run workflow** avec `manual_run = true`. Comptez environ 5 à 10 minutes.

### Exécution locale

```bash
npm install
cp config.example.json config.json   # puis renseignez vos clés
MANUAL_RUN=1 python3 monitor.py      # Python 3.9+, bibliothèque standard uniquement
```

Prérequis : Python ≥ 3.9, Node.js ≥ 20, une clé API Fliggy flyai, une SendKey ServerChan.

### Fichiers

| Fichier | Rôle |
|---|---|
| `monitor.py` | requêtes, filtrage, appariement, comparaison, notification, tableau de bord |
| `config.example.json` | modèle de configuration, utilisé par la CI |
| `notified.json` | état de dédoublonnage (commité par le bot) |
| `push_history.json` | compteurs d'envois et appels API cumulés (commité par le bot) |
| `.github/workflows/monitor.yml` | cron, déclenchement manuel, déploiement Pages |
| `routes/*.json` | trajets supplémentaires (ex. `montreal.json`, `egypt.json`) ; mettre `"enabled": true` pour l'activer. État dans `state/<trajet>/`, tableau de bord `<trajet>.html` |
| `tests/` | tests de non-régression, exécutés par la CI avant chaque passage |
| `scripts/probe_flyai.py` | diagnostic : teste plusieurs variantes de requête flyai (entrée `probe_date`) |

Quand vous changez de trajet, **réinitialisez `notified.json` à `{}`** : ses clés ne contiennent pas le trajet, donc les anciennes entrées seraient signalées à tort comme « ne correspond plus ».

### Tests

```bash
python3 -m unittest discover -s tests -v
```

Les tests de non-régression couvrent la liste blanche des liens d'achat, la gestion des prix toutes taxes comprises et la logique « ne correspond plus ». La CI les exécute avant chaque passage du moniteur.

### Dépannage

- **Toutes les dates sont « non interrogées »** : regardez dans le journal Actions les lignes commençant par `flyai`. Causes fréquentes : `FLYAI_API_KEY` invalide ou expirée, code non reconnu par l'API, limitation de débit Fliggy (403).
- **Le lien d'achat ouvre une page de recherche** : le script extrait le paramètre `url` interne du lien enveloppe de Fliggy ; il doit être appliqué partout (notification, recommandations, tableaux).
- **Le tableau de bord ne se met pas à jour** : la source de Pages doit être « GitHub Actions » et `DASHBOARD_URL` doit se terminer par `/`.

### Licence

MIT.

</details>
