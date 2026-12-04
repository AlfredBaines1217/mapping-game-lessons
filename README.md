# Online Mapping Game

A daily structural-mapping puzzle for geologists. Each day you get a new area on a
hillshade map, on which you trace the faults, folds and bedding you can see, and then compare
your interpretation with other players' maps and a reference map.

This is mainly a **learning project**: building a full web app (frontend, backend,
database, accounts) step by step with an AI coding assistant. The game is the vehicle,
not the end goal.

## Status

Early days. `index.html` is a first prototype: click the map to drop points.
Nothing is deployed yet.

## Running it

No build step or install is needed yet. Open `index.html` in a browser.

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
index.html          prototype page
.github/workflows/  CI: gitleaks secret scan on every push and pull request
.env.example        template for local settings (copy to .env, never commit .env)
```

## Keeping secrets out

- `.env` files are ignored by Git; only `.env.example` (with empty values) is committed.
- A gitleaks **pre-commit hook** scans each commit locally. Hooks live in `.git/hooks`,
  which Git does not share, so set it up again on any new machine.
- The gitleaks CI workflow is a second check on GitHub.
