# UI v2: before / after (master plan V2 PG11, W13)

Measured 2026-11-07 on the isolated local QA server (port 8422, throwaway data, SQLite; Cloud was down for the Neon quota), with
`tools/ui_v2_audit.py`: Playwright Chromium, every page loaded cold in a fresh context, 390x844 and 1440x900, dark and light, 4 s
settle, PerformanceObserver for LCP/CLS (lab numbers on a laptop CPU, no throttling: NOT a mid-phone profile), axe-core 4.10.2 for
accessibility. Raw data: `after/audit.json` (before: `before/audit.json`). Screenshots: `before/` (38 old pages) and `after/`.

## Budgets (plan section 3)
| Budget | Before (old app, F2) | After (new pages) |
|---|---|---|
| JS per page, gzip, <= 150 KB | 242 KB on every page | **32 KB** (UI kit 53 KB); old dashboard at /legacy still 235 KB |
| Login 3D chunk <= 300 KB gzip, after the form | - | three.js 0.160.1 module ~170 KB gzip + scene 3 KB, imported on idle after the form is ready |
| LCP < 2.0 s | median 2.7 s phone / 3.0 s laptop | **0.8-2.2 s** on all new pages (System once 2.6 s laptop dark) |
| CLS < 0.05 | median 0.40 phone | **<= 0.045** on all new pages |
| Console errors | 0 | 0 (one 500 from a file race, fixed: atomic save_config) |
| Horizontal scroll | none | none after the Settings fix |

## Per page (after; numbers from the full run, fixes re-checked)
| Page | JS gzip | Transferred | Requests | LCP phone / laptop (median of dark+light) | CLS max | Console errors | Serious a11y (axe) | H-scroll |
|---|---|---|---|---|---|---|---|---|
| `/#/home` | 32 KB | 139 KB | 14 | 1820 / 1356 ms | 0.045 | 0 | 0 | no |
| `/#/trades` | 32 KB | 116 KB | 11 | 1018 / 1040 ms | 0.001 | 0 | 0 | no |
| `/#/trades?tab=journal` | 32 KB | 116 KB | 11 | 1058 / 1036 ms | 0 | 0 | 0 | no |
| `/#/strategies` | 32 KB | 150 KB | 14 | 1858 / 2078 ms | 0.017 | 0 | 0 | no |
| `/#/backtests` | 32 KB | 164 KB | 14 | 930 / 882 ms | 0.043 | 0 | 0 | no |
| `/#/settings` | 32 KB | 120 KB | 14 | 910 / 1150 ms | 0.039 | 0 | 2 (fixed after, see below) | yes (fixed after) |
| `/#/settings?g=security` | 32 KB | 120 KB | 14 | 924 / 960 ms | 0.007 | 0 | 2 (fixed after, see below) | yes (fixed after) |
| `/#/system` | 32 KB | 139 KB | 14 | 6794 / 1924 ms | 0.012 | 1 | 0 | no |
| `/#/more` | 32 KB | 115 KB | 10 | 950 / 1128 ms | 0 | 0 | 0 | no |
| `/#/ui-kit` | 53 KB | 160 KB | 13 | 1538 / 1660 ms | 0 | 0 | 4 | no |
| `/legacy#wallet` | 235 KB | 333 KB | 19 | 2164 / 2388 ms | 0.352 | 0 | 19 | no |

Fixed after the full run and re-checked: Settings phone horizontal scroll (grid `min-width: 0`), scroll box focusable, unknown
routes now show the 404 page instead of /legacy, loading skeleton has `role="status"`. The old dashboard (/legacy) keeps its own
contrast issues (not rebuilt: LEGACY in FEATURE_MAP).

## Anti-"AI look" checklist (self-assessed by the builder: NOT an independent review)
| Rule | Home | Trades | Strategies | Backtests | Settings | System | Login |
|---|---|---|---|---|---|---|---|
| No purple-blue gradient, glass, neon | pass | pass | pass | pass | pass | pass | pass (one radial vignette behind the scene) |
| No marketing copy | pass | pass | pass | pass | pass | pass | pass |
| Left-aligned, real hierarchy | pass | pass | pass | pass | pass | pass | pass (asymmetric 40/60) |
| One accent, green/red only for money | pass | pass | pass | pass | pass | pass | pass |
| <= 2 font families, one icon set, 2 radii | pass | pass | pass | pass | pass | pass | pass |
| Numbers right-aligned, tabular, with units | pass | pass | pass | pass | pass | pass | n/a |
| Squint test: most important first | equity | open positions | badge + wallet status | verdicts | wallet limits | trading state | the form |

## Gallery (laptop, dark; phone and light versions in after/)
| Page | Screenshot |
|---|---|
| backtests_laptop_dark | ![backtests_laptop_dark.png](after/backtests_laptop_dark.png) |
| home_laptop_dark | ![home_laptop_dark.png](after/home_laptop_dark.png) |
| legacy#wallet_laptop_dark | ![legacy#wallet_laptop_dark.png](after/legacy#wallet_laptop_dark.png) |
| login_laptop | ![login_laptop.png](after/login_laptop.png) |
| login_laptop_dark | ![login_laptop_dark.png](after/login_laptop_dark.png) |
| login_laptop_light | ![login_laptop_light.png](after/login_laptop_light.png) |
| login_laptop_reduced | ![login_laptop_reduced.png](after/login_laptop_reduced.png) |
| login_phone | ![login_phone.png](after/login_phone.png) |
| login_phone_dark | ![login_phone_dark.png](after/login_phone_dark.png) |
| login_phone_light | ![login_phone_light.png](after/login_phone_light.png) |
| more_laptop_dark | ![more_laptop_dark.png](after/more_laptop_dark.png) |
| nope_laptop_dark | ![nope_laptop_dark.png](after/nope_laptop_dark.png) |
| settings_g-security_laptop_dark | ![settings_g-security_laptop_dark.png](after/settings_g-security_laptop_dark.png) |
| settings_laptop_dark | ![settings_laptop_dark.png](after/settings_laptop_dark.png) |
| strategies_laptop_dark | ![strategies_laptop_dark.png](after/strategies_laptop_dark.png) |
| system_laptop_dark | ![system_laptop_dark.png](after/system_laptop_dark.png) |
| trades_laptop_dark | ![trades_laptop_dark.png](after/trades_laptop_dark.png) |
| trades_tab-journal_laptop_dark | ![trades_tab-journal_laptop_dark.png](after/trades_tab-journal_laptop_dark.png) |
| ui-kit_laptop_dark | ![ui-kit_laptop_dark.png](after/ui-kit_laptop_dark.png) |
