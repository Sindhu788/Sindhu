# WQ-3 sweep (2026-11-24 09:30) base localhost:8431

41 pages x 4 modes (1280/360 x light/dark) = 164 loads in 597 s. Read-only; local dev server with a throw-away owner.

| check | loads affected |
|---|---|
| console or page errors | 3 |
| failed /api calls (>= 400) | 2 |
| horizontal overflow > 1 px | 0 |
| nearly empty page (< 20 chars) | 0 |
| a Tab stop without a visible focus ring | 8 |
| internal links to a page that does not exist | 0 (none) |

## Console / page errors

- **coins** 360/light: ["PAGEERROR Cannot read properties of null (reading 'getContext')"]
- **leaderboard** 1280/dark: ["Failed to load resource: the server responded with a status of 404 (Not Found)", "Failed to load resource: the server responded with a sta (+1 more modes)

## Failed API calls

- **leaderboard** 1280/dark: ["404 /api/v5/lab/wallets/", "404 /api/v5/lab/wallets//why-not"] (+1 more modes)

## Focus without ring

- **school_exams** 1280/light: 1 (+3 more modes)
- **school_teacher** 1280/light: 1 (+3 more modes)

