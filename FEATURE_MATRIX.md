# InvestIQ 2.0 — Blueprint feature matrix

The original blueprint describes 39 planned capabilities: 34 functional submodules across four centres plus five platform-level capabilities. This matrix distinguishes working local functionality from simplified or deployment-dependent parts.

Legend: **Implemented** = available in this local build; **Limited** = available with stated constraints; **Future / deployment** = requires infrastructure beyond a local Streamlit process.

## Investment Intelligence (9)

| # | Capability | Status | Notes |
|---:|---|---|---|
| 1 | Investment dashboard | Implemented | Dataset counts and category/risk charts; not live market data. |
| 2 | Investment explorer | Implemented | Search, category, risk, horizon, liquidity and government-backed filters. |
| 3 | Explainable recommendation engine | Implemented | Rule-based matching from the original workbook. |
| 4 | Risk profiling | Limited | Indicative questionnaire, not a regulated suitability assessment. |
| 5 | Calculators | Implemented | SIP, lump sum, compound interest and goal planner using assumptions. |
| 6 | Virtual portfolio | Implemented | Local SQLite holdings and hypothetical growth. No trades or live valuations. |
| 7 | Watchlist | Implemented | Local SQLite save/remove. |
| 8 | Compare up to three options | Implemented | Compares source fields without fabricating missing values. |
| 9 | PDF reports | Implemented | Dataset overview, watchlist and portfolio reports. |

## RBI & Government Scheme Centre (7)

| # | Capability | Status | Notes |
|---:|---|---|---|
| 10 | Scheme explorer | Implemented | Catalogue includes RBI-linked securities/access and small-savings products. |
| 11 | Scheme comparison | Limited | Missing/current rate values are marked for official verification. |
| 12 | Eligibility checker | Limited | Preliminary guidance only; official rules determine eligibility. |
| 13 | Scheme calculators | Limited | User-entered rates and simplified scheme-style formulas; not a full rules engine. |
| 14 | Scheme updates | Limited | Official update centre includes Government/RBI sources; not a scheme-specific verified rate feed. |
| 15 | Official documents and portals | Implemented | Direct links to relevant official sources. |
| 16 | Scheme FAQ | Implemented | Educational answers with source-verification caveats. |

## Financial Security Centre (9)

| # | Capability | Status | Notes |
|---:|---|---|---|
| 17 | URL scanner | Implemented | URL, DNS, redirects and risk explanations; network-dependent. |
| 18 | Phishing indicators | Implemented | Lookalike/trusted-domain and URL pattern indicators. |
| 19 | QR scanner | Limited | Optional `pyzbar`/Pillow plus Windows ZBar runtime may be required. Never auto-opens decoded URLs. |
| 20 | SMS scam analyzer | Implemented | Heuristic wording checks; message text is not retained. |
| 21 | Email scam analyzer | Implemented | Heuristic wording checks, not sender authentication. |
| 22 | Domain intelligence | Limited | DNS lookup and external RDAP link; registry data is not fetched/validated inside the app. |
| 23 | Fraud awareness centre | Implemented | Common UPI, KYC, digital-arrest, OTP and impersonation patterns. |
| 24 | Fraud reporting assistance | Implemented | Links/instructions for 1930, cybercrime portal, RBI and SEBI channels. |
| 25 | Security scan history | Implemented | SQLite history with delete controls; message content is not stored. |

## Official Financial Intelligence (9)

| # | Capability | Status | Notes |
|---:|---|---|---|
| 26 | Official notifications feed | Implemented | On-demand page fetching from configured sources. |
| 27 | Official source directory | Implemented | RBI, SEBI, IRDAI, PFRDA, AMFI, exchanges and Government sources. |
| 28 | Category filters | Implemented | Filter by source topic. |
| 29 | Important update highlights | Limited | Keyword-based hints, not legal interpretation. |
| 30 | Original notification access | Implemented | Direct original-page/document links. |
| 31 | Saved notifications | Implemented | SQLite bookmark list. |
| 32 | Update discovery history | Implemented | Deduplicated first-discovered records; publication date is not inferred. |
| 33 | Source status | Implemented | Successful / partial / failed fetch states. |
| 34 | Scheduled monitoring | Future / deployment | Requires a separate worker and notification service; local app does not run while closed. |

## Platform-level capabilities (5)

| # | Capability | Status | Notes |
|---:|---|---|---|
| 35 | Authentication | Limited | Local demo login; not production authentication. |
| 36 | Dashboard and navigation | Implemented | Sidebar navigation and dashboard shortcuts. |
| 37 | Shared database services | Implemented | Parameterized SQLite access layer and schema. |
| 38 | Reporting infrastructure | Implemented | Local PDF generation and download. |
| 39 | Testing and error handling | Implemented | Automated unit tests and user-facing error/limitation messages. |

The project is deliberately explicit about limited items rather than presenting them as fully verified services.
