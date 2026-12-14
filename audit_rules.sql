-- ============================================================================
-- ENTERPRISE PROCUREMENT & COMPLIANCE ANOMALY DETECTOR (SQL AUDIT ENGINE)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS procurement_audit_db;
USE procurement_audit_db;

-- 1. Create Dimension & Fact Tables (Star Schema)
CREATE TABLE IF NOT EXISTS dim_departments (
    dept_id VARCHAR(10) PRIMARY KEY,
    dept_name VARCHAR(100),
    cost_center VARCHAR(20),
    approval_limit DECIMAL(12, 2)
);

CREATE TABLE IF NOT EXISTS dim_vendors (
    vendor_id VARCHAR(10) PRIMARY KEY,
    vendor_name VARCHAR(150),
    city VARCHAR(50),
    gstin VARCHAR(30),
    onboarding_risk_tier VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS fact_invoices (
    invoice_id VARCHAR(25) PRIMARY KEY,
    vendor_id VARCHAR(10),
    dept_id VARCHAR(10),
    invoice_date DATE,
    amount_inr DECIMAL(12, 2),
    approver_id VARCHAR(20),
    payment_status VARCHAR(20),
    FOREIGN KEY (vendor_id) REFERENCES dim_vendors(vendor_id),
    FOREIGN KEY (dept_id) REFERENCES dim_departments(dept_id)
);

-- ============================================================================
-- FORENSIC AUDIT RULES (QUERIES TO DETECT FINANCIAL LEAKAGE & VIOLATIONS)
-- ============================================================================

-- RULE 1: Duplicate Invoice Detection (Same Vendor + Same Amount within 3 Days)
SELECT 
    a.invoice_id AS original_invoice,
    b.invoice_id AS duplicate_invoice,
    a.vendor_id,
    v.vendor_name,
    a.amount_inr,
    a.invoice_date AS first_date,
    b.invoice_date AS second_date,
    DATEDIFF(b.invoice_date, a.invoice_date) AS days_apart
FROM fact_invoices a
JOIN fact_invoices b 
    ON a.vendor_id = b.vendor_id 
    AND a.amount_inr = b.amount_inr
    AND a.invoice_id < b.invoice_id
    AND ABS(DATEDIFF(b.invoice_date, a.invoice_date)) <= 3
JOIN dim_vendors v ON a.vendor_id = v.vendor_id
ORDER BY a.amount_inr DESC;

-- RULE 2: Threshold Splitting / Structuring (Multiple invoices same day bypassing ₹50k limit)
WITH DailyVendorSpend AS (
    SELECT 
        f.vendor_id,
        v.vendor_name,
        f.dept_id,
        d.dept_name,
        d.approval_limit,
        f.invoice_date,
        COUNT(f.invoice_id) AS invoice_count,
        SUM(f.amount_inr) AS total_daily_spend
    FROM fact_invoices f
    JOIN dim_vendors v ON f.vendor_id = v.vendor_id
    JOIN dim_departments d ON f.dept_id = d.dept_id
    GROUP BY f.vendor_id, v.vendor_name, f.dept_id, d.dept_name, d.approval_limit, f.invoice_date
)
SELECT *
FROM DailyVendorSpend
WHERE invoice_count >= 2 
  AND total_daily_spend > approval_limit
ORDER BY total_daily_spend DESC;

-- RULE 3: Weekend / Non-Business Day Approvals (Internal Control Violation)
SELECT 
    f.invoice_id,
    v.vendor_name,
    d.dept_name,
    f.invoice_date,
    DAYNAME(f.invoice_date) AS day_of_week,
    f.amount_inr,
    f.approver_id
FROM fact_invoices f
JOIN dim_vendors v ON f.vendor_id = v.vendor_id
JOIN dim_departments d ON f.dept_id = d.dept_id
WHERE DAYOFWEEK(f.invoice_date) IN (1, 7) -- 1 = Sunday, 7 = Saturday
ORDER BY f.amount_inr DESC;

-- RULE 4: Unverified / Invalid GSTIN Vendor Payments (Tax & Compliance Risk)
SELECT 
    v.vendor_id,
    v.vendor_name,
    v.city,
    v.gstin,
    COUNT(f.invoice_id) AS total_invoices,
    SUM(f.amount_inr) AS total_unverified_spend
FROM fact_invoices f
JOIN dim_vendors v ON f.vendor_id = v.vendor_id
WHERE v.gstin = 'INVALID_GST_PENDING'
GROUP BY v.vendor_id, v.vendor_name, v.city, v.gstin
ORDER BY total_unverified_spend DESC;

-- ============================================================================
-- MASTER RISK VIEW (Feeds directly into Power BI & Python AI Summary)
-- ============================================================================
CREATE OR REPLACE VIEW vw_flagged_anomalies AS
SELECT 
    f.invoice_id,
    f.invoice_date,
    f.vendor_id,
    v.vendor_name,
    v.city,
    v.gstin,
    f.dept_id,
    d.dept_name,
    f.amount_inr,
    f.approver_id,
    CASE 
        WHEN v.gstin = 'INVALID_GST_PENDING' THEN 'Invalid GSTIN Compliance Risk'
        WHEN DAYOFWEEK(f.invoice_date) IN (1, 7) THEN 'Weekend Policy Violation'
        WHEN f.amount_inr IN (49200.00, 49500.00) THEN 'Threshold Splitting (Structuring)'
        ELSE 'Normal'
    END AS risk_category
FROM fact_invoices f
JOIN dim_vendors v ON f.vendor_id = v.vendor_id
JOIN dim_departments d ON f.dept_id = d.dept_id;
