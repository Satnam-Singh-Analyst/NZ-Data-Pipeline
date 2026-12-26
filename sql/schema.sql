-- Star schema for the SYNTHETIC demo dataset. Apply manually before loading:
--   psql -d nz_pipeline_db -f sql/schema.sql
-- WARNING: DROP ... CASCADE below destroys existing tables of these names.
DROP TABLE IF EXISTS fact_regional_metrics CASCADE;
DROP TABLE IF EXISTS dim_region CASCADE;
DROP TABLE IF EXISTS dim_category CASCADE;

CREATE TABLE dim_region (
    region_id SERIAL PRIMARY KEY,
    region_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE dim_category (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) UNIQUE NOT NULL
);

-- Grain: one row per region x category x quarter.
-- year_quarter is text 'YYYY-Qn' (sorts correctly in that format only);
-- a date dimension with sort keys is the robust design for real data.
CREATE TABLE fact_regional_metrics (
    metric_id SERIAL PRIMARY KEY,
    region_id INT NOT NULL REFERENCES dim_region(region_id),
    category_id INT NOT NULL REFERENCES dim_category(category_id),
    year_quarter VARCHAR(20) NOT NULL,
    metric_value NUMERIC(12, 2) NOT NULL CHECK (metric_value >= 0),
    UNIQUE (region_id, category_id, year_quarter)
);

CREATE INDEX idx_fact_region ON fact_regional_metrics (region_id);
CREATE INDEX idx_fact_category ON fact_regional_metrics (category_id);
CREATE INDEX idx_fact_quarter ON fact_regional_metrics (year_quarter);
