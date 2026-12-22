# ✈️ 机票价格监控

[English](README.md) · **中文** · [Français](README.fr.md)

基于飞猪 `flyai-cli` API 自动监控机票价格，发现低价通过 Server酱 推送微信通知，并在 GitHub Pages 上展示在线看板。支持单程与往返（可设置停留晚数范围）。所有参数都在一个 JSON 配置里，换航线、换日期无需改代码。

## 功能

| 功能 | 说明 |
|---|---|
| 🔍 全量日期查询 | 每次查询时间窗口内的所有日期，公务舱与经济舱 |
| 🧳 往返组合 | 把最便宜的去程与满足停留晚数的最便宜回程配对 |
| 🏷️ 变化对比 | 与上次结果对比，标注 🆕新增 / ⬇降价 / ⬆涨价 / ❌不再符合条件 |
| 📱 微信推送 | 通过 Server酱，按阶段限制每天推送条数，超长内容自动截断 |
| 📊 在线看板 | GitHub Pages 页面：表格、推荐航班、未能查询的日期 |
| 💰 额度友好 | 三阶段调度，累计 API 调用超过 4500 次告警（免费首赠 5000 次） |
| 🔒 密钥不入库 | key 来自环境变量 / GitHub Secrets |

## 工作流程

GitHub Actions 定时触发 → `monitor.py` → 逐日期调用 `flyai search-flight` → 按价格与中转次数筛选 → 与 `notified.json` 对比 → 推送并生成 `dashboard.html` → 状态文件提交回仓库。

## 配置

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

## 调度阶段（北京时间）

| 阶段 | 截止日期 | 执行时刻 | 每天最多推送 |
|---|---|---|---|
| ① 抓低价 | `phase1_end` | 12 点 | 1 条 |
| ② 稳观察 | `phase2_end` | 0、12 点 | 2 条 |
| ③ 冲刺期 | `monitor_end` | 0、12、18 点 | 3 条 |
| 停止 | `monitor_end` 之后 | – | – |

北京时间 = UTC+8，所以 workflow 的 cron 是 `0 4,10,16 * * *`。如果修改 `monitor.py` 里 `get_current_phase()` 的小时集合，必须同步修改 cron。手动运行（`MANUAL_RUN=1`）会跳过时段检查。

## 快速开始（GitHub Actions）

1. Fork 本仓库（免费版 GitHub Pages 需要公开仓库）。
2. **Settings → Secrets and variables → Actions**：添加 Secrets `FLYAI_API_KEY`、`SERVERCHAN_KEY`，以及变量 `DASHBOARD_URL` = `https://<你的用户名>.github.io/flight-monitor/`（末尾带 `/`）。
3. **Settings → Pages → Source**：选择 **GitHub Actions**。
4. 修改 `config.example.json` 中的航线和日期。
5. **Actions → 机票价格监控 → Run workflow**，`manual_run` 选 `true`，约 5–10 分钟跑完。

## 本地运行

```bash
npm install
cp config.example.json config.json   # 然后填入 key
MANUAL_RUN=1 python3 monitor.py      # Python 3.9+，仅标准库
```

环境要求：Python ≥ 3.9、Node.js ≥ 20、飞猪 flyai API Key、Server酱 SendKey。

## 文件说明

| 文件 | 作用 |
|---|---|
| `monitor.py` | 查询、筛选、配对、对比、推送、生成看板 |
| `config.example.json` | 配置模板，CI 使用它 |
| `notified.json` | 去重状态（由机器人提交） |
| `push_history.json` | 每日推送计数与 API 累计调用（由机器人提交） |
| `.github/workflows/monitor.yml` | 定时、手动触发、Pages 部署 |

**换航线时请把 `notified.json` 重置为 `{}`**：它的 key 不含航线信息，旧记录会被误报为"不再符合条件"。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

回归测试覆盖购票链接域名白名单、含税价处理和"不再符合条件"的判定逻辑。CI 每次运行监控前都会先跑一遍。

## 常见问题

- **所有日期都显示"未查询"**：看 Actions 日志里以 `flyai` 开头的行。常见原因：`FLYAI_API_KEY` 失效、三字码不被识别、触发飞猪风控（403）。
- **购票链接打开的是搜索页**：脚本会提取飞猪 webview 外层链接里的 `url` 参数，推送、推荐卡片、表格三处都要经过这个处理。
- **看板没更新**：Pages 的 Source 必须是 "GitHub Actions"，`DASHBOARD_URL` 必须以 `/` 结尾。

## 许可证

MIT。
