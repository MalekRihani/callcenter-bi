"""ETL: call-centre Excel export -> star-schema data warehouse (SQLite) + Power BI CSVs.

Extract   data/call_center.xlsx (one row per call)
Transform types, talk time in seconds, abandoned-call flags, hour buckets, data-quality checks
Load      warehouse/callcenter.db  (dim_date, dim_hour, dim_agent, dim_topic, fact_call + KPI views)
          powerbi/*.csv            (same star schema, ready for Power BI / Looker Studio)
Run: python etl/run_etl.py
"""
import sqlite3
import urllib.request
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "call_center.xlsx"
SRC_URL = ("https://raw.githubusercontent.com/globalsmile/Call-Center-Analysis/main/"
           "01%20Call-Center-Dataset.xlsx")
DB = ROOT / "warehouse" / "callcenter.db"
PBI = ROOT / "powerbi"


def extract():
    if not SRC.exists():
        SRC.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(SRC_URL, SRC)
    return pd.read_excel(SRC)


def to_seconds(t):
    if pd.isna(t):
        return None
    h, m, s = (int(x) for x in str(t).split(":"))
    return h * 3600 + m * 60 + s


def transform(raw):
    df = raw.rename(columns={
        "Call Id": "call_id", "Agent": "agent", "Date": "call_date", "Time": "call_time",
        "Topic": "topic", "Answered (Y/N)": "answered", "Resolved": "resolved",
        "Speed of answer in seconds": "speed_of_answer_s", "AvgTalkDuration": "talk_time",
        "Satisfaction rating": "satisfaction"})
    df["call_date"] = pd.to_datetime(df["call_date"]).dt.date
    df["hour"] = df["call_time"].astype(str).str[:2].astype(int)
    df["answered"] = (df["answered"] == "Y").astype(int)
    df["resolved"] = (df["resolved"] == "Y").astype(int)
    df["talk_time_s"] = df["talk_time"].map(to_seconds)
    # data-quality rules: abandoned calls must have no answer metrics, answered calls must have them
    ab, an = df[df.answered == 0], df[df.answered == 1]
    assert ab[["speed_of_answer_s", "talk_time_s", "satisfaction"]].isna().all().all(), "abandoned call with metrics"
    assert an[["speed_of_answer_s", "talk_time_s", "satisfaction"]].notna().all().all(), "answered call without metrics"
    assert ab.resolved.sum() == 0, "abandoned call marked resolved"
    assert df.call_id.is_unique

    dim_agent = pd.DataFrame({"agent_name": sorted(df.agent.unique())})
    dim_agent.insert(0, "agent_key", range(1, len(dim_agent) + 1))
    dim_topic = pd.DataFrame({"topic_name": sorted(df.topic.unique())})
    dim_topic.insert(0, "topic_key", range(1, len(dim_topic) + 1))
    dates = pd.date_range(df.call_date.min(), df.call_date.max())
    dim_date = pd.DataFrame({"date_key": dates.strftime("%Y%m%d").astype(int), "date": dates.date,
                             "year": dates.year, "month": dates.month, "month_name": dates.strftime("%B"),
                             "week": dates.isocalendar().week.values, "weekday": dates.strftime("%A"),
                             "is_weekend": (dates.weekday >= 5).astype(int)})
    dim_hour = pd.DataFrame({"hour": range(24)})
    dim_hour["hour_label"] = dim_hour.hour.map(lambda h: f"{h:02d}:00-{h + 1:02d}:00")

    fact = df.merge(dim_agent, left_on="agent", right_on="agent_name").merge(
        dim_topic, left_on="topic", right_on="topic_name")
    fact["date_key"] = pd.to_datetime(fact.call_date).dt.strftime("%Y%m%d").astype(int)
    fact = fact[["call_id", "date_key", "hour", "agent_key", "topic_key", "answered", "resolved",
                 "speed_of_answer_s", "talk_time_s", "satisfaction"]].sort_values("call_id")
    return {"dim_date": dim_date, "dim_hour": dim_hour, "dim_agent": dim_agent,
            "dim_topic": dim_topic, "fact_call": fact}


def load(tables):
    DB.parent.mkdir(exist_ok=True)
    PBI.mkdir(exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "sql" / "schema.sql").read_text())
    for name, t in tables.items():
        t.to_sql(name, con, if_exists="append", index=False)
        t.to_csv(PBI / f"{name}.csv", index=False)
    con.executescript((ROOT / "sql" / "kpi_views.sql").read_text())
    con.commit()
    return con


if __name__ == "__main__":
    tables = transform(extract())
    con = load(tables)
    for name in tables:
        print(f"{name:10s} {con.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0]:>5} rows")
    print("\nKPIs:", dict(zip([d[0] for d in con.execute('SELECT * FROM v_kpi_overall').description],
                               con.execute('SELECT * FROM v_kpi_overall').fetchone())))
