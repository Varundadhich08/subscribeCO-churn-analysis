# Chapter 3: SQL Results

Results of `sql/01_business_questions.sql` (12 queries) on the clean data (7,043 customers). Money in ₹ at $1 = ₹85.

## Q01 | BASIC | Business Q1: How big is our churn problem?

*Skills: COUNT, SUM, AVG, ROUND*

```sql
SELECT
    COUNT(*)                              AS total_customers,
    SUM(churn_flag)                       AS churned_customers,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct
FROM customers;
```

| total_customers | churned_customers | churn_rate_pct |
|---|---|---|
| 7,043 | 1,869 | 26.54 |

> 💡 **Insight:** 1,869 of 7,043 customers left last month: a 26.5% churn rate, so roughly 1 in 4 customers.

## Q02 | BASIC | Business Q1: How much money walked out the door?

*Skills: SUM with FILTER (a clean alternative to CASE WHEN inside SUM)*

```sql
SELECT
    ROUND(SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes'), 0)        AS monthly_revenue_lost_inr,
    ROUND(SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes') * 12, 0)   AS yearly_revenue_lost_inr,
    ROUND(SUM(monthly_charges_inr), 0)                                     AS total_monthly_revenue_inr,
    ROUND(100.0 * SUM(monthly_charges_inr) FILTER (WHERE churn = 'Yes')
                / SUM(monthly_charges_inr), 2)                             AS pct_revenue_lost
FROM customers;
```

| monthly_revenue_lost_inr | yearly_revenue_lost_inr | total_monthly_revenue_inr | pct_revenue_lost |
|---|---|---|---|
| 11,826,122 | 141,913,467 | 38,769,911 | 30.5 |

> 💡 **Insight:** churned customers took ₹1.18 Cr of monthly revenue (₹14.2 Cr a year), which is 30.5% of monthly revenue; churners pay MORE than average.

## Q03 | BASIC | Business Q2: Does contract type affect churn?

*Skills: GROUP BY, ORDER BY*

```sql
SELECT
    contract,
    COUNT(*)                              AS customers,
    SUM(churn_flag)                       AS churned,
    ROUND(100.0 * AVG(churn_flag), 2)     AS churn_rate_pct
FROM customers
GROUP BY contract
ORDER BY churn_rate_pct DESC;
```

| contract | customers | churned | churn_rate_pct |
|---|---|---|---|
| Month-to-month | 3,875 | 1,655 | 42.71 |
| One year | 1,473 | 166 | 11.27 |
| Two year | 1,695 | 48 | 2.83 |

> 💡 **Insight:** month-to-month customers churn at 42.7%, about 15x the 2.8% rate of two-year contract customers.

## Q04 | BASIC | Business Q2: Which payment methods have the most churn?

*Skills: GROUP BY, AVG of money columns*

```sql
SELECT
    payment_method,
    COUNT(*)                                  AS customers,
    ROUND(100.0 * AVG(churn_flag), 2)         AS churn_rate_pct,
    ROUND(AVG(monthly_charges_inr), 0)        AS avg_monthly_bill_inr
FROM customers
GROUP BY payment_method
ORDER BY churn_rate_pct DESC;
```

| payment_method | customers | churn_rate_pct | avg_monthly_bill_inr |
|---|---|---|---|
| Electronic check | 2,365 | 45.29 | 6,482 |
| Mailed check | 1,612 | 19.11 | 3,733 |
| Bank transfer (automatic) | 1,544 | 16.71 | 5,711 |
| Credit card (automatic) | 1,522 | 15.24 | 5,654 |

> 💡 **Insight:** electronic-check payers churn at 45.3%, about 3x the rate of customers on automatic bank or card payments (15–17%).

## Q05 | INTERMEDIATE | Business Q2: When in their lifetime do customers leave?

*Skills: CASE WHEN to build our own buckets, GROUP BY on an expression*

```sql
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
```

| tenure_bucket | customers | churn_rate_pct |
|---|---|---|
| 1. 0-6 months | 1,481 | 52.94 |
| 2. 7-12 months | 705 | 35.89 |
| 3. 13-24 months | 1,024 | 28.71 |
| 4. 25-48 months | 1,594 | 20.39 |
| 5. 49-72 months | 2,239 | 9.51 |

> 💡 **Insight:** more than half (52.9%) of customers in their first 6 months leave; after 4 years, churn falls to 9.5%. The first months are the danger zone.

## Q06 | INTERMEDIATE | Business Q2: How different are leavers from stayers?

*Skills: GROUP BY on the outcome, several KPIs at once*

```sql
SELECT
    churn,
    COUNT(*)                                   AS customers,
    ROUND(AVG(tenure_months), 1)               AS avg_tenure_months,
    ROUND(AVG(monthly_charges_inr), 0)         AS avg_monthly_bill_inr,
    ROUND(AVG(total_charges_inr), 0)           AS avg_lifetime_value_inr,
    ROUND(AVG(num_addon_services), 2)          AS avg_addon_services
FROM customers
GROUP BY churn;
```

| churn | customers | avg_tenure_months | avg_monthly_bill_inr | avg_lifetime_value_inr | avg_addon_services |
|---|---|---|---|---|---|
| No | 5,174 | 37.6 | 5,208 | 216,742 | 2.14 |
| Yes | 1,869 | 18 | 6,328 | 130,203 | 1.77 |

> 💡 **Insight:** leavers stayed only 18 months on average (vs 37.6 for stayers) but paid about ₹1,120 MORE per month: we lose newer customers on bigger bills.

## Q07 | INTERMEDIATE | Business Q3: Does tech support protect internet customers?

*Skills: GROUP BY two columns, WHERE, HAVING*

```sql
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
```

| internet_service | tech_support | customers | churn_rate_pct |
|---|---|---|---|
| Fiber optic | No | 2,230 | 49.37 |
| DSL | No | 1,243 | 27.76 |
| Fiber optic | Yes | 866 | 22.63 |
| DSL | Yes | 1,178 | 9.68 |

> 💡 **Insight:** fiber customers WITHOUT tech support churn at 49.4%; with tech support it drops to 22.6%. Support roughly halves fiber churn.

## Q08 | INTERMEDIATE | Business Q2: Which household types are most at risk?

*Skills: CASE WHEN combining several columns into one segment label*

```sql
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
```

| household_segment | customers | churn_rate_pct |
|---|---|---|
| Senior, living alone | 569 | 48.86 |
| Senior, with partner | 573 | 34.55 |
| Under 65, single, no dependents | 2,719 | 31.15 |
| Under 65, couple, no dependents | 1,163 | 20.81 |
| Under 65, family with dependents | 2,019 | 15.06 |

> 💡 **Insight:** seniors living alone churn the most (48.9%), more than 3x the 15.1% rate of under-65 families with dependents.

## Q09 | ADVANCED | Business Q3: Do customers with more add-on services stay longer?

*Skills: CTE (WITH), then aggregate the CTE*

```sql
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
```

| num_addon_services | customers | churn_rate_pct | avg_monthly_bill_inr |
|---|---|---|---|
| 0 | 693 | 52.24 | 4,980 |
| 1 | 966 | 45.76 | 5,574 |
| 2 | 1,033 | 35.82 | 6,155 |
| 3 | 1,118 | 27.37 | 6,809 |
| 4 | 852 | 22.3 | 7,461 |
| 5 | 571 | 12.43 | 7,835 |
| 6 | 284 | 5.28 | 8,446 |

> 💡 **Insight:** among internet customers, churn falls steadily from 52.2% with 0 add-ons to 5.3% with all 6. Every extra service makes customers "stickier".

## Q10 | ADVANCED | KPI: Customer Lifetime Value (CLV) by contract

*Skills: multiple CTEs, JOIN between CTEs*

```sql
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
```

| contract | customers | avg_monthly_inr | avg_tenure_months | simple_clv_inr | company_avg_clv_inr | churn_rate_pct |
|---|---|---|---|---|---|---|
| Two year | 1,695 | 5,165 | 56.7 | 293,064 | 193,777 | 2.83 |
| One year | 1,473 | 5,529 | 42 | 232,471 | 193,777 | 11.27 |
| Month-to-month | 3,875 | 5,644 | 18 | 101,797 | 193,777 | 42.71 |

> 💡 **Insight:** a two-year customer is worth about ₹2.9 lakh vs ₹1.0 lakh for a month-to-month customer, so moving customers onto contracts nearly triples their value.

## Q11 | ADVANCED | Business Q5: Which contract + payment combos lose the most money?

*Skills: window functions SUM() OVER () and RANK() OVER (ORDER BY ...)*

```sql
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
```

| loss_rank | contract | payment_method | customers | churn_rate_pct | monthly_revenue_lost_inr | pct_of_all_loss |
|---|---|---|---|---|---|---|
| 1 | Month-to-month | Electronic check | 1,850 | 53.73 | 6,571,826 | 55.57 |
| 2 | Month-to-month | Bank transfer (automatic) | 589 | 34.13 | 1,287,916 | 10.89 |
| 3 | Month-to-month | Mailed check | 893 | 31.58 | 1,278,774 | 10.81 |
| 4 | Month-to-month | Credit card (automatic) | 543 | 32.78 | 1,133,488 | 9.58 |
| 5 | One year | Electronic check | 347 | 18.44 | 495,278 | 4.19 |

> 💡 **Insight:** "Month-to-month + Electronic check" alone causes 55.6% of all lost revenue (53.7% of these customers left): one segment, one clear target.

## Q12 | ADVANCED | Business Q4/Q5: How fast do we lose the money? (Pareto curve)

*Skills: two CTEs, running total with SUM() OVER (ORDER BY ...), COALESCE*

```sql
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
```

| tenure_months | churned | revenue_lost_inr | cumulative_pct_of_loss |
|---|---|---|---|
| 1 | 380 | 1,879,775 | 15.9 |
| 3 | 94 | 527,425 | 26.2 |
| 6 | 40 | 258,689 | 35.9 |
| 12 | 38 | 249,216 | 49.6 |
| 24 | 23 | 158,959 | 66.2 |
| 36 | 10 | 74,443 | 77.1 |
| 48 | 9 | 63,929 | 85.9 |
| 72 | 6 | 49,406 | 100 |

> 💡 **Insight:** 16% of all lost revenue comes from customers who left in month 1, and about 50% from customers in their first year, so fixing the first 12 months protects half the losses.

---

## ⚠️ Common beginner mistakes in SQL
1. **Integer division:** `SUM(churn_flag) / COUNT(*)` can return 0 in PostgreSQL, because whole number ÷ whole number gives a whole number. Multiply by `100.0` first.
2. **Forgetting GROUP BY columns:** every non-aggregated column in SELECT must be in GROUP BY.
3. **Using WHERE instead of HAVING:** WHERE filters rows *before* grouping; HAVING filters groups *after*.
4. **Comparing unfair groups:** add-ons need internet, so Q09 only looks at internet customers.
5. **Trusting tiny groups:** a 100% churn rate on 3 customers means nothing. Use `HAVING COUNT(*) >= 100`.
6. **Window vs GROUP BY confusion:** `SUM() OVER ()` keeps every row and adds the total beside it; GROUP BY collapses rows.

## ✅ Chapter summary
**What I built:** 12 SQL queries, from basic counts to CTEs and window functions, each answering a business question with a one-line insight.

**What I learned:** `AVG(flag)` gives a rate, CASE WHEN builds custom segments, CTEs make long queries readable, and window functions show each group's share of the total.

**💬 Interview line:**
> *"Using window functions, I found that one segment, month-to-month customers paying by electronic check, caused 55% of all lost revenue. That turned a vague churn problem into one clear target."*
