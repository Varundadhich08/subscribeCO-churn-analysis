-- =====================================================================
-- SubscribeCo Churn Analysis | Step 0: create the database table
-- Run this in pgAdmin (Query Tool) or psql, connected to your database.
-- =====================================================================

-- 1. (Run once, connected to the default "postgres" database)
-- CREATE DATABASE subscribeco;

-- 2. Connect to "subscribeco", then create the table.
--    Column names match data/processed/churn_clean.csv exactly, in the same order.
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id          VARCHAR(20) PRIMARY KEY,  -- one row = one unique customer
    gender               VARCHAR(10),
    senior_citizen       VARCHAR(3),               -- 'Yes' / 'No'
    partner              VARCHAR(3),
    dependents           VARCHAR(3),
    tenure_months        INTEGER,
    phone_service        VARCHAR(3),
    multiple_lines       VARCHAR(3),
    internet_service     VARCHAR(20),              -- 'DSL' / 'Fiber optic' / 'No'
    online_security      VARCHAR(3),
    online_backup        VARCHAR(3),
    device_protection    VARCHAR(3),
    tech_support         VARCHAR(3),
    streaming_tv         VARCHAR(3),
    streaming_movies     VARCHAR(3),
    contract             VARCHAR(20),              -- 'Month-to-month' / 'One year' / 'Two year'
    paperless_billing    VARCHAR(3),
    payment_method       VARCHAR(40),
    monthly_charges      NUMERIC(10,2),            -- USD (original)
    total_charges        NUMERIC(12,2),            -- USD (original)
    churn                VARCHAR(3),               -- 'Yes' / 'No'
    churn_flag           SMALLINT,                 -- 1 = left, 0 = stayed
    monthly_charges_inr  NUMERIC(12,2),            -- ₹ at $1 = ₹85
    total_charges_inr    NUMERIC(14,2),            -- ₹ at $1 = ₹85
    tenure_group         VARCHAR(20),
    num_addon_services   SMALLINT                  -- 0 to 6
);

-- 3. Load the CSV. Option A (psql, works from your own computer):
--    \copy customers FROM 'C:/Users/<you>/Desktop/churn customer/data/processed/churn_clean.csv' WITH (FORMAT csv, HEADER true);
--
--    Option B: pgAdmin -> right-click table "customers" -> Import/Export Data
--              -> Import, choose the file, Format = csv, Header = ON.
--
--    Option C: run  python scripts/load_to_postgres.py  (uses pandas + SQLAlchemy).

-- 4. Check the load worked: should return 7043
SELECT COUNT(*) AS total_rows FROM customers;
