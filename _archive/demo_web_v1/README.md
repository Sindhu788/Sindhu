# Archived: first demo site (demo_web v1)

Replaced on branch `codex/demo-mirror` by `demo_mirror/` (MAIN's own UI, no real data, no bridge to the real server).
Nothing was deleted: `git mv` keeps the history. To restore: move `demo_web/` back to the repo root, `tests/*` back to `tests/`,
`workflows/demo_web.yml` back to `.github/workflows/`. It needs the bridge routes that still exist in MAIN
(`sindhu_web/api/demo_bridge.py`, `paper_trading/web_guests.py`), which this branch does not touch.
