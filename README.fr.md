# ✈️ Suivi des prix de vols

[English](README.md) · [中文](README.zh-CN.md) · **Français**

Surveille automatiquement les prix des billets d'avion via l'API Fliggy `flyai-cli`, envoie une alerte WeChat (ServerChan) dès qu'un tarif intéressant apparaît et publie un tableau de bord sur GitHub Pages. Gère l'aller simple et l'aller-retour (avec durée de séjour minimale et maximale). Tous les réglages sont dans un seul fichier JSON : changer de trajet ou de dates ne demande aucune modification du code.

## Fonctionnalités

| Fonctionnalité | Description |
|---|---|
| 🔍 Scan complet des dates | Interroge chaque date de la fenêtre configurée, classes affaires et économique |
| 🧳 Appariement aller-retour | Associe l'aller le moins cher au retour le moins cher respectant la durée de séjour (nuits) |
| 🏷️ Suivi des variations | Indique 🆕 nouveau / ⬇ baisse / ⬆ hausse / ❌ ne correspond plus, par rapport au passage précédent |
| 📱 Notification WeChat | Via ServerChan, avec un quota d'envois quotidien par phase ; les messages longs sont tronqués proprement |
| 📊 Tableau de bord | Page GitHub Pages : tableaux, recommandations, dates non interrogées |
| 💰 Quota maîtrisé | Calendrier en trois phases ; alerte au-delà de 4500 appels API cumulés (crédit gratuit : 5000) |
| 🔒 Secrets hors du dépôt | Les clés viennent des variables d'environnement / GitHub Secrets |

## Fonctionnement

Déclenchement cron GitHub Actions → `monitor.py` → `flyai search-flight` pour chaque date → filtre par prix et correspondances → comparaison avec `notified.json` → notification + `dashboard.html` → fichiers d'état renvoyés dans le dépôt.

## Configuration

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

## Phases du calendrier (heure de Pékin)

| Phase | Jusqu'au | Heures d'exécution | Notifications max / jour |
|---|---|---|---|
| 1 – repérer les bas prix | `phase1_end` | 12 h | 1 |
| 2 – veille régulière | `phase2_end` | 0 h, 12 h | 2 |
| 3 – dernière ligne droite | `monitor_end` | 0 h, 12 h, 18 h | 3 |
| Arrêt | après `monitor_end` | – | – |

L'heure de Pékin est UTC+8, d'où le cron `0 4,10,16 * * *`. Si vous modifiez les ensembles d'heures dans `get_current_phase()` de `monitor.py`, mettez aussi le cron à jour. Une exécution manuelle (`MANUAL_RUN=1`) ignore la vérification horaire.

## Démarrage rapide (GitHub Actions)

1. Faites un fork du dépôt (il doit être public pour GitHub Pages gratuit).
2. **Settings → Secrets and variables → Actions** : ajoutez les secrets `FLYAI_API_KEY` et `SERVERCHAN_KEY`, et la variable `DASHBOARD_URL` = `https://<utilisateur>.github.io/flight-monitor/` (avec la barre oblique finale).
3. **Settings → Pages → Source** : choisissez **GitHub Actions**.
4. Modifiez `config.example.json` (trajet et dates).
5. **Actions → 机票价格监控 → Run workflow** avec `manual_run = true`. Comptez environ 5 à 10 minutes.

## Exécution locale

```bash
npm install
cp config.example.json config.json   # puis renseignez vos clés
MANUAL_RUN=1 python3 monitor.py      # Python 3.9+, bibliothèque standard uniquement
```

Prérequis : Python ≥ 3.9, Node.js ≥ 20, une clé API Fliggy flyai, une SendKey ServerChan.

## Fichiers

| Fichier | Rôle |
|---|---|
| `monitor.py` | requêtes, filtrage, appariement, comparaison, notification, tableau de bord |
| `config.example.json` | modèle de configuration, utilisé par la CI |
| `notified.json` | état de dédoublonnage (commité par le bot) |
| `push_history.json` | compteurs d'envois et appels API cumulés (commité par le bot) |
| `.github/workflows/monitor.yml` | cron, déclenchement manuel, déploiement Pages |

Quand vous changez de trajet, **réinitialisez `notified.json` à `{}`** : ses clés ne contiennent pas le trajet, donc les anciennes entrées seraient signalées à tort comme « ne correspond plus ».

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Les tests de non-régression couvrent la liste blanche des liens d'achat, la gestion des prix toutes taxes comprises et la logique « ne correspond plus ». La CI les exécute avant chaque passage du moniteur.

## Dépannage

- **Toutes les dates sont « non interrogées »** : regardez dans le journal Actions les lignes commençant par `flyai`. Causes fréquentes : `FLYAI_API_KEY` invalide ou expirée, code non reconnu par l'API, limitation de débit Fliggy (403).
- **Le lien d'achat ouvre une page de recherche** : le script extrait le paramètre `url` interne du lien enveloppe de Fliggy ; il doit être appliqué partout (notification, recommandations, tableaux).
- **Le tableau de bord ne se met pas à jour** : la source de Pages doit être « GitHub Actions » et `DASHBOARD_URL` doit se terminer par `/`.

## Licence

MIT.
