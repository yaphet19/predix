#!/usr/bin/env bash
# Publish the current database (as Parquet) and the trained models to the orphan `data` branch.
#
# The branch carries no source history: each job starts a fresh orphan commit and force-pushes it, so the
# repository never grows no matter how often this runs. Safe to call repeatedly inside one job.
set -euo pipefail
cd "$(dirname "$0")/.."

uv run predix export-seed >/dev/null
uv run predix report >/dev/null    # data/site/index.html — the dashboard, as one self-contained file
# Also place it at the branch root: GitHub Pages only offers "/" or "/docs" as a source folder, so a copy here
# means enabling Pages on this branch is a single toggle with nothing to configure.
cp data/site/index.html index.html
printf 'predix dashboard\n' > .nojekyll

if [ "$(git rev-parse --abbrev-ref HEAD 2>/dev/null)" != "state" ]; then
  git checkout -q --orphan state
  git rm -rqf --cached . >/dev/null 2>&1 || true
fi
git add -f data/seed data/models data/site index.html .nojekyll
git commit -qm "state $(date -u +%FT%TZ)" --allow-empty
git push -qf origin HEAD:data
echo "pushed state at $(date -u +%FT%TZ)"
