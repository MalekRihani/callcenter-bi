# Build the Power BI report (about 30 minutes)

1. `python etl/run_etl.py` creates the five CSVs in this folder.
2. Power BI Desktop → **Get data → Text/CSV** → load `fact_call`, `dim_date`, `dim_hour`, `dim_agent`, `dim_topic`.
3. **Model view** → relationships (many-to-one, single direction):
   `fact_call[date_key] → dim_date[date_key]`, `fact_call[hour] → dim_hour[hour]`,
   `fact_call[agent_key] → dim_agent[agent_key]`, `fact_call[topic_key] → dim_topic[topic_key]`.
   Mark `dim_date` as date table (column `date`).
4. **New measure** for each line of `measures.dax`.
5. Report page: KPI cards (Total Calls, Abandon Rate %, Avg Speed of Answer, Avg CSAT, SLA 60s %),
   line chart of calls by date, column chart by hour, agent table with conditional formatting,
   slicers for month, agent and topic.

Expected totals (check your measures against them): 5,000 calls · 946 abandoned (18.92%) ·
resolution 89.94% · speed of answer 67.5 s · talk time 224.9 s · CSAT 3.40 · SLA 60s 44.30%.
