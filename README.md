# InvestIQ 2.0

**Intelligent Investment, Financial Awareness & Cybersecurity Platform**  
*Explore. Analyze. Protect. Invest.*

InvestIQ 2.0 is a local educational Streamlit application that brings together investment discovery, explainable matching, financial calculators, a virtual portfolio, Government savings information, security awareness and on-demand official financial updates.

## 1. Technology

- **Frontend:** Streamlit with custom CSS
- **Application logic:** Python
- **Data analysis:** Pandas and OpenPyXL
- **Charts:** Plotly
- **Local persistence:** SQLite
- **Security checks:** URL/DNS/redirect checks, local trusted-domain list and heuristic message analysis
- **PDF reports:** ReportLab

## 2. Project structure

```text
W_O_C_Internship_Project_InvestIQ_2.0/
├── app.py
├── requirements.txt
├── README.md
├── run_windows.bat
├── config/
│   └── settings.py
├── data/
│   ├── New_Investment_Dataset.xlsx
│   ├── official_sources.csv
│   ├── test_links.csv
│   └── rbi_schemes.py
├── database/
│   ├── db_manager.py
│   ├── schema.sql
│   └── __init__.py
├── modules/
│   ├── dashboard.py
│   ├── investments.py
│   ├── recommendations.py
│   ├── calculators.py
│   ├── portfolio.py
│   ├── watchlist.py
│   ├── rbi_schemes.py
│   ├── security_centre.py
│   ├── official_updates.py
│   ├── reports.py
│   └── settings.py
├── services/
│   ├── investment_engine.py
│   ├── security_engine.py
│   ├── security_tools.py
│   ├── updates_engine.py
│   └── report_engine.py
├── css/
├── assets/
└── tests/
```

## 3. Implemented centres and capabilities

### Investment Intelligence

- Dataset dashboard with investment count, category count, risk distribution and government-backed overview.
- Investment explorer with text search, category, risk, horizon, liquidity and government-backed filters.
- Detailed investment profiles that display the original workbook fields.
- Explainable rule-based recommendations using budget, risk appetite, horizon and objective.
- Risk questionnaire with Conservative, Moderate and Aggressive indicative profiles.
- SIP, lump-sum, compound-interest and goal-planning calculators.
- Virtual portfolio with multiple named portfolios, editable holdings, allocation view and hypothetical growth projections.
- SQLite-backed watchlist.
- Comparison of up to three investment options.
- PDF report generation for dataset overview, watchlist and virtual portfolio.

### RBI & Government Scheme Centre

- Searchable catalogue of RBI-linked Government Securities/access facilities and Government small-savings products.
- Comparison of up to three records, with current interest rates deliberately marked for official verification rather than invented.
- Preliminary eligibility guidance for selected schemes; this is not an official eligibility decision.
- Illustrative calculators for annual compounding, quarterly interest, monthly interest, Treasury Bill discount yield and recurring deposits. User supplies the assumed rate.
- Official source/document directory and scheme FAQ.

### Financial Security Centre

- URL structure, DNS, redirect and trusted official-domain checks with explainable risk indicators.
- QR image decoding when optional QR dependencies and the ZBar runtime are available; decoded URLs are analyzed but never opened automatically.
- SMS and email wording analysis for urgency, credential requests, impersonation and suspicious links.
- Domain DNS lookup and RDAP link.
- Fraud awareness guidance and official reporting channels, including 1930 and relevant portals.
- SQLite scan history with deletion controls. Message body text is not stored by default.

### Official Financial Intelligence

- On-demand fetching from a predefined list of official regulator and Government websites.
- Topic/source filtering, source status, announcement-like link extraction and original notification links.
- Keyword-based highlights (not legal interpretation).
- Saved notifications and deduplicated first-discovered history.

### Shared services

- SQLite persistence for users, watchlists, portfolios, risk assessments, scan history, saved notifications and update discovery history.
- Centralized theme palette and configuration.
- README, Windows setup script and automated tests.

A detailed implementation-vs-limitation checklist for all 39 roadmap capabilities is in [`FEATURE_MATRIX.md`](FEATURE_MATRIX.md).

## 4. Installation on Windows

1. Extract the ZIP file.
2. Open the extracted `W_O_C_Internship_Project_InvestIQ_2.0` folder in VS Code.
3. Double-click `run_windows.bat`.
4. The script creates a virtual environment, installs dependencies and launches Streamlit.
5. Open the local browser URL printed in the terminal (normally `http://localhost:8501`).

Manual PowerShell setup:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

### Demo login

- `investor` / `investiq123`
- `admin` / `admin123`

These accounts are for local classroom demonstrations only. Password digests are stored in the source configuration, but this is **not production authentication**. Do not expose this app publicly with demo credentials. Use a proper authentication provider, secrets management, HTTPS and deployment hardening before public deployment.

## 5. Run tests

From the project folder:

```powershell
python -m unittest discover -s tests -v
```

Tests cover dataset integrity, calculations, recommendation immutability, risk-profile mapping, SQLite operations, URL-domain boundaries, message indicators, scheme catalogue integrity and PDF generation.

## 6. Data integrity

The original `New_Investment_Dataset.xlsx` has been copied without modification. Its first worksheet contains **194 rows × 26 source columns**. The application adds an in-memory `_row_id` field after loading; it does not write to the workbook.

SHA-256:

```text
9971e604a483b7f278b63883a4841c94aca994ac1f16044f275540b401855876
```

All investment matching and exploration uses these supplied records. Missing values remain missing; the app displays a friendly unavailable label rather than inventing source values.

## 7. Important limitations and safety notes

- Investment recommendations are educational, explainable matches, not personalized financial advice or regulated suitability assessments.
- Calculator outputs are estimates using user-entered assumptions. They are not guaranteed returns and do not model every tax, fee, product-specific rule or market condition.
- RBI Retail Direct is an access platform for eligible Government Securities. PPF, NSC, SCSS, Sukanya Samriddhi and similar products are Government small-savings schemes, not RBI-issued products.
- Current rates, scheme eligibility, maturity, tax and withdrawal rules can change. The app does not claim to hold current official rates; verify the latest notification and effective date on the linked official source.
- The scheme calculators are simplified illustrations and do not implement every current scheme rule.
- URL checks are best-effort indicators. A low risk score does not prove a website is safe; an unknown official-domain match does not prove fraud. Network restrictions and DNS availability affect results.
- QR decoding uses `pyzbar` and Pillow. On Windows, `pyzbar` may additionally require the ZBar runtime. If unavailable, the QR tab reports the missing dependency; other app features continue to work.
- SMS/email analysis is heuristic, not forensic authentication. The message text is not stored by default; do not paste secrets or sensitive personal information.
- Official updates are fetched only when the user requests a check. Website structure, network access and anti-bot controls can affect extraction. This local Streamlit app does not monitor sources while closed or send push alerts; that requires a separately deployed scheduler and notification service.
- SQLite storage is intended for a local, single-user/classroom instance. It is not a multi-user production database.

## 8. Troubleshooting

- If Streamlit does not start, activate `.venv` and run `pip install -r requirements.txt` again.
- If the workbook is reported missing, confirm `data/New_Investment_Dataset.xlsx` exists and that you launched `app.py` from the extracted project folder.
- If an official source cannot be fetched, check your internet connection and open the source link directly.
- If the QR scanner reports a missing runtime, install the ZBar runtime for Windows or use the URL scanner with a URL you have decoded through a trusted QR utility.
- The local SQLite file is created at `database/investiq.sqlite3` on first run. Back it up before deleting or moving the project.
