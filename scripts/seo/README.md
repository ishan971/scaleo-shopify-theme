# Scale-O · DataForSEO India keyword research

Local toolkit for blog keyword plans (search volume, suggestions, optional SERP).  
Defaults: **India** (`location_code=2356`) · **English** (`en`).

## 1. Add your API password

1. Open https://app.dataforseo.com/api-access  
2. Copy **API login** + **API password**  
3. Edit the repo-root file `.env` (already created, gitignored):

```env
DATAFORSEO_LOGIN=your_login_here
DATAFORSEO_PASSWORD=your_api_password_here
DATAFORSEO_LOCATION_CODE=2356
DATAFORSEO_LANGUAGE_CODE=en
```

Do **not** paste credentials into chat or commit `.env`.

## 2. Install

On this Windows machine use `py -3` (the `python` alias may be missing):

```powershell
cd d:\Codebase\scaleo-shopify
py -3 -m pip install -r scripts\seo\requirements.txt
```

## 3. Test auth

```powershell
py -3 scripts\seo\keyword_research.py ping
```

You should see `DataForSEO auth OK` and your balance.

## 4. Commands

### Search volume (batch)

```powershell
py -3 scripts\seo\keyword_research.py volume --keywords "hard water stains on glass,geyser descaling,water hardness levels"
```

Or from a file (one keyword per line):

```powershell
py -3 scripts\seo\keyword_research.py volume --file scripts\seo\seeds-india-example.txt
```

### Suggestions from one seed

```powershell
py -3 scripts\seo\keyword_research.py suggest --seed "hard water" --limit 40
```

### Full research pass (volume + suggestions per seed)

```powershell
py -3 scripts\seo\keyword_research.py research --seeds-file scripts\seo\seeds-india-example.txt --limit 25
```

### Live SERP (use sparingly — higher cost)

```powershell
py -3 scripts\seo\keyword_research.py serp --keyword "water hardness levels" --depth 10
```

## 5. Outputs

All runs write under `scripts/seo/out/` (gitignored):

| File | Contents |
|---|---|
| `volume-*.csv` | India monthly volume + competition + CPC |
| `suggest-*.csv` | Related keywords + KD + intent |
| `research-*.json` | Full raw API dump for a seeds file |
| `serp-*.csv` | Top organic URLs |

Volume bands match Scale-O plans: High 1500+, Medium 400–1500, Low-Med 80–400, Low under 80.

## Cost tip

- `volume` = one charge for up to 1000 keywords  
- `suggest` / `research` = one charge **per seed**  
- `serp` = more expensive — only for lock proof on primaries  

Fill `.env`, run `ping`, then start with `volume` on your December seeds.
