# SubscribeCo: Customer Churn & Retention Analysis

**An end-to-end analytics case study: from a worried stakeholder to a costed retention plan.**

`PostgreSQL` · `Python (pandas, seaborn, scikit-learn)` · `Jupyter` · `Power BI` · `Git`

![Executive Summary dashboard](images/dashboard_page1_executive_summary.png)

---

## 1. The problem

SubscribeCo is a (fictional) subscription company with 7,043 customers. The Head of Customer Success came to the analytics team with this:

> *"We're losing customers and don't know why. Find out who's leaving, why, and what we should do — and show me the money at stake."*

I turned that worry into **5 business questions** and **4 KPIs** ([project brief](docs/01_project_brief.md)):

| # | Business question | KPI |
|---|---|---|
| Q1 | How big is our churn problem? | Churn Rate, Monthly Revenue Lost |
| Q2 | Who is leaving? | Churn Rate by segment, Average Tenure |
| Q3 | Why are they leaving? | Churn Rate by feature, model factors |
| Q4 | Who is likely to leave next? | Churn risk score (Low / Medium / High) |
| Q5 | What should we do, and what is it worth? | Revenue saved, Customer Lifetime Value |

## 2. The headline

> **SubscribeCo lost 26.5% of its customers last month, taking ₹1.18 Cr of monthly revenue (₹14.2 Cr a year).
> Churn is concentrated in month-to-month customers in their first year. Two personas, under half the customer base, cause 83% of the lost revenue.
> Three targeted retention plays could protect an estimated ₹1.3–2.5 Cr a year each, at a fraction of the cost.**

| KPI | Value |
|---|---|
| Churn rate | **26.5%** (1,869 of 7,043) |
| Monthly revenue lost | **₹1.18 Cr** (30.5% of monthly revenue) |
| Yearly revenue lost | **₹14.19 Cr** |
| Average tenure | **32.4 months** (leavers 18.0 vs stayers 37.6) |
| Average customer lifetime value | **₹1.94 L** (two-year contract ₹2.9 L vs month-to-month ₹1.0 L) |

*Money is converted from the source USD at a fixed $1 = ₹85.*

## 3. Approach

| Step | What I did | Output |
|---|---|---|
| **1. Brief** | Turned the stakeholder's worry into questions, KPIs, assumptions and scope | [`docs/01_project_brief.md`](docs/01_project_brief.md) |
| **2. Cleaning** | Fixed text-typed money, 11 blank charges (new customers → 0), duplicate category meanings, inconsistent codes; logged every decision | [`notebooks/01_data_cleaning.ipynb`](notebooks/01_data_cleaning.ipynb), [cleaning log](docs/02_data_cleaning_log.md) |
| **3. SQL** | 12 PostgreSQL queries, from GROUP BY to CTEs and window functions, each with a one-line insight | [`sql/01_business_questions.sql`](sql/01_business_questions.sql), [results](docs/03_sql_results.md) |
| **4. EDA** | 8 insight-titled charts; 5 rule-based customer personas | [`notebooks/02_eda_personas.ipynb`](notebooks/02_eda_personas.ipynb) |
| **5. Model** | Explainable logistic regression → churn probability → Low / Medium / High risk; top factors as odds ratios | [`notebooks/03_churn_risk_model.ipynb`](notebooks/03_churn_risk_model.ipynb) |
| **6. Money** | Revenue lost, 3 costed recommendations, de-duplicated combined estimate, sensitivity table | [`notebooks/04_revenue_impact.ipynb`](notebooks/04_revenue_impact.ipynb) |
| **7. Dashboard** | 3-page Power BI report: Executive Summary → Why They Leave → Action List | [`dashboard/SubscribeCo_Churn_Dashboard.pbip`](dashboard/SubscribeCo_Churn_Dashboard.pbip), [guide](dashboard/powerbi_build_guide.md) |

## 4. Key findings

**① Contracts are the biggest driver.** Month-to-month customers churn at **42.7%**, 15x the **2.8%** of two-year customers.
![Churn by contract](images/01_churn_by_contract.png)

**② The first months are the danger zone.** **52.9%** of customers in months 0–6 leave; after 4 years churn falls to **9.5%**. Customers in their first year account for about **half of all lost revenue**.
![Churn by tenure](images/02_churn_by_tenure.png)

**③ Payment method signals commitment.** Electronic-check payers churn at **45.3%**, about 3x auto-pay customers (15–17%).
![Churn by payment](images/03_churn_by_payment.png)

**④ Our premium product leaks without support.** Fiber customers without tech support churn at **49.4%**; with support, **22.6%**. Every extra add-on lowers churn (from 52% with none to 5% with all six).
![Fiber and tech support](images/04_churn_internet_techsupport.png)

**⑤ One segment causes 56% of lost revenue:** month-to-month customers paying by electronic check.
![Revenue lost by segment](images/07_revenue_lost_by_segment.png)

**⑥ Personas make it actionable.**

| Persona | Rule | Customers | Churn rate | Share of lost revenue |
|---|---|---|---|---|
| **New & Nervous** | Month-to-month, ≤ 12 months | 1,994 | **51.4%** | **49%** |
| **Price-Sensitive Switchers** | Month-to-month, > 12 months, bill ≥ ₹6,000 | 1,221 | **41.6%** | **34%** |
| Steady Basics | Month-to-month, > 12 months, bill < ₹6,000 | 660 | 18.6% | 4% |
| Committed Regulars | 1–2 year contract, < 48 months | 1,222 | 6.9% | 4% |
| Loyal Veterans | 1–2 year contract, ≥ 48 months | 1,946 | 6.7% | 9% |

![Personas](images/08_personas.png)

## 5. Early warning system (churn risk model)

A logistic regression gives every customer a churn probability, grouped into **Low (< 30%)**, **Medium (30–60%)** and **High (≥ 60%)** risk.

| Metric (on 1,409 unseen customers) | Value |
|---|---|
| ROC AUC | **0.84** |
| Accuracy | 79.6% (vs 73.5% for guessing "nobody leaves") |
| Actual churn in the **High** band | **70.8%** |
| Actual churn in the **Low** band | 11.0% |

**Top factors:** two-year contracts (0.27x odds) and one-year contracts (0.50x) protect; longer tenure protects; fiber internet (2.95x) and electronic check (1.46x) raise risk.

Of active customers, **300 are High risk** and **902 are Medium risk**. High-risk customers alone pay **₹2.60 Cr a year**. They are exported as a ranked call list ([`action_list_high_risk.csv`](data/processed/action_list_high_risk.csv)).

![Risk bands work](images/10_risk_band_validation.png)
![Top churn factors](images/11_top_churn_factors.png)

## 6. Recommendations (with the math)

Offers go **only to active Medium/High-risk customers** in each segment, so we don't hand discounts to people who would stay anyway.

| # | Recommendation | Target | Assumption | Revenue saved / yr | Cost / yr | **Net / yr** | ₹ back per ₹1 |
|---|---|---|---|---|---|---|---|
| R1 | **Commit & Save**: 10% off to switch to a 1-year contract | Month-to-month | Keep 20% of leavers | ₹2.47 Cr | ₹26.3 L | **₹2.20 Cr** | ₹9.4 |
| R2 | **Auto-Pay Switch**: ₹500 credit to move off electronic check | E-check payers | Keep 15% | ₹1.29 Cr | ₹3.4 L | **₹1.26 Cr** | ₹37.5 |
| R3 | **Fiber Care**: 3 months free tech support + security | Fiber, no support | Keep 20% | ₹1.94 Cr | ₹8.8 L | **₹1.85 Cr** | ₹21.9 |

**Example (R1):** month-to-month leavers took ₹1.03 Cr/month → keep 20% = ₹20.5 L/month → × 12 = **₹2.47 Cr/year**, minus a ₹26.3 L discount cost = **₹2.20 Cr net**.

**No double counting:** the segments overlap, so the three can't simply be added. Run together, the programs cover 95% of leavers. At a cautious 15% combined retention they protect **≈ ₹2.0 Cr a year (≈ ₹1.6 Cr net)**. That's a floor, not a ceiling.

**Sensitivity:** even if only **10%** of target leavers are kept, every play still nets **₹82 L–₹97 L a year**.

![Recommendations](images/12_recommendations_value.png)

**Also recommended:** a structured onboarding programme for the first 90 days (the "New & Nervous" window), and A/B-testing each offer before a full rollout to measure real (causal) impact.

## 7. Dashboard

| Why They Leave | Action List |
|---|---|
| ![](images/dashboard_page2_why_they_leave.png) | ![](images/dashboard_page3_action_list.png) |

**Open it:** [`dashboard/SubscribeCo_Churn_Dashboard.pbip`](dashboard/SubscribeCo_Churn_Dashboard.pbip) in Power BI Desktop (3 pages, 29 visuals, 33 DAX measures, what-if retention slider). It's a Power BI Project generated from code (`scripts/build_powerbi_project.py`), so the whole report is reviewable text in Git.

*Images above are design mockups made from the same data; the build walkthrough, DAX and theme are in [`dashboard/`](dashboard/powerbi_build_guide.md).*

## 8. Limitations & next steps

- **One-month snapshot:** no history over time, so the model is trained and applied on the same period. Next: train on month *t*, validate on month *t+1*.
- **Correlation ≠ causation:** factors show who leaves, not why for certain. Next: A/B-test the offers.
- **Missing data:** no support tickets, product usage, NPS or competitor pricing. These would sharpen the "why".
- **Retention rates are assumptions:** shown with a sensitivity range, not as promises.

## 9. Repository structure

```
├── data/
│   ├── raw/telco_churn_raw.csv          # original data (never edited)
│   └── processed/                       # clean data, scored customers, action list
├── docs/                                # brief, cleaning log, SQL results, interview prep
├── sql/                                 # PostgreSQL table + 12 business queries
├── notebooks/                           # 01 cleaning → 02 EDA → 03 model → 04 money
├── dashboard/                           # Power BI project (.pbip), guide, DAX measures, theme
├── scripts/                             # load to PostgreSQL, run SQL, draw mockups
└── images/                              # all charts and dashboard pages
```

## 10. How to run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m notebook        # run notebooks 01 → 04 in order
python scripts/run_sql_queries.py        # runs all 12 SQL queries (DuckDB, no setup needed)
```

For PostgreSQL: create a database `subscribeco`, then run `sql/00_create_table.sql`, or `python scripts/load_to_postgres.py` (set `$env:PGPASSWORD` first).

**Data:** IBM Telco Customer Churn sample dataset (also on Kaggle as "Telco Customer Churn"), used here as a fictional company's data.

---
*Author: [Your Name] · [LinkedIn] · [Email]*
