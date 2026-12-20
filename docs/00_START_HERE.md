# Start Here: how to use this project

This project was built for you end to end. Here's how to **learn it**, **own it** and **show it**.

## 1. Study it in this order (one chapter a day works well)

| Day | Chapter | Open this | Done when you can… |
|---|---|---|---|
| 1 | The Brief | `docs/01_project_brief.md` | explain the 5 questions and 4 KPIs without looking |
| 2 | Cleaning | `notebooks/01_data_cleaning.ipynb` + `docs/02_data_cleaning_log.md` | explain why the 11 blanks became 0 |
| 3 | SQL | `sql/01_business_questions.sql` + `docs/03_sql_results.md` | rewrite Q03 and Q11 from memory |
| 4 | EDA | `notebooks/02_eda_personas.ipynb` | name the 5 personas and their churn rates |
| 5 | Model | `notebooks/03_churn_risk_model.ipynb` | explain AUC, recall and why accuracy misleads |
| 6 | Money | `notebooks/04_revenue_impact.ipynb` | do the R1 math on paper |
| 7 | Dashboard | `dashboard/SubscribeCo_Churn_Dashboard.pbip` + `dashboard/powerbi_build_guide.md` | explain every visual and DAX measure on the 3 pages |
| 8 | Pitch | `docs/08_interview_prep.md` | give the 60-second pitch out loud |

Every notebook has **🧠 Try first** prompts. Cover the code below them and try before you read.
Every chapter ends with **beginner mistakes**, **what you built / learned**, and **one interview line**.

## 2. Things only YOU can do

- [ ] Replace `[Your Name]`, `[LinkedIn]`, `[Email]` in `README.md` and `docs/01_project_brief.md`
- [ ] Install PostgreSQL + pgAdmin and run `sql/00_create_table.sql`, then the 12 queries (screenshot one result for your README)
- [ ] Open the ready-made dashboard `dashboard/SubscribeCo_Churn_Dashboard.pbip` in Power BI Desktop, click **Refresh**, then **File → Save as** `.pbix`. Take screenshots of the 3 pages and replace the `images/dashboard_page*.png` mockups
- [ ] Create a public GitHub repo named `subscribeco-churn-analysis` and push (commands below)
- [ ] Re-run every notebook yourself once (Kernel → Restart & Run All) so you've seen it work with your own eyes

## 3. Run it on your computer (PowerShell, inside this folder)

```powershell
.venv\Scripts\Activate.ps1
```
```powershell
python -m notebook
```
(If `.venv` is missing: `python -m venv .venv`, activate it, then `pip install -r requirements.txt`.)

> ⚠️ If a notebook says `No module named 'matplotlib'`, Jupyter is using the wrong Python. Start it with `python -m notebook` **after** activating `.venv`.

Run all 12 SQL queries without PostgreSQL:
```powershell
python scripts/run_sql_queries.py
```

## 4. Push to GitHub

The project is already a local Git repository with one commit per chapter. On github.com, click **New repository** → name it `subscribeco-churn-analysis` → Public → **don't** add a README. Then:

```powershell
git remote add origin https://github.com/<your-username>/subscribeco-churn-analysis.git
```
```powershell
git branch -M main
```
```powershell
git push -u origin main
```
