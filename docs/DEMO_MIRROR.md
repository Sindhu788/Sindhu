# DEMO MIRROR (branch `codex/demo-mirror`)

## Seedhi baat (Hinglish)
* Demo = MAIN web ka **wahi UI** (login, Aaj ka haal, Mission, Chart, Edge, System, Settings, Advanced pages, dark/light, English/Hinglish), lekin **andar koi asli data nahi** aur **koi control nahi**.
* Har page par upar banner: "DEMO - sirf dekhne ke liye, real data/real paisa nahi". Jahan data aata hai wahan khaali state.
* Koi bhi badalne wala kaam (start/stop, save, kill switch, wallet, Telegram...) server par **403 "Demo mode: read only"** deta hai.
* Login sirf 5 guest accounts (guest1..guest5). Password sirf `D:\sindhu\.env.master` mein (section DEMO_GUESTS). Session 1 ghanta, server ke andar expire hota hai.
* Demo process mein koi real key nahi hoti. Agar galti se koi real key environment mein ho (SUPABASE_*, TELEGRAM_*, exchange keys, ...), demo start hi nahi hota aur sirf naam log karta hai.

## How it works (one paragraph)
`demo_mirror/app.py` serves MAIN's own static files through MAIN's own `sindhu_web/assets.py` (no copy of templates, CSS or JS). Data endpoints answer from `demo_mirror/fixtures/*.json`: the SHAPE of each real answer on an empty throw-away database (built by `scripts/demo/gen_empty_fixtures.py`, network blocked), with every value removed. A CSP header (`connect-src 'self'`) stops the browser from reaching live-market feeds or anything outside the demo. The old dashboard (`/legacy`) and its scripts are not served.

## Files
`demo_mirror/` (server, guard, provider, guests, overlay, fixtures, requirements) · `sindhu_env/` (master env helper) · `scripts/demo/` (guests_cli, gen_empty_fixtures, run_local, demo_pass, secret_scan) · `tests/test_demo_mirror.py` · `_archive/demo_web_v1/` (old demo, nothing deleted) · `.env.example`, `SECRETS_INDEX.md`, `CLAUDE_HANDOFF.md`, `docs/DEMO_MIRROR_RECON.md`, `docs/ENV_MIGRATION_CHECKLIST.md`, `docs/USB_BACKUP_INSTRUCTIONS.txt`.

## What is NOT done / limits
* Not deployed. Deploying needs the demo service to follow this branch (dashboard setting) and the env list in `CLAUDE_HANDOFF.md`.
* `/legacy` not mirrored. The disabled-button look is a text-based overlay (the real block is the server's 403).
* Side-by-side screenshots against the live MAIN were not possible (needs the owner logged in to MAIN; Claude never enters that password).
* Lighthouse not run yet.

## Rollback
Nothing was merged or pushed. Local only: `git worktree remove D:\SINDHU_HUB\02_Worktrees\demo-mirror` and `git branch -D codex/demo-mirror` (the commit stays in the reflog for a while). To undo only the master env: delete `D:\sindhu\.env.master` after copying anything you filled into it. The old demo is restored by moving `_archive/demo_web_v1/*` back (see its README).
