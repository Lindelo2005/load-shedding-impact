# ⚡ Load-Shedding Impact & Forecast

A South African data science project that predicts tomorrow's load-shedding
risk and estimates the cost to a business — with a break-even analysis for
backup power.

**🔗 Live demo:** https://load-shedding-impact-7hrdha3wrvnhc4dvskb9yp.streamlit.app

## Problem

Load-shedding costs South African businesses billions of rand every year.
This app answers two questions:

1. **Will there be load-shedding tomorrow?** (prediction)
2. **What does it cost my business, and is backup power worth it?** (decision)

## Data

- **Source**: EskomSePush load-shedding history (GitHub)
- **Coverage**: 2014–2024, 1,522 stage-change events
- **Processed**: forward-filled to **87,861 hourly observations**
- **Stage distribution**: Stage 0 = 72,050 hours, Stage 6 = 1,312 hours

## Approach

1. **Data pipeline** (`src/load_data.py`) — parse timestamps, deduplicate,
   resample to hourly, forward-fill the stage
2. **Prediction** (`src/predict.py`) — Random Forest on daily features
   (max/mean stage, lags 1/2/7, 7-day rolling max) → predict whether
   load-shedding occurs tomorrow
3. **Cost model** (`src/cost_model.py`) — map stage → outage hours → lost
   revenue vs backup cost; break-even comparison
4. **Dashboard** (`app.py`) — Streamlit app with interactive inputs and a
   "Predict tomorrow" button

## Model performance

| Metric | Value |
|--------|-------|
| Accuracy | 85.4% |
| AUC | 0.870 |
| Training days | 3,654 |
| Target balance | 2,755 no-outage / 899 outage |

**Top features**: `any_outage` (25%), `mean_stage` (23%), `max_stage` (20%),
`rolling7_max` (17%) — today's conditions are the strongest signal for tomorrow.

## Features

- **"Predict tomorrow" button** — probability + color-coded risk card
- **Cost calculator** — daily revenue and backup cost inputs → cost table by stage
- **Break-even analysis** — is backup power cheaper than lost revenue?
- **Historical context** — 10 years of stage distribution
- **Live sidebar inputs** — all numbers update instantly

## Limitations

- **Outage hours per stage are an assumption** (Stage 1 ≈ 2h/day … Stage 6 ≈ 12h/day),
  not derived from the data
- Revenue is assumed evenly spread across the day
- Prediction is a simple lag-based model — no weather, no Eskom capacity data
- Data ends March 2024; not a live feed
- Portfolio project — not financial advice

## Tech stack

Python · pandas · scikit-learn · Streamlit

## Run locally

```bash
pip install -r requirements.txt
python src/load_data.py
python src/cost_model.py
python src/predict.py
streamlit run app.py
