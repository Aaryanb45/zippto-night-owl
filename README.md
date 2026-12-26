<img width="1470" height="956" alt="Screenshot 2026-12-27 at 2 16 33 AM" src="https://github.com/user-attachments/assets/86fc8226-6bd0-41cd-bc5b-325b326ad22b" /># Zippto Night Owl

**Are late-night grocery orders making or losing money?**

\<p align="center">   \<a href="[https://zippto-night-owl-45.streamlit.app/](https://zippto-night-owl-45.streamlit.app/)">\<strong>🚀 View Live Dashboard\</strong>\</a>   \&nbsp; | \&nbsp;   \<a href="[https://github.com/Aaryanb45/zippto-night-owl](https://github.com/Aaryanb45/zippto-night-owl)">GitHub Repository\</a> \</p>

**Live Demo:** [https://zippto-night-owl-45.streamlit.app/](https://zippto-night-owl-45.streamlit.app/)

A complete, end-to-end Business Intelligence project analyzing late-night grocery delivery economics using Python, Streamlit, DuckDB, SQL, Pandas and Plotly.


## Dashboard Preview

The interactive dashboard includes:

- Executive Overview
- Unit Economics
- Experiment Analysis
- Data Quality
- 12 Business Questions

<img width="1470" height="956" alt="Screenshot 2026-12-27 at 2 15 15 AM" src="https://github.com/user-attachments/assets/8c48c964-bf87-4134-94cb-e3faab637bb1" />
<img width="1470" height="956" alt="Screenshot 2026-12-27 at 2 15 36 AM" src="https://github.com/user-attachments/assets/aa0d99bb-472d-4f81-8eb0-a3b4db9a101a" />
<img width="1470" height="956" alt="Screenshot 2026-12-27 at 2 15 56 AM" src="https://github.com/user-attachments/assets/1e2ba3c1-b340-4dd6-90ed-bce958043d40" />
<img width="1470" height="956" alt="Screenshot 2026-12-27 at 2 16 20 AM" src="https://github.com/user-attachments/assets/7a9ffcf8-6b77-4add-93eb-dbba9c57ac27" />
![Uploading Screenshot 2026-12-27 at 2.16.33 AM.png…]()

A complete, reproducible analytics project for the India AI Open Round 2 Data Analyst (Gen AI) challenge. It includes a data-cleaning pipeline, DuckDB analytical database, SQL answers to all 12 business questions, a responsive Streamlit dashboard, experiment analysis, tests and a CFO decision memo.

## 1. Features

- Cleans 340k+ raw order rows while preserving raw inputs.
- Deduplicates replicated order IDs and prefers the app copy.
- Normalizes city spelling and converts UTC timestamps to IST.
- Excludes test and non-delivered orders from delivered-order KPIs.
- Links refund rows to original orders.
- Calculates night/day AOV, on-time rate, refund rate and contribution margin.
- Allocates night-store costs across all store-nights, including zero-order nights.
- Measures free-delivery experiment lift at customer level, including zero-order users.
- Provides five dashboard views and downloadable answer/audit files.
- Includes SQL queries, methodology, CFO memo and automated tests.

## 2. Technology

- Python 3.11+
- Streamlit for the interactive application
- Pandas and NumPy for data preparation
- DuckDB for local analytical storage and SQL
- Plotly for interactive visualizations
- SciPy for statistical testing
- Pytest for automated tests

## 3. Project structure

```text
zippto_night_owl/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── data/
│   ├── raw/                 # Original challenge files
│   └── processed/           # Generated Parquet, DuckDB and audit JSON
├── reports/
│   ├── cfo_memo.md
│   └── methodology.md
├── sql/
│   └── answers.sql
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── cleaning.py
│   ├── analytics.py
│   └── pipeline.py
└── tests/
    ├── test_cleaning.py
    └── test_analytics.py
```

## 4. Local installation

### Prerequisites
- Python 3.11 or newer
- Git
- 2 GB+ free disk space recommended

### macOS / Linux

```bash
cd zippto_night_owl
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows PowerShell

```powershell
cd zippto_night_owl
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Run the data pipeline

From the project root:

```bash
python -m src.pipeline
```

The pipeline creates:
- `data/processed/cleaned_orders.parquet`
- `data/processed/zippto.duckdb`
- `data/processed/data_quality.json`

It also prints the data-quality audit and the 12 business answers.

## 6. Run the dashboard

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

Dashboard sections:
1. Executive overview
2. Unit economics
3. Experiment analysis
4. Data quality
5. 12 business questions

## 7. Run tests

```bash
pytest -q
```

## 8. Run SQL

Open `data/processed/zippto.duckdb` with DuckDB or use Python:

```bash
python -c "import duckdb; c=duckdb.connect('data/processed/zippto.duckdb', read_only=True); print(c.sql('select count(*) from clean_orders').df())"
```

The full query set is in `sql/answers.sql`.

## 9. Deployment to Streamlit Community Cloud

1. Create a public GitHub repository.
2. Push this project to the repository, including the challenge data if its sharing terms permit.
3. Confirm `requirements.txt` and `app.py` are at the repository root.
4. Open Streamlit Community Cloud and create an app from the repository.
5. Set the main file path to `app.py`.
6. Deploy. The first app start runs the data pipeline and creates the local DuckDB database.

For a production deployment with persistent storage, scheduled refreshes, multiple users or larger datasets, move the DuckDB file to managed object storage or a server database and add a scheduled pipeline.

## 10. GitHub publishing

```bash
git init
git add .
git commit -m "Build Zippto Night Owl analytics"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/zippto-night-owl.git
git push -u origin main
```

Replace the remote URL with your own public repository URL.

## 11. Submission checklist

- [ ] Public GitHub repository with SQL/notebook source
- [ ] Dashboard deployed and opens without login
- [ ] Report published with all 12 answers and one-page CFO memo
- [ ] Dashboard numbers match SQL and report
- [ ] Run `python -m src.pipeline` successfully
- [ ] Run `pytest -q` successfully
- [ ] Confirm data sharing permission before publishing raw challenge data

## 12. Important analytical assumptions

See `reports/methodology.md` for complete definitions. Key assumptions:
- Naive timestamps are IST; `Z` timestamps are UTC.
- Duplicate IDs retain the app record.
- Refunds are linked to their original delivered order by the `-R` suffix.
- AOV is based on delivered GMV; refunds are measured separately.
- Night-store costs include all night-enabled store-nights, even with zero orders.
- Experiment analysis uses all assigned customers, including those with no night orders.

## 13. Security and privacy

This project uses no credentials, API keys or external customer services. Do not publish any data unless the challenge terms permit it. The supplied challenge data is bundled locally for reproducibility; remove it from a public repository if redistribution is not authorized.
