-- Star schema for call-centre performance (grain of fact_call: one inbound call)
CREATE TABLE dim_date  (date_key INTEGER PRIMARY KEY, date TEXT, year INTEGER, month INTEGER,
                        month_name TEXT, week INTEGER, weekday TEXT, is_weekend INTEGER);
CREATE TABLE dim_hour  (hour INTEGER PRIMARY KEY, hour_label TEXT);
CREATE TABLE dim_agent (agent_key INTEGER PRIMARY KEY, agent_name TEXT UNIQUE);
CREATE TABLE dim_topic (topic_key INTEGER PRIMARY KEY, topic_name TEXT UNIQUE);
CREATE TABLE fact_call (
    call_id           TEXT PRIMARY KEY,
    date_key          INTEGER NOT NULL REFERENCES dim_date(date_key),
    hour              INTEGER NOT NULL REFERENCES dim_hour(hour),
    agent_key         INTEGER NOT NULL REFERENCES dim_agent(agent_key),
    topic_key         INTEGER NOT NULL REFERENCES dim_topic(topic_key),
    answered          INTEGER NOT NULL CHECK (answered IN (0, 1)),
    resolved          INTEGER NOT NULL CHECK (resolved IN (0, 1)),
    speed_of_answer_s REAL,     -- NULL when the call was abandoned
    talk_time_s       INTEGER,  -- NULL when the call was abandoned
    satisfaction      REAL      -- 1..5, NULL when the call was abandoned
);
CREATE INDEX ix_fact_date  ON fact_call(date_key);
CREATE INDEX ix_fact_agent ON fact_call(agent_key);
