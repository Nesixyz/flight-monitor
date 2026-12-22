# Security Policy / 安全策略 / Politique de sécurité

## Reporting a vulnerability / 报告漏洞 / Signaler une vulnérabilité

**English** — Please do not open a public issue for security problems. Use GitHub's private reporting:
[Report a vulnerability](https://github.com/Nesixyz/flight-monitor/security/advisories/new).

**中文** — 请不要用公开 issue 报告安全问题，请使用 GitHub 的私密报告入口：
[报告漏洞](https://github.com/Nesixyz/flight-monitor/security/advisories/new)。

**Français** — N'ouvrez pas d'issue publique pour un problème de sécurité ; utilisez le signalement privé de GitHub :
[Signaler une vulnérabilité](https://github.com/Nesixyz/flight-monitor/security/advisories/new).

## Secrets / 密钥 / Secrets

- API keys and ServerChan keys must live in GitHub **Secrets** (`FLYAI_API_KEY`, `SERVERCHAN_KEY`) or environment variables, never in committed files.
- API Key 和 Server酱 SendKey 只能放在 GitHub **Secrets** 或环境变量里，不要写进提交的文件。
- Les clés API et SendKey doivent rester dans les **Secrets** GitHub ou les variables d'environnement, jamais dans un fichier commité.
- If a key was ever committed, treat it as leaked and rotate it. / 如果密钥曾被提交，请视为已泄露并立即更换。/ Si une clé a déjà été commitée, considérez-la comme compromise et changez-la.

## Scope / 范围

The monitor only sends HTTPS requests to Fliggy booking hosts (allowlist in `monitor.py`) and to ServerChan. / 监控只会向飞猪购票域名（白名单见 `monitor.py`）和 Server酱 发出 HTTPS 请求。/ Le moniteur n'envoie des requêtes HTTPS qu'aux hôtes d'achat Fliggy (liste blanche dans `monitor.py`) et à ServerChan.
