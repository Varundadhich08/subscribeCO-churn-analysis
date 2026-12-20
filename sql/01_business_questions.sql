-- =====================================================================
-- SubscribeCo Churn Analysis | Chapter 3: Interrogating the Data (SQL)
-- Database: PostgreSQL   |   Table: customers (7,043 rows)
-- 12 queries, basic -> advanced. Each answers ONE business question
-- and ends with a one-line plain-English insight.
-- Tip: AVG(churn_flag) = churn rate, because churn_flag is 1 (left) or 0 (stayed).
-- =====================================================================


-- ---------------------------------------------------------------------
-- Q01 | BASIC | Business Q1: How big is our churn problem?
-- Skills: COUNT, SUM, AVG, ROUND
-- ---------------------------------------------------------------------
SELECT
    COUNT(*)                              AS total_customers,
    SUM(churn_flag)                       AS churned_customers,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct
FROM customers;
-- INSIGHT: 1,869 of 7,043 customers left last month: a 26.5% churn rate, so roughly 1 in 4 customers.


-- ---------------------------------------------------------------------
-- Q02 | BASIC | Business Q1: How much money walked out the door?
-- Skills: SUM with FILTER (a clean alternative to CASE WHEN inside SUM)
-- ---------------------------------------------------------------------
SELECT
    ROUND(SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes'), 0)        AS monthly_revenue_lost_inr,
    ROUND(SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes') * 12, 0)   AS yearly_revenue_lost_inr,
    ROUND(SUM(monthly_charges_inr), 0)                                     AS total_monthly_revenue_inr,
    ROUND(100.0 * SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes')
                / SUM(monthly_charges_inr), 2)                             AS pct_revenue_lost
FROM customers;
-- INSIGHT: churned customers took ₹1.18 Cr of monthly revenue (₹14.2 Cr a year), which is 30.5% of monthly revenue; churners pay MORE than average.


-- ---------------------------------------------------------------------
-- Q03 | BASIC | Business Q2: Does contract type affect churn?
-- Skills: GROUP BY, ORDER BY
-- ---------------------------------------------------------------------
SELECT
    contract,
    COUNT(*)                              AS customers,
    SUM(churn_flag)                       AS churned,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct
FROM customers
GROUP BY contract
ORDER BY churn_rate_pct DESC;
-- INSIGHT: month-to-month customers churn at 42.7%, about 15x the 2.8% rate of two-year contract customers.


-- ---------------------------------------------------------------------
-- Q04 | BASIC | Business Q2: Which payment methods have the most churn?
-- Skills: GROUP BY, AVG of money columns
-- ---------------------------------------------------------------------
SELECT
    payment_method,
    COUNT(*)                                  AS customers,
    ROUND(100.0 * AVG(churn_flag), 2)         AS churn_rate_pct,
    ROUND(AVG(monthly_charges_inr), 0)        AS avg_monthly_bill_inr
FROM customers
GROUP BY payment_method
ORDER BY churn_rate_pct DESC;
-- INSIGHT: electronic-check payers churn at 45.3%, about 3x the rate of customers on automatic bank or card payments (15–17%).


-- ---------------------------------------------------------------------
-- Q05 | INTERMEDIATE | Business Q2: When in their lifetime do customers leave?
-- Skills: CASE WHEN to build our own buckets, GROUP BY on an expression
-- ---------------------------------------------------------------------
SELECT
    CASE
        WHEN tenure_months <= 6  THEN '1. 0-6 months'
        WHEN tenure_months <= 12 THEN '2. 7-12 months'
        WHEN tenure_months <= 24 THEN '3. 13-24 months'
        WHEN tenure_months <= 48 THEN '4. 25-48 months'
        ELSE                          '5. 49-72 months'
    END                                   AS tenure_bucket,
    COUNT(*)                              AS customers,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct
FROM customers
GROUP BY 1
ORDER BY 1;
-- INSIGHT: more than half (52.9%) of customers in their first 6 months leave; after 4 years, churn falls to 9.5%. The first months are the danger zone.


-- ---------------------------------------------------------------------
-- Q06 | INTERMEDIATE | Business Q2: How different are leavers from stayers?
-- Skills: GROUP BY on the outcome, several KPIs at once
-- ---------------------------------------------------------------------
SELECT
    churn,
    COUNT(*)                                   AS customers,
    ROUND(AVG(tenure_months), 1)               AS avg_tenure_months,
    ROUND(AVG(monthly_charges_inr), 0)         AS avg_monthly_bill_inr,
    ROUND(AVG(total_charges_inr), 0)           AS avg_lifetime_value_inr,
    ROUND(AVG(num_addon_services), 2)          AS avg_addon_services
FROM customers
GROUP BY churn;
-- INSIGHT: leavers stayed only 18 months on average (vs 37.6 for stayers) but paid about ₹1,120 MORE per month: we lose newer customers on bigger bills.


-- ---------------------------------------------------------------------
-- Q07 | INTERMEDIATE | Business Q3: Does tech support protect internet customers?
-- Skills: GROUP BY two columns, WHERE, HAVING
-- ---------------------------------------------------------------------
SELECT
    internet_service,
    tech_support,
    COUNT(*)                              AS customers,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct
FROM customers
WHERE internet_service <> 'No'
GROUP BY internet_service, tech_support
HAVING COUNT(*) >= 100                    -- ignore tiny groups that could mislead
ORDER BY churn_rate_pct DESC;
-- INSIGHT: fiber customers WITHOUT tech support churn at 49.4%; with tech support it drops to 22.6%. Support roughly halves fiber churn.


-- ---------------------------------------------------------------------
-- Q08 | INTERMEDIATE | Business Q2: Which household types are most at risk?
-- Skills: CASE WHEN combining several columns into one segment label
-- ---------------------------------------------------------------------
SELECT
    CASE
        WHEN senior_citizen = 'Yes' AND partner = 'No'     THEN 'Senior, living alone'
        WHEN senior_citizen = 'Yes'                         THEN 'Senior, with partner'
        WHEN partner = 'No' AND dependents = 'No'           THEN 'Under 65, single, no dependents'
        WHEN dependents = 'Yes'                             THEN 'Under 65, family with dependents'
        ELSE                                                     'Under 65, couple, no dependents'
    END                                   AS household_segment,
    COUNT(*)                              AS customers,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct
FROM customers
GROUP BY 1
ORDER BY churn_rate_pct DESC;
-- INSIGHT: seniors living alone churn the most (48.9%), more than 3x the 15.1% rate of under-65 families with dependents.


-- ---------------------------------------------------------------------
-- Q09 | ADVANCED | Business Q3: Do customers with more add-on services stay longer?
-- Skills: CTE (WITH), then aggregate the CTE
-- ---------------------------------------------------------------------
WITH internet_customers AS (
    SELECT customer_id, num_addon_services, churn_flag, monthly_charges_inr
    FROM customers
    WHERE internet_service <> 'No'        -- add-ons need internet, so compare fairly
)
SELECT
    num_addon_services,
    COUNT(*)                              AS customers,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct,
    ROUND(AVG(monthly_charges_inr), 0)    AS avg_monthly_bill_inr
FROM internet_customers
GROUP BY num_addon_services
ORDER BY num_addon_services;
-- INSIGHT: among internet customers, churn falls steadily from 52.2% with 0 add-ons to 5.3% with all 6. Every extra service makes customers "stickier".


-- ---------------------------------------------------------------------
-- Q10 | ADVANCED | KPI: Customer Lifetime Value (CLV) by contract
-- Skills: multiple CTEs, JOIN between CTEs
-- ---------------------------------------------------------------------
WITH contract_stats AS (
    SELECT
        contract,
        COUNT(*)                          AS customers,
        AVG(monthly_charges_inr)          AS avg_monthly_inr,
        AVG(tenure_months)                AS avg_tenure,
        AVG(churn_flag)                   AS churn_rate
    FROM customers
    GROUP BY contract
),
company AS (
    SELECT AVG(total_charges_inr) AS company_avg_clv FROM customers
)
SELECT
    s.contract,
    s.customers,
    ROUND(s.avg_monthly_inr, 0)                         AS avg_monthly_inr,
    ROUND(s.avg_tenure, 1)                              AS avg_tenure_months,
    ROUND(s.avg_monthly_inr * s.avg_tenure, 0)          AS simple_clv_inr,
    ROUND(c.company_avg_clv, 0)                         AS company_avg_clv_inr,
    ROUND(100.0 * s.churn_rate, 2)                      AS churn_rate_pct
FROM contract_stats s
CROSS JOIN company c
ORDER BY simple_clv_inr DESC;
-- INSIGHT: a two-year customer is worth about ₹2.9 lakh vs ₹1.0 lakh for a month-to-month customer, so moving customers onto contracts nearly triples their value.


-- ---------------------------------------------------------------------
-- Q11 | ADVANCED | Business Q5: Which contract + payment combos lose the most money?
-- Skills: window functions SUM() OVER () and RANK() OVER (ORDER BY ...)
-- ---------------------------------------------------------------------
WITH combo AS (
    SELECT
        contract,
        payment_method,
        COUNT(*)                                                   AS customers,
        AVG(churn_flag)                                            AS churn_rate,
        SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes')      AS revenue_lost_inr
    FROM customers
    GROUP BY contract, payment_method
)
SELECT
    RANK() OVER (ORDER BY revenue_lost_inr DESC)                         AS loss_rank,
    contract,
    payment_method,
    customers,
    ROUND(100.0 * churn_rate, 2)                                         AS churn_rate_pct,
    ROUND(revenue_lost_inr, 0)                                           AS monthly_revenue_lost_inr,
    ROUND(100.0 * revenue_lost_inr / SUM(revenue_lost_inr) OVER (), 2)   AS pct_of_all_loss
FROM combo
ORDER BY loss_rank
LIMIT 5;
-- INSIGHT: "Month-to-month + Electronic check" alone causes 55.6% of all lost revenue (53.7% of these customers left): one segment, one clear target.


-- ---------------------------------------------------------------------
-- Q12 | ADVANCED | Business Q4/Q5: How fast do we lose the money? (Pareto curve)
-- Skills: two CTEs, running total with SUM() OVER (ORDER BY ...), COALESCE
-- ---------------------------------------------------------------------
WITH loss_by_month AS (
    SELECT
        tenure_months,
        COUNT(*) FILTER (WHERE churn = 'Yes')                     AS churned,
        COALESCE(SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes'), 0) AS revenue_lost_inr
    FROM customers
    GROUP BY tenure_months
),
running AS (
    SELECT
        tenure_months,
        churned,
        revenue_lost_inr,
        SUM(revenue_lost_inr) OVER (ORDER BY tenure_months)        AS cumulative_lost_inr,
        SUM(revenue_lost_inr) OVER ()                              AS total_lost_inr
    FROM loss_by_month
)
SELECT
    tenure_months,
    churned,
    ROUND(revenue_lost_inr, 0)                                     AS revenue_lost_inr,
    ROUND(100.0 * cumulative_lost_inr / total_lost_inr, 1)         AS cumulative_pct_of_loss
FROM running
WHERE tenure_months IN (1, 3, 6, 12, 24, 36, 48, 72)
ORDER BY tenure_months;
-- INSIGHT: 16% of all lost revenue comes from customers who left in month 1, and about 50% from customers in their first year, so fixing the first 12 months protects half the losses.
