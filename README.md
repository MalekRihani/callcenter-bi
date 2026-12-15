# Call Centre BI: Data Warehouse, ETL and KPI Dashboard 📞📊

End-to-end **Business Intelligence** project on call-centre data: an **ETL pipeline** loads raw call logs into a **star-schema data warehouse**, **SQL views** compute the standard contact-centre KPIs, and an **interactive dashboard** lets managers filter by month, agent and topic. A **Power BI-ready** model (CSV star schema + DAX measures) is included.

**▶ Live dashboard:** https://malekrihani.vercel.app/projects/callcenter-bi/

**Stack:** Python (pandas) · SQL (SQLite, portable to SQL Server / MySQL) · star schema · DAX · HTML/CSS/JavaScript (Chart.js, SheetJS) · pytest

## Data
PwC Switzerland *Call Centre Trends* practice dataset: **5,000 inbound calls**, 8 agents, 5 topics, 1 Jan – 31 Mar 2021. It is a public training dataset (not a real company's data), widely used for Power BI practice.

## Architecture
```
data/call_center.xlsx ──► etl/run_etl.py ──► warehouse/callcenter.db (SQLite)
   (Extract)              (Transform:            ├── dim_date  (90)   ├── dim_agent (8)
                           types, durations,     ├── dim_hour  (24)   ├── dim_topic (5)
                           quality rules)        └── fact_call (5,000)   + KPI views (sql/kpi_views.sql)
                                          └────► powerbi/*.csv  + measures.dax  → Power BI / Looker Studio
dashboard/index.html  → same KPIs computed in the browser, with filters
```
- **Grain:** one row per inbound call in `fact_call`; surrogate keys to 4 dimensions.
- **Data-quality rules enforced in the ETL** (the load fails if broken): abandoned calls have no speed of answer, talk time or rating; answered calls always have them; abandoned calls are never "resolved"; call ids are unique.
- **Tests** (`tests/test_warehouse.py`): row counts match the source, no orphan foreign keys, KPIs reconcile across agent / topic / hour views, rating range 1–5.

## KPIs (whole period, from `v_kpi_overall`)
| Total calls | Abandoned | Abandon rate | Resolution rate | Avg speed of answer | Avg talk time | CSAT (1–5) | SLA ≤ 60 s |
|---|---|---|---|---|---|---|---|
| 5,000 | 946 | 18.92% | 89.94% | 67.5 s | 3 min 45 s | 3.40 | 44.30% |

## Findings
- **Service level is the main problem:** only **44.3%** of answered calls are picked up within 60 s, and almost 1 call in 5 is abandoned.
- **Lunch hour is the weak spot:** 12:00–13:00 has the highest abandon rate (**21.2%**), and 09:00–10:00 is second (20.3%), so staffing at opening and lunch should be reviewed first.
- **Agents are close to each other:** abandon rate ranges from 17.4% (Dan) to 20.9% (Diane), CSAT from 3.33 (Joe) to 3.47 (Martha). No agent is an outlier, which points to a capacity / scheduling issue more than an individual one.
- **February and March** have a higher abandon rate (19.7%, 19.3%) than January (17.9%) with fewer calls, worth checking against staffing.

## Run it
```bash
pip install -r requirements.txt
python etl/run_etl.py          # downloads the source file if missing, builds the warehouse + Power BI CSVs
python -m pytest -q tests      # data-quality tests
```
Power BI: follow [powerbi/README.md](powerbi/README.md) (relationships, DAX measures and the totals to check against).

## Files
```
etl/run_etl.py        extract → transform (+ quality rules) → load (SQLite + CSV)
sql/schema.sql        star schema with keys and constraints
sql/kpi_views.sql     KPI views: overall, agent, topic, hour, month
powerbi/              DAX measures + step-by-step guide
dashboard/index.html  interactive dashboard (filters, KPI cards, charts, agent table)
tests/                data-quality tests
```
