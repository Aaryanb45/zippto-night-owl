# Zippto Night Owl

**Are late-night grocery orders making or losing money?**

<p align="center">
  <a href="https://zippto-night-owl-45.streamlit.app/"><strong>🚀 View Live Dashboard</strong></a>
  &nbsp; | &nbsp;
  <a href="https://github.com/Aaryanb45/zippto-night-owl">GitHub Repository</a>
</p>

**Live Demo:** https://zippto-night-owl-45.streamlit.app/

A complete, end-to-end Business Intelligence project analyzing late-night grocery delivery economics using Python, Streamlit, DuckDB, SQL, Pandas and Plotly.

## Dashboard Preview

The interactive dashboard includes:

- Executive Overview
- Unit Economics
- Experiment Analysis
- Data Quality
- 12 Business Questions

### 1. Executive Overview

<p align="center">
  <img src="https://github.com/user-attachments/assets/28c025de-8941-4c11-ae03-84d210704631" width="100%" alt="Zippto Executive Overview"/>
</p>

### 2. Unit Economics

<p align="center">
  <img src="https://github.com/user-attachments/assets/1582df69-b1db-42b7-94b9-de9b45ac2af0" width="100%" alt="Zippto Unit Economics"/>
</p>

### 3. Experiment Analysis

<p align="center">
  <img src="https://github.com/user-attachments/assets/cf7c5dd6-9773-4977-bb96-abffeb23dc3b" width="100%" alt="Zippto Experiment Analysis"/>
</p>

### 4. Data Quality

<p align="center">
  <img src="https://github.com/user-attachments/assets/d7db9a3f-8b30-41fd-a176-2bea62480eed" width="100%" alt="Zippto Data Quality"/>
</p>

### 5. Business Questions

<p align="center">
  <img src="https://github.com/user-attachments/assets/6b3051d9-e2be-4298-b1ea-31c1ce124c8b" width="100%" alt="Zippto Business Questions"/>
</p>

A complete, reproducible analytics project for the India AI Open Round 2 Data Analyst (Gen AI) challenge.

## Features

- Cleans 340k+ raw order rows while preserving raw inputs.
- Deduplicates replicated order IDs and prefers the app copy.
- Normalizes city spelling and converts UTC timestamps to IST.
- Calculates night/day AOV, on-time rate, refund rate and contribution margin.
- Measures free-delivery experiment lift at customer level.
- Provides five dashboard views and downloadable analytical outputs.
- Includes SQL queries, methodology, CFO memo and automated tests.

## Technology Stack

- Python
- Streamlit
- Pandas and NumPy
- DuckDB
- SQL
- Plotly
- SciPy
- Pytest

## Run Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.pipeline
streamlit run app.py
```

## Run Tests

```bash
pytest -q
```

## Project Structure

```text
zippto_night_owl/
├── app.py
├── requirements.txt
├── README.md
├── data/
├── reports/
├── sql/
├── src/
├── tests/
└── ui/
```

## Dashboard Links

- **Live Application:** https://zippto-night-owl-45.streamlit.app/
- **GitHub Repository:** https://github.com/Aaryanb45/zippto-night-owl

---

*Built as an end-to-end Business Intelligence project for late-night grocery delivery analytics.*
