-- Standard contact-centre KPIs. SLA = answered within 60 seconds.
CREATE VIEW v_kpi_overall AS
SELECT COUNT(*)                                                  AS total_calls,
       SUM(answered)                                             AS answered_calls,
       COUNT(*) - SUM(answered)                                  AS abandoned_calls,
       ROUND(100.0 * (COUNT(*) - SUM(answered)) / COUNT(*), 2)   AS abandon_rate_pct,
       ROUND(100.0 * SUM(resolved) / SUM(answered), 2)           AS resolution_rate_pct,
       ROUND(AVG(speed_of_answer_s), 1)                          AS avg_speed_of_answer_s,
       ROUND(AVG(talk_time_s), 1)                                AS avg_talk_time_s,
       ROUND(AVG(satisfaction), 2)                               AS avg_csat,
       ROUND(100.0 * SUM(CASE WHEN speed_of_answer_s <= 60 THEN 1 ELSE 0 END) / SUM(answered), 2) AS sla_60s_pct
FROM fact_call;

CREATE VIEW v_kpi_agent AS
SELECT a.agent_name,
       COUNT(*)                                                  AS total_calls,
       SUM(f.answered)                                           AS answered_calls,
       ROUND(100.0 * (COUNT(*) - SUM(f.answered)) / COUNT(*), 2) AS abandon_rate_pct,
       ROUND(100.0 * SUM(f.resolved) / SUM(f.answered), 2)       AS resolution_rate_pct,
       ROUND(AVG(f.speed_of_answer_s), 1)                        AS avg_speed_of_answer_s,
       ROUND(AVG(f.talk_time_s), 1)                              AS avg_talk_time_s,
       ROUND(AVG(f.satisfaction), 2)                             AS avg_csat
FROM fact_call f JOIN dim_agent a USING (agent_key)
GROUP BY a.agent_name;

CREATE VIEW v_kpi_topic AS
SELECT t.topic_name, COUNT(*) AS total_calls,
       ROUND(100.0 * SUM(f.resolved) / SUM(f.answered), 2) AS resolution_rate_pct,
       ROUND(AVG(f.satisfaction), 2) AS avg_csat
FROM fact_call f JOIN dim_topic t USING (topic_key)
GROUP BY t.topic_name;

CREATE VIEW v_kpi_hour AS
SELECT h.hour_label, COUNT(*) AS total_calls,
       ROUND(100.0 * (COUNT(*) - SUM(f.answered)) / COUNT(*), 2) AS abandon_rate_pct
FROM fact_call f JOIN dim_hour h USING (hour)
GROUP BY h.hour, h.hour_label ORDER BY h.hour;

CREATE VIEW v_kpi_month AS
SELECT d.year, d.month, d.month_name, COUNT(*) AS total_calls,
       ROUND(100.0 * (COUNT(*) - SUM(f.answered)) / COUNT(*), 2) AS abandon_rate_pct,
       ROUND(AVG(f.satisfaction), 2) AS avg_csat
FROM fact_call f JOIN dim_date d USING (date_key)
GROUP BY d.year, d.month, d.month_name ORDER BY d.year, d.month;
