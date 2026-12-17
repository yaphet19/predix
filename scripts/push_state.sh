#!/usr/bin/env bash
# Publishes two things on two schedules:
#
#   `data` branch  — the whole database as Parquet plus the trained model, every time this is called (~30 min),
#                    because that is the collector's own continuity: the next job restores from it.
#   `site` branch  — just the dashboard, at most once every SITE_EVERY_SEC (default 2h).
#
# They are separate branches on purpose. A static host redeploys on every push to the branch it watches, and
# Cloudflare Pages' free tier allows 500 builds a month. Pushing the site every 30 minutes would be ~1,440 a month
# and the site would stop updating partway through the month. Every two hours is ~360, which fits with headroom.
# Point the host at `site`, never at `data`.
#
# Both branches are orphans, force-pushed, so the repository never grows however often this runs. Safe to call
# repeatedly inside one job.
set -euo pipefail
cd "$(dirname "$0")/.."

SITE_EVERY_SEC="${SITE_EVERY_SEC:-7200}"

uv run predix export-seed >/dev/null
uv run predix report >/dev/null            # data/site/index.html — the dashboard, one self-contained file
# The 3D view is an extra. It must never be able to stop the collector's state from being saved, hence the || true,
# and the site tree below only carries it when it was actually written.
uv run predix report3d >/dev/null 2>&1 || true
uv run predix live3d >/dev/null 2>&1 || true

# ---------------------------------------------------------------- state -> data
if [ "$(git rev-parse --abbrev-ref HEAD 2>/dev/null)" != "state" ]; then
  git checkout -q --orphan state
  git rm -rqf --cached . >/dev/null 2>&1 || true
fi
git add -f data/seed data/models data/site
git commit -qm "state $(date -u +%FT%TZ)" --allow-empty
git push -qf origin HEAD:data
echo "pushed state at $(date -u +%FT%TZ)"

# ---------------------------------------------------------------- site -> site
# Built with plumbing rather than a second orphan checkout, so the working tree is never disturbed mid-job.
# Fetch into an explicit ref, never FETCH_HEAD: the restore step earlier in the job already pointed FETCH_HEAD at
# the `data` branch, so reading it here would see a fresh timestamp and throttle the site publish forever.
git fetch --depth 1 origin +refs/heads/site:refs/remotes/origin/site >/dev/null 2>&1 || true
last=$(git log -1 --format=%ct refs/remotes/origin/site 2>/dev/null || echo 0)
now=$(date +%s)
age=$(( now - last ))
if [ "$age" -lt "$SITE_EVERY_SEC" ]; then
  echo "site published ${age}s ago; next in $(( SITE_EVERY_SEC - age ))s"
  exit 0
fi

# The branch carries the page in BOTH places on purpose, because hosts disagree about where to look and a wrong
# guess fails with "no static files found" rather than anything diagnosable:
#   index.html        a host pointed at the branch root
#   docs/index.html   a host pointed at a folder (Cloudflare "output directory", GitHub Pages "/docs")
#   wrangler.jsonc    Cloudflare Workers Builds, which runs `npx wrangler deploy`
# wrangler is aimed at docs/ rather than the root because an assets directory of "." makes it upload its own config
# and cache as public files (`wrangler deploy --dry-run`: 9 files from the root, 1 from a folder).
# compatibility_date is deliberately well in the past: a date newer than the builder's wrangler is rejected.
read -r -d '' WRANGLER <<'JSON' || true
{
  "name": "predix",
  "compatibility_date": "2024-09-23",
  "assets": { "directory": "./docs" }
}
JSON

page=$(git hash-object -w data/site/index.html)
nojekyll=$(printf '' | git hash-object -w --stdin)
config=$(printf '%s\n' "$WRANGLER" | git hash-object -w --stdin)
# git mktree wants entries sorted by name; "3d.html" sorts after ".nojekyll" and before "docs"/"index.html".
extra=""
if [ -s data/site/3d.html ]; then
  three=$(git hash-object -w data/site/3d.html)
  extra=$(printf '100644 blob %s\t3d.html\n' "$three")
fi
# "live.html" sorts after "index.html" and before "wrangler.jsonc".
live=""
if [ -s data/site/live.html ]; then
  live=$(printf '100644 blob %s\tlive.html\n' "$(git hash-object -w data/site/live.html)")
fi
docs=$(printf '100644 blob %s\t.nojekyll\n%s%s100644 blob %s\tindex.html\n%s%s' "$nojekyll" "$extra" "${extra:+$'\n'}" "$page" \
        "$live" "${live:+$'\n'}" | git mktree)
tree=$(printf '100644 blob %s\t.nojekyll\n%s%s040000 tree %s\tdocs\n100644 blob %s\tindex.html\n%s%s100644 blob %s\twrangler.jsonc\n' \
        "$nojekyll" "$extra" "${extra:+$'\n'}" "$docs" "$page" "$live" "${live:+$'\n'}" "$config" | git mktree)
commit=$(git commit-tree "$tree" -m "site $(date -u +%FT%TZ)")
git push -qf origin "$commit:refs/heads/site"
# Marker for the workflow's Cloudflare step: deploy only on the cycles that actually republished, so a throttled
# run does not spend a deployment on identical content.
: > "${SITE_PUBLISHED_MARKER:-/tmp/predix-site-published}"
echo "published site at $(date -u +%FT%TZ)"
