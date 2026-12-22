# Contributing / 贡献指南 / Contribuer

Thanks for your interest! / 感谢关注！/ Merci de votre intérêt !

## English
- **Bugs and ideas**: open an [issue](https://github.com/Nesixyz/flight-monitor/issues). Include the route, dates and what you expected. Never paste API keys or SendKeys.
- **Pull requests**: keep them small and focused. Run the tests first:
  ```bash
  python3 -m unittest discover -s tests -v
  ```
- `monitor.py` uses only the Python standard library; please do not add third-party Python dependencies.
- Change the route or dates in `config.example.json` (CI copies it to `config.json`), not in code.
- If you change the schedule hours in `get_current_phase()`, update the cron in `.github/workflows/monitor.yml` too.

## 中文
- **问题与建议**：请提 [issue](https://github.com/Nesixyz/flight-monitor/issues)，写明航线、日期和期望结果。**不要贴出 API Key 或 SendKey。**
- **提交 PR**：请保持改动小而集中，提交前先跑测试：`python3 -m unittest discover -s tests -v`。
- `monitor.py` 只用 Python 标准库，请不要引入第三方 Python 依赖。
- 改航线或日期请改 `config.example.json`（CI 会把它复制成 `config.json`），不要改代码。
- 如果改了 `get_current_phase()` 里的执行时段，也要同步修改 `.github/workflows/monitor.yml` 的 cron。

## Français
- **Bogues et idées** : ouvrez une [issue](https://github.com/Nesixyz/flight-monitor/issues) en indiquant le trajet, les dates et le résultat attendu. Ne collez jamais de clés API ou de SendKey.
- **Pull requests** : gardez-les petites et ciblées, et lancez d'abord les tests : `python3 -m unittest discover -s tests -v`.
- `monitor.py` n'utilise que la bibliothèque standard de Python ; n'ajoutez pas de dépendance Python tierce.
- Modifiez le trajet ou les dates dans `config.example.json` (la CI le copie en `config.json`), pas dans le code.
- Si vous changez les heures dans `get_current_phase()`, mettez aussi à jour le cron de `.github/workflows/monitor.yml`.
