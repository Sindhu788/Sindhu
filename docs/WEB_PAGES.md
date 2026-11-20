# Web pages audit (GGM W6, 20 Nov 2026)

Usage data: the dashboard has no page analytics (privacy), so "use" below is the page's purpose and how often the owner is expected to need it,
not measured visits. No page or code was deleted. Old bookmarks keep working (old hash ids redirect, old dashboard pages open at /legacy).

## Main menu (always visible)
| id | page | purpose |
|---|---|---|
| home | Aaj ka haal | Daily status, edge card, performance strip (MAIN / LAB / forward test), today's numbers |
| mission | Mission | The $3/day goal and how far the paper wallet is |
| chart | Chart | Live public price chart (view only) |
| edge | Edge | Edge checks for strategies |
| system | System | Server, data feed, errors, kill switch |
| settings | Settings | Security, links, options |

## Advanced (grouped; was one flat list)
| group | pages | change |
|---|---|---|
| Research | scorecard (new), prereg (new), scoreboard (new), results, backtests, lab (Portfolio Lab), whatif | grouped |
| Wallets & trades | wallets, wallet (detail), trades, leaderboard (new), heatmap (new), whynot, strategies | grouped |
| Tools | limits, tools (new: position size + risk of ruin), execution (new), realmoney, coins, aichart | grouped |
| System & learning | alerts (new: Alerts & Errors), reports, school, ui-kit | grouped |
| not in menu | labwallet (LAB detail, opened from Wallets), tradereplay (opened from a trade), school sub-pages, replay | reached from their parent page |

## Duplicates looked at
| pages | decision |
|---|---|
| wallet (detail) vs wallets | kept both: `wallet` = MAIN deep detail (equity, drawdown, events); `wallets` = all wallets (MAIN + LAB-1..5 + custom). MAIN dashboard is also inside Wallets (collapsed). |
| whynot vs LAB detail "Trade kyun nahi liya" | kept both: whynot = MAIN gate rejections; LAB detail = per LAB wallet skips |
| reports vs scoreboard | kept both: reports = daily Hinglish reports; scoreboard = monthly edge page |
| old dashboard (/legacy, 36 pages) | unchanged, in Advanced > "Purane pages" (closed section) |

## Old -> new mapping (unchanged ids still work)
wallet -> home (old hash), paper_trading -> trades, strategies -> strategies, backtesting -> backtests, settings / configuration_panel -> settings,
control_center / project_status -> system. Every other old id opens /legacy#<id>.

## 360 px check (W7)
`tests/web_lab_e2e/check_360.py` opens all 32 v2 pages at 360 px and fails when anything sticks out of the screen (outside a table's own
scroll box). 20 Nov: the only failure was the new performance strip on Home (table squeezed on phones) -> rebuilt as stacked rows; now 32/32 pass.
