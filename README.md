# Online Mapping Game

**Live site:** https://alfredbaines1217.github.io/mapping-game-lessons/

A daily structural-mapping puzzle for geologists. Each day you get a new area on a
hillshade map, on which you trace the faults, folds and bedding you can see, and then compare
your interpretation with other players' maps and a reference map.

This is mainly a **learning project**: building a full web app (frontend, backend,
database, accounts) step by step with an AI coding assistant. The game is the vehicle,
not the end goal.

## Status

Early days. `index.html` shows one hillshade (Mount Everest) and a title.
It is deployed with GitHub Pages: every merge into `main` republishes the live site
(decision D11). The earlier click-to-drop-points prototype is in the history at tag `m0`.

## Running it

No build step or install is needed yet. Open `index.html` in a browser, or visit the
live site above.

## Making the hillshade image

`images/everest-hillshade.png` is made by `scripts/make_hillshade.py` from raw
elevation tiles. The raw tiles are large and re-downloadable, so they are not in Git
(`data/` is ignored). To rebuild the image:

```bash
# 1. Download the four 1° tiles around Everest into data/raw/ (about 40 MB each)
mkdir -p data/raw && cd data/raw
for t in N27_00_E086_00 N28_00_E086_00 N27_00_E087_00 N28_00_E087_00; do
  curl -fLO "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_${t}_DEM/Copernicus_DSM_COG_10_${t}_DEM.tif"
done
cd ../..

# 2. Python 3.13 (rasterio has no ready-built package for 3.14 on macOS 12)
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 3. Run
.venv/bin/python scripts/make_hillshade.py
```

## Data and licences

Elevation: **Copernicus DEM GLO-30**, free licence (decision D10). Any page showing an
image made from it must carry these two notices (they are in the page footer):

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and
> Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all
> rights reserved

> The organisations in charge of the Copernicus programme by law or by delegation do
> not incur any liability for any use of the Copernicus WorldDEM-30.

## How work is organised

- **Backlog:** [GitHub Issues](../../issues), grouped by milestone (M1, M2, M3)
  and labelled `feature` or `decision`.
- **Workflow:** pick an issue, then work on a branch → open a pull request →
  CI checks → merge into `main`. The AI assistant writes most of the code; a human
  reviews and merges every change.
- **Slices:** each feature is built as a thin, working slice through every layer
  (screen, logic, data), not one whole layer at a time.
- **Releases:** milestones are marked with annotated Git tags (e.g. `m0`).

## Repository layout

```
index.html          the page
images/             images the page shows (generated; see above)
scripts/            scripts that make those images
docs/               architecture map (Mermaid; update it in any PR that changes it)
requirements.txt    Python packages the scripts need
.github/workflows/  CI: gitleaks secret scan on every push and pull request
.github/pull_request_template.md  checklist every PR starts from
.env.example        template for local settings (copy to .env, never commit .env)
```

## Keeping secrets out

- `.env` files are ignored by Git; only `.env.example` (with empty values) is committed.
- A gitleaks **pre-commit hook** scans each commit locally. Hooks live in `.git/hooks`,
  which Git does not share, so set it up again on any new machine.
- The gitleaks CI workflow is a second check on GitHub.
