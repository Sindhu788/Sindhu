# 4. Kaunsi language kahan use hui

SINDHU ek hi language mein nahi bana. Har hissa us kaam ke hisaab se chuna gaya. Neeche ke number **naape gaye** hain (script
`scripts/book_update_prompts.py`, har hafte dobara): git mein tracked files, sirf code (khaali lines nahi gini), aur ye cheezein bahar:
vendor, build, `.dart_tool`, node_modules, venv, generated files (jaise `app_localizations*.dart`), minified files, docs aur strategy data.

## Ek nazar mein

| hissa | languages / frameworks | kyun |
|---|---|---|
| Server / cloud | Python + FastAPI, pandas / numpy, psycopg2, ccxt | Python mein data aur research ki sab se achi libraries; FastAPI tez aur saaf API deta hai. |
| Local PC tools + research | Python (research, backtests), PowerShell / Batch (Windows scripts) | laptop par lambe research kaam aur Windows ke helpers. |
| Web dashboard | JavaScript (bina framework), CSS, HTML | build step nahi, tez load, strict CSP ke saath. |
| Mobile app | Dart (Flutter), Kotlin / Gradle (Android) | ek code se poori Android app; build GitHub Actions par. |
| Offline demo app | Dart (Flutter) | bina internet, sample data, alag app id. |
| Web demo | Python (FastAPI) + plain JavaScript / CSS / HTML | asli server se bilkul alag; Flutter web ki jagah halka aur strict CSP ke qabil. |
| Database (SQL) | PostgreSQL (Supabase) SQL migrations + rollback | har nayi table ke saath RLS aur wapas jaane ka rasta. |
| CI/CD | YAML (GitHub Actions, Render) | har push par tests; releases cloud mein sign hoti hain. |
| Telegram bot | Python (Telegram Bot HTTP API) | server ke andar hi; alag library ki zaroorat nahi. |
| Tests | Python (pytest), Dart (flutter_test), Playwright (Python) | har feature ke saath test; ~3,700 server tests. |

## Har hissa: files aur lines (naapa hua)

### Server / cloud

| language | files | lines |
|---|---|---|
| Python | 425 | 77,304 |
| **kul** | 425 | **77,304** |

![Server / cloud](assets/lang_server_cloud_light.svg)

### Local PC tools + research

| language | files | lines |
|---|---|---|
| Python | 220 | 18,514 |
| PowerShell | 16 | 300 |
| Batch | 8 | 85 |
| **kul** | 244 | **18,899** |

![Local PC tools + research](assets/lang_local_pc_tools_research_light.svg)

### Web dashboard

| language | files | lines |
|---|---|---|
| JavaScript | 34 | 19,065 |
| CSS | 4 | 2,203 |
| Python | 14 | 1,679 |
| HTML | 6 | 369 |
| **kul** | 58 | **23,316** |

![Web dashboard](assets/lang_web_dashboard_light.svg)

### Mobile app

| language | files | lines |
|---|---|---|
| Dart | 38 | 6,921 |
| ARB (translations) | 2 | 1,321 |
| XML (Android) | 12 | 178 |
| Kotlin | 2 | 114 |
| Kotlin (Gradle) | 3 | 106 |
| Python | 2 | 100 |
| YAML | 3 | 62 |
| **kul** | 62 | **8,802** |

![Mobile app](assets/lang_mobile_app_light.svg)

### Offline demo app

| language | files | lines |
|---|---|---|
| Dart | 4 | 673 |
| XML (Android) | 7 | 104 |
| Kotlin (Gradle) | 3 | 99 |
| YAML | 2 | 46 |
| Kotlin | 1 | 4 |
| **kul** | 17 | **926** |

![Offline demo app](assets/lang_offline_demo_app_light.svg)

### Web demo

| language | files | lines |
|---|---|---|
| JavaScript | 1 | 421 |
| Python | 2 | 379 |
| CSS | 1 | 149 |
| HTML | 1 | 24 |
| **kul** | 5 | **973** |

![Web demo](assets/lang_web_demo_light.svg)

### Database (SQL)

| language | files | lines |
|---|---|---|
| SQL | 16 | 327 |
| **kul** | 16 | **327** |

![Database (SQL)](assets/lang_database_sql_light.svg)

### CI/CD

| language | files | lines |
|---|---|---|
| YAML | 6 | 350 |
| TOML | 1 | 10 |
| **kul** | 7 | **360** |

![CI/CD](assets/lang_ci_cd_light.svg)

### Telegram bot

| language | files | lines |
|---|---|---|
| Python | 8 | 3,303 |
| **kul** | 8 | **3,303** |

![Telegram bot](assets/lang_telegram_bot_light.svg)

### Tests

| language | files | lines |
|---|---|---|
| Python | 478 | 42,565 |
| Dart | 11 | 1,403 |
| JavaScript | 2 | 218 |
| **kul** | 491 | **44,186** |

![Tests](assets/lang_tests_light.svg)

## Poora project: language ke hisaab se

| language | lines | hissa |
|---|---|---|
| Python | 143,844 | 80.6 % |
| JavaScript | 19,704 | 11.0 % |
| Dart | 8,997 | 5.0 % |
| CSS | 2,352 | 1.3 % |
| ARB (translations) | 1,321 | 0.7 % |
| YAML | 458 | 0.3 % |
| HTML | 393 | 0.2 % |
| SQL | 327 | 0.2 % |
| PowerShell | 300 | 0.2 % |
| XML (Android) | 282 | 0.2 % |
| Kotlin (Gradle) | 205 | 0.1 % |
| Kotlin | 118 | 0.1 % |
| Batch | 85 | 0.0 % |
| TOML | 10 | 0.0 % |

Kul code: **178,396 lines**.

![Parts](assets/lang_parts_light.svg)

## Code waqt ke saath kaise bada

| mahina (aakhir) | code lines |
|---|---|
| 2026-07 | 35,808 |
| 2026-08 | 47,594 |
| 2026-09 | 104,692 |
| 2026-10 | 109,944 |
| 2026-11 | 179,729 |

Har mahine ke aakhri commit (deploy wali history) par wahi ginti dobara ki gayi (`git ls-tree` + `git cat-file`). Ye pakka hai,
magar sirf us branch ki history ka; doosre branches ka adhoora kaam is mein nahi.

![Growth](assets/code_growth_light.svg)

## Khulasa (5 baatein)

1. Server, research aur tests Python mein: data aur research ki libraries ki wajah se.
2. Web dashboard bina framework ke JavaScript: tez aur strict CSP ke saath.
3. Mobile aur offline demo Flutter (Dart) mein; build sirf GitHub Actions par.
4. Database ki har tabdeeli SQL migration + rollback ke saath.
5. Ye number script se naape gaye hain aur har hafte taaza ho sakte hain.

## Common mistakes / FAQ

- **"Lines zyada = kaam zyada?"** Zaroori nahi; tests aur safai bhi lines badhate hain.
- **"JSON aur docs kyun nahi gine?"** Wo code nahi, data aur likhai hain.
- **"Flutter web kyun nahi?"** Demo website ke liye strict CSP aur halka page chahiye tha.
- **"Kotlin itna kam kyun?"** Android ka sirf zaroori hissa; baaki Flutter.
- **"Ye number kab badlenge?"** Har dafa jab script chale.
