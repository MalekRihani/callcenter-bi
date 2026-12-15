"""Data-quality tests on the warehouse (run after etl/run_etl.py): python -m pytest -q tests"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
con = sqlite3.connect(ROOT / "warehouse" / "callcenter.db")
q = lambda sql: con.execute(sql).fetchall()


def test_row_counts_match_source():
    src = pd.read_excel(ROOT / "data" / "call_center.xlsx")
    assert q("SELECT COUNT(*) FROM fact_call")[0][0] == len(src)


def test_no_orphan_keys():
    for dim, key in [("dim_date", "date_key"), ("dim_agent", "agent_key"), ("dim_topic", "topic_key"), ("dim_hour", "hour")]:
        assert q(f"SELECT COUNT(*) FROM fact_call f LEFT JOIN {dim} d USING ({key}) WHERE d.{key} IS NULL")[0][0] == 0


def test_kpis_reconcile():
    total, answered, abandoned = q("SELECT total_calls, answered_calls, abandoned_calls FROM v_kpi_overall")[0]
    assert answered + abandoned == total
    assert q("SELECT SUM(total_calls) FROM v_kpi_agent")[0][0] == total
    assert q("SELECT SUM(total_calls) FROM v_kpi_topic")[0][0] == total
    assert q("SELECT SUM(total_calls) FROM v_kpi_hour")[0][0] == total


def test_business_rules():
    assert q("SELECT COUNT(*) FROM fact_call WHERE answered = 0 AND (resolved = 1 OR satisfaction IS NOT NULL)")[0][0] == 0
    assert q("SELECT MIN(satisfaction), MAX(satisfaction) FROM fact_call")[0] == (1.0, 5.0)
