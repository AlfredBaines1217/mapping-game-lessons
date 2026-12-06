# Architecture

Last updated: 6 December 2026 (M1). Top zoom level: who and what is involved, and how things flow between them. Updated in the same PR as any change it describes.

```mermaid
flowchart LR
  cop["Copernicus S3<br/>(elevation tiles)"]

  subgraph mac["Developer's Mac: ~/dev/online-mapping-game"]
    raw["data/raw/<br/>(ignored by Git)"]
    py["scripts/make_hillshade.py"]
    files["index.html, images/, README"]
  end

  repo["GitHub repo<br/>(public)"]
  ci["gitleaks CI<br/>(PRs and pushes to main)"]
  bot["Dependabot<br/>(weekly)"]
  build["Pages build<br/>(Jekyll → artifact)"]
  cdn["Pages CDN"]
  browser["Player's browser"]

  cop -- "download" --> raw
  raw --> py
  py -- "writes PNG" --> files
  files -- "git push (SSH)" --> repo
  repo --> ci
  bot -- "opens PRs (action updates)" --> repo
  repo -- "merge to main" --> build
  build -- "publish" --> cdn
  cdn -- "HTTPS" --> browser
```

## Reading the map

- Arrows are flows: a download, a push, a build or a request.
- Outside systems (Copernicus, Dependabot, GitHub's internals) are single boxes; their insides aren't ours to map.
- Trust boundary: everything the CDN serves is public. `data/raw/` and `.env` never leave the Mac.
- This map mixes the runtime view (CDN → browser) and the build/deploy view (everything before). Split them when a backend arrives (M5).
