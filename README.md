# Enterprise Procurement & Compliance Anomaly Detector

An end-to-end **Forensic Data Analytics & Risk Compliance Suite** built with **MySQL, Power BI (DAX), and Python** to detect financial leakage, policy violations, and vendor compliance risks across **25,000+ corporate invoices**.

![Dashboard Overview](dashboard_overview.png)

## Business Problem
Enterprise procurement teams process thousands of invoices monthly, creating blind spots for financial leakage such as:
* **Duplicate Billing:** Identical vendor invoices submitted within short windows.
* **Threshold Splitting (Structuring):** Multiple invoices submitted on the same day just below department approval limits (₹50,000) to bypass senior sign-off.
* **Weekend Control Overrides:** High-value approvals processed outside standard business days.
* **GSTIN Compliance Gaps:** Payments disbursed to vendors with unverified tax registration.

## Architecture & Tech Stack
* **Data Engineering (Python):** Synthesized a realistic 25,000-row Indian corporate dataset structured into a normalized **Star Schema** (`fact_invoices`, `dim_vendors`, `dim_departments`).
* **Forensic Audit Engine (MySQL):** Engineered SQL queries using **CTEs, Self-Joins, Window Logic, and Views** (`audit_rules.sql`) to isolate high-risk transactions.
* **Executive BI Scorecard (Power BI & DAX):** Built a multi-metric Power BI dashboard featuring custom DAX measures (`Total Spend`, `Flagged Leakage`, `Leakage Rate %`) and dynamic drill-down filtering.
* **Automated Audit Reporting (Python):** Built an executive brief generator (`generate_audit_brief.py`) that translates flagged anomalies into actionable management summaries.

## How to Run
1. Run `python generate_data.py` to generate the Star Schema CSV tables.
2. Execute `audit_rules.sql` in MySQL to run forensic anomaly detection queries.
3. Open `Risk_Compliance_Scorecard.pbix` in Power BI Desktop to explore the interactive scorecard.
4. Run `python generate_audit_brief.py` to output the CFO summary brief.
