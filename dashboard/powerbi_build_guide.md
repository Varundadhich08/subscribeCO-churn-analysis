# Chapter 7: The Dashboard (Power BI build guide)

A 3-page dashboard for the Head of Customer Success. It answers three things in order:
**How bad is it?** → **Why is it happening?** → **Who do we call?**

Design mockups (built from the real numbers) are in `images/dashboard_page*.png`. Rebuild them in Power BI using this guide, then replace the mockups with real screenshots.

| Page | Mockup |
|---|---|
| 1. Executive Summary | ![](../images/dashboard_page1_executive_summary.png) |
| 2. Why They Leave | ![](../images/dashboard_page2_why_they_leave.png) |
| 3. Action List | ![](../images/dashboard_page3_action_list.png) |

---

## Step 1: Load the data (5 min)

1. Open **Power BI Desktop** → **Get data** → **Text/CSV**.
2. Load **`data/processed/customers_scored.csv`**. This is the main table: every customer with persona, risk score and risk band.
3. *(Optional)* Also load `churn_drivers.csv` (model factors) and `persona_summary.csv`.
4. In **Power Query** (Transform data), check the column types:
   - `monthly_charges_inr`, `total_charges_inr`, `expected_monthly_loss_inr`, `churn_probability` → **Decimal number**
   - `tenure_months`, `churn_flag`, `num_addon_services` → **Whole number**
   - everything else → **Text**
5. **Close & Apply**.

> ⚠️ **Beginner mistake:** Power BI sometimes reads `customer_id` as a number or a date. Make sure it's **Text**.

## Step 2: Apply the theme (1 min)

**View** → **Themes** → **Browse for themes** → choose `dashboard/subscribeco_theme.json`.

This sets the colours, fonts, white rounded cards and light-grey page background automatically.

| Role | Colour | Used for |
|---|---|---|
| Problem / churn / High risk | `#F47230` (orange) | The thing we want the eye to land on |
| Stayed / positive / "lowers risk" | `#257DE0` (blue) | Calm, good news |
| Everything else | `#B8C4D6` (grey-blue) | Context bars |
| Medium risk | `#F2A600` (amber) | Middle band only |
| Header bar | `#191919` (near-black) | Page title strip |
| Page background | `#F2F4F8` (light grey) | Makes white cards pop |

**Rule:** one orange thing per chart. If everything is highlighted, nothing is.

## Step 3: Add the DAX measures (15 min)

Open `dashboard/dax_measures.dax` and add each measure (**Home** → **New measure**, paste one at a time).

**Set the formats** (select the measure → Measure tools ribbon):

| Measure | Format |
|---|---|
| Churn Rate, % Revenue Lost | Percentage, 1 decimal |
| Monthly Revenue, Monthly Revenue Lost, Yearly Revenue Lost, Avg CLV, Simple CLV | Currency ₹ (English (India)), 0 decimals |
| Avg Tenure (months) | Decimal, 1 decimal |

Also add the two **calculated columns** at the bottom of the file (`Risk Order`, `Tenure Order`) and use **Sort by column** so bands and tenure groups sort in a sensible order, not alphabetically.

**Create the What-If slider:** **Modeling** → **New parameter** → **Numeric range** → Name `Retention %`, Min 0, Max 0.5, Increment 0.05, Default 0.2. Tick "Add slicer to this page".

## Step 4: Build page 1, "Executive Summary"

**Canvas:** View → Page view → 16:9 (1280 × 720).

| Position | Visual | Fields / settings |
|---|---|---|
| Top strip (full width, 60px high) | **Rectangle** shape, fill `#191919` + **Text box** "SubscribeCo \| Executive Summary" (white, 20pt bold) | Copy this strip to every page |
| Row 1: 4 equal cards | **Card (new)** × 4 | `Churn Rate` (orange), `Monthly Revenue Lost (display)` (orange), `Avg Tenure (months)`, `Avg CLV`. Add a reference label under each: "1,869 of 7,043 left", "₹14.19 Cr a year", "Leavers 18 mo vs stayers 38 mo", "Two-year ₹2.9 L vs M2M ₹1.0 L" |
| Row 2: full-width banner | **Card** showing the `Headline` measure | 13pt, left-aligned, thin orange accent bar on the left (a narrow rectangle) |
| Row 3 left | **Clustered bar chart** | Y-axis `contract`, X-axis `Churn Rate`. Data labels ON. Conditional colour: Month-to-month = orange, others grey |
| Row 3 middle | **Line chart** | X-axis `tenure_group` (sorted by Tenure Order), Y-axis `Churn Rate`. Markers ON, data labels ON |
| Row 3 right | **Clustered bar chart** | Y-axis `contract`, X-axis `Monthly Revenue Lost` |

**Headline insight to show:** *"We lost 1,869 customers (26.5%) last month, taking ₹1.18 Cr of monthly revenue. One segment (month-to-month + electronic check) causes 56% of losses."*

## Step 5: Build page 2, "Why They Leave"

| Position | Visual | Fields / settings |
|---|---|---|
| Top row | **Slicers** × 4 (style: Dropdown) | `contract`, `internet_service`, `payment_method`, `senior_citizen` |
| Middle left | **Bar chart** | `payment_method` vs `Churn Rate`, sorted descending |
| Middle centre | **Clustered bar chart** | Y-axis `internet_service`, Legend `tech_support`, X-axis `Churn Rate`. Filter: internet_service ≠ "No" |
| Middle right | **Column chart** | X-axis `num_addon_services`, Y-axis `Churn Rate`. Filter: internet_service ≠ "No" |
| Bottom left | **Bar chart** | Y-axis `persona`, X-axis `Churn Rate`; **Tooltip:** `Monthly Revenue Lost`, `Total Customers` |
| Bottom right | **Bar chart** (from `churn_drivers` table) | Y-axis `factor`, X-axis `coefficient`, Top N = 8 by absolute value; colour by `effect` (Raises risk = orange, Lowers risk = blue) |

**Why the slicers matter:** the stakeholder can click "Fiber optic" and watch every chart update, so they can explore on their own.

## Step 6: Build page 3, "Action List"

**Page filter:** `churn` = "No" (only customers we can still save).

| Position | Visual | Fields / settings |
|---|---|---|
| Row 1 | **Cards** × 3 | `High Risk Active Customers` (orange), `Medium Risk Active Customers` (amber), `Yearly Revenue at Risk (High)` |
| Row 1 right | **Slicer** (the `Retention %` parameter) + **Card** with `What-If Savings (display)` | Move the slider and the savings update live |
| Left | **Bar chart** | `risk_band` (sorted by Risk Order) vs `Total Customers` |
| Right (big) | **Table** | `customer_id`, `persona`, `contract`, `tenure_months`, `payment_method`, `monthly_charges_inr`, `churn_probability` (as %), `main_risk_reason`. Sort by `expected_monthly_loss_inr` descending. **Conditional formatting:** `churn_probability` → Background colour → Field value → `Risk Colour` |
| Top of page | **Slicer** | `risk_band` (default: High) |

**Bonus:** right-click the table → **Export data** gives Customer Success a call list in Excel.

## Step 7: Final polish checklist

- [ ] Same header strip, fonts and margins (20px) on all 3 pages
- [ ] Every chart title **states the finding** ("Electronic-check payers churn 3x more"), not just the topic
- [ ] Data labels ON; gridlines and unnecessary axis titles OFF
- [ ] Page navigation buttons (Insert → Buttons → Navigator → Page navigator)
- [ ] Tooltips show customer count, so nobody over-reads tiny groups
- [ ] Save as `dashboard/SubscribeCo_Churn_Dashboard.pbix`
- [ ] Screenshot each page (Win + Shift + S) → save into `images/` → update the README

## ⚠️ Common beginner mistakes in Power BI
1. **Using implicit measures** (dragging a column and letting Power BI "Sum" it). Write explicit DAX measures; they're reusable and correct.
2. **Averaging percentages.** Churn Rate must be `DIVIDE(churned, total)`, never the average of segment rates.
3. **Alphabetical sorting** of bands ("High, Low, Medium"). Use Sort by column.
4. **Pie charts with many slices** and 3D visuals. Use bars.
5. **Too much on one page.** Each page answers one question.
6. **Using `/` instead of `DIVIDE()`**. DIVIDE handles divide-by-zero safely.

## ✅ Chapter summary
**What I built:** a 3-page Power BI dashboard (Executive Summary → Why They Leave → Action List) with 25+ DAX measures, a custom theme, a what-if retention slider, and an exportable call list.

**What I learned:** explicit DAX measures, CALCULATE with filters, what-if parameters, conditional formatting, and designing pages around stakeholder questions.

**💬 Interview line:**
> *"I designed the dashboard as a story: page one shows how big the problem is, page two shows why it's happening, and page three is a ranked list of high-risk customers Customer Success can call this week, with a what-if slider showing how much each extra point of retention is worth."*
