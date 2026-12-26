
# Zippto Night Owl

**Are late-night grocery orders making or losing money?**

<p align="center">
  <a href="https://zippto-night-owl-45.streamlit.app/">
    <strong>🚀 View Live Dashboard</strong>
  </a>
  &nbsp; | &nbsp;
  <a href="https://github.com/Aaryanb45/zippto-night-owl">
    GitHub Repository
  </a>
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

<p align="center">
  <img src="https://github.com/user-attachments/assets/8c48c964-bf87-4134-94cb-e3faab637bb1" width="100%" alt="Zippto Executive Overview"/>
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/aa0d99bb-472d-4f81-8eb0-a3b4db9a101a" width="100%" alt="Zippto Unit Economics"/>
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/1e2ba3c1-b340-4dd6-90ed-bce958043d40" width="100%" alt="Zippto Experiment Analysis"/>
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/7a9ffcf8-6b77-4add-93eb-dbba9c57ac27" width="100%" alt="Zippto Data Quality"/>
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/86fc8226-6bd0-41cd-bc5b-325b326ad22b" width="100%" alt="Zippto Business Questions"/>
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

## Dashboard

**Live application:** https://zippto-night-owl-45.streamlit.app/

**Source code:** https://github.com/Aaryanb45/zippto-night-owl

---

*Built as an end-to-end Business Intelligence project for late-night grocery delivery analytics.*
