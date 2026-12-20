# Chapter 1: Project Brief

**Client:** SubscribeCo (a fictional subscription company)
**Stakeholder:** Head of Customer Success
**Analyst:** [Your Name], Data Analyst
**Data:** Telco Customer Churn dataset (IBM sample data, also on Kaggle), 7,043 customers × 21 columns, used here as SubscribeCo's customer base

---

## 1. The problem, in the stakeholder's words

> "We're losing customers and don't know why. Find out who's leaving, why, and what we should do — and show me the money at stake."

## 2. Five business questions

| # | Question | Why it matters |
|---|---|---|
| Q1 | **How big is our churn problem?** What % of customers left, and how much monthly revenue left with them? | Sizes the problem with one headline number |
| Q2 | **Who is leaving?** Which groups (contract, tenure, payment method, senior citizens) churn most? | Tells us *where* to focus |
| Q3 | **Why are they leaving?** Which services, prices and account features are linked to churn? | Tells us *what to fix* |
| Q4 | **Who is likely to leave next?** Can we give every current customer a risk score? | Lets the team act *before* customers leave |
| Q5 | **What should we do, and what is it worth?** Which 3 actions save the most revenue? | Turns analysis into decisions and money |

## 3. Four KPIs

| KPI | Plain-English meaning | Formula |
|---|---|---|
| **Churn Rate** | Out of 100 customers, how many left last month | `churned customers ÷ total customers × 100` |
| **Monthly Revenue Lost** | Monthly money that walked out the door | `SUM(monthly charges) where churn = Yes` (in ₹) |
| **Average Tenure** | How many months a customer stays, on average | `AVG(tenure)`, compared for churned vs stayed |
| **Customer Lifetime Value (CLV)** | Money one customer brings in over their whole time with us | Simple historical version: `AVG(total charges)`; by segment: `avg monthly charge × avg tenure` |

## 4. Traceability map (question → KPI → where it's answered)

| Question | KPI | Answered in |
|---|---|---|
| Q1 How big? | Churn Rate, Monthly Revenue Lost | SQL Q1–Q2, Dashboard page 1 |
| Q2 Who? | Churn Rate by segment, Avg Tenure | SQL Q3–Q8, EDA notebook, personas |
| Q3 Why? | Churn Rate by feature | SQL Q7–Q9, EDA notebook, model top factors |
| Q4 Who's next? | Risk score (Low / Medium / High) | Model notebook, Dashboard page 3 |
| Q5 What to do? | Revenue Lost, CLV | Revenue impact notebook, Dashboard page 1 & 3 |

## 5. Assumptions

- **Exchange rate:** the source data is in US dollars. We convert at a **fixed rate of $1 = ₹85** everywhere (Python, SQL, Power BI).
- **Churn = Yes** means the customer left **in the last month** (a one-month snapshot).
- **Yearly revenue lost** = monthly revenue lost × 12. It is the revenue those customers would have paid over the next year if they had stayed.
- **CLV** is a simple historical estimate. It's good for comparing groups, not for exact forecasts.
- Retention-program success rates (e.g. "we keep 20%") are **planning assumptions**, shown with a sensitivity table rather than as promises.

## 6. Out of scope (not in the data)

Support tickets, complaints, NPS / satisfaction scores, marketing spend, competitor prices, and customer history over time. *With more data, these would be the first things I'd add.*

## 7. Deliverables

| # | Deliverable | Location |
|---|---|---|
| 1 | Project brief (this file) | `docs/01_project_brief.md` |
| 2 | Clean dataset + data cleaning log | `data/processed/`, `docs/02_data_cleaning_log.md` |
| 3 | 12 business SQL queries + results | `sql/`, `docs/03_sql_results.md` |
| 4 | EDA charts + customer personas | `notebooks/02_eda_personas.ipynb`, `images/` |
| 5 | Churn risk model (Low / Medium / High) | `notebooks/03_churn_risk_model.ipynb` |
| 6 | Revenue impact + 3 recommendations | `notebooks/04_revenue_impact.ipynb` |
| 7 | 3-page Power BI dashboard build guide | `dashboard/` |
| 8 | README case study + interview prep | `README.md`, `docs/08_interview_prep.md` |
