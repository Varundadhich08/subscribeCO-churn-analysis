# Data Cleaning Log

Raw file: `data/raw/telco_churn_raw.csv` (7,043 × 21) → clean file: `data/processed/churn_clean.csv` (7,043 × 26)

| # | Problem found | Fix applied | Why |
|---|---|---|---|
| 1 | TotalCharges stored as text, not a number | Converted to numeric with pd.to_numeric | Money must be numeric to sum and average it |
| 2 | 11 blank TotalCharges (all tenure = 0) | Filled with 0 | They are new customers not yet billed; 0 is the true value. Dropping or averaging would be wrong |
| 3 | Checked for missing values & duplicate IDs | None found; no change | Confirms one row = one unique customer |
| 4 | 'No internet service' / 'No phone service' as separate categories | Replaced with 'No' | Same info already in InternetService/PhoneService; avoids splitting 'No' into two groups |
| 5 | SeniorCitizen coded 0/1, other yes/no columns are text | Mapped to 'No'/'Yes' | Consistent labels in charts and filters |
| 6 | Mixed-case column names (MonthlyCharges, customerID) | Renamed to snake_case | PostgreSQL lowercases names; avoids quoting every column in SQL |
| 7 | Possible stray spaces in text | Stripped whitespace (safety step) | Prevents 'Yes' and 'Yes ' counting as different values |
| 8 | Checked outliers (IQR) in tenure & charges | None found; kept all rows | Values are in realistic ranges |
| 9 | Checked TotalCharges ≈ tenure × MonthlyCharges | Small gaps; kept as is | Gaps are explained by price changes over time |
| 10 | Churn is Yes/No text | Added churn_flag (1/0) | Lets us average it: AVG(churn_flag) = churn rate |
| 11 | Money in US dollars | Added ₹ columns at fixed $1 = ₹85 | Stakeholder reports in rupees; one rate used everywhere |
| 12 | 73 different tenure values hard to read | Added tenure_group (5 bands) | Clear segments for SQL, charts and the dashboard |
| 13 | No single 'how engaged' measure | Added num_addon_services (0-6) | Tests whether more services means more loyalty |
