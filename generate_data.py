import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)

# 1. Create Dimension Table: Departments
departments = [
    {"dept_id": "D01", "dept_name": "IT Infrastructure", "cost_center": "CC-101", "approval_limit": 50000},
    {"dept_id": "D02", "dept_name": "Cloud & Operations", "cost_center": "CC-102", "approval_limit": 50000},
    {"dept_id": "D03", "dept_name": "HR & Talent", "cost_center": "CC-103", "approval_limit": 30000},
    {"dept_id": "D04", "dept_name": "Marketing & Events", "cost_center": "CC-104", "approval_limit": 40000},
    {"dept_id": "D05", "dept_name": "Facilities & Admin", "cost_center": "CC-105", "approval_limit": 25000},
    {"dept_id": "D06", "dept_name": "Finance & Legal", "cost_center": "CC-106", "approval_limit": 50000},
]
df_dept = pd.DataFrame(departments)

# 2. Create Dimension Table: Vendors (Indian Corporate Context)
prefixes = ["Apex", "Vanguard", "Deccan", "Cyberabad", "Tech Mahindra", "Infosys", "Tata", "Surya", "Nizam", "Pearl", "Kaveri", "Indus", "Zenith", "Synergy", "Global"]
suffixes = ["Solutions Pvt Ltd", "Systems India", "Consulting LLP", "Enterprises", "Technologies", "Logistics Ltd", "Services", "Infra Pvt Ltd"]
cities = ["Hyderabad", "Bengaluru", "Pune", "Mumbai", "Chennai", "Gurugram"]

vendors = []
for i in range(1, 151):
    v_id = f"V{i:03d}"
    name = f"{random.choice(prefixes)} {random.choice(suffixes)}"
    city = random.choice(cities)
    # Inject 5 vendors with missing/invalid GSTIN format (Compliance Red Flag)
    if i in {12, 45, 78, 103, 139}:
        gstin = "INVALID_GST_PENDING"
        risk_tier = "High"
    else:
        gstin = f"36AABCU{random.randint(1000,9999)}R1Z{random.randint(1,9)}"
        risk_tier = random.choices(["Low", "Medium"], weights=[0.8, 0.2])[0]
    
    vendors.append({
        "vendor_id": v_id,
        "vendor_name": name,
        "city": city,
        "gstin": gstin,
        "onboarding_risk_tier": risk_tier
    })
df_vendors = pd.DataFrame(vendors)

# 3. Create Fact Table: 25,000 Invoices
start_date = datetime(2025, 1, 1)
approvers = [f"EMP-{i:03d}" for i in range(101, 126)]
invoices = []

for i in range(1, 24601):
    inv_id = f"INV-2025-{i:05d}"
    v_id = random.choice(df_vendors["vendor_id"])
    dept = random.choice(departments)
    days_offset = random.randint(0, 364)
    inv_date = start_date + timedelta(days=days_offset)
    if inv_date.weekday() >= 5:
        inv_date += timedelta(days=(7 - inv_date.weekday()))
    
    amount = round(random.uniform(2500, 44000), 2)
    approver = random.choice(approvers)
    
    invoices.append({
        "invoice_id": inv_id,
        "vendor_id": v_id,
        "dept_id": dept["dept_id"],
        "invoice_date": inv_date.strftime("%Y-%m-%d"),
        "amount_inr": amount,
        "approver_id": approver,
        "payment_status": random.choices(["Paid", "Approved", "Pending"], weights=[0.75, 0.2, 0.05])[0]
    })

# --- INJECT REALISTIC FRAUD / COMPLIANCE ANOMALIES (400 records) ---
idx = 24601

# Anomaly A: Duplicate Invoices (Same vendor, same amount, within 3 days)
for _ in range(50):
    base = random.choice(invoices[:20000]).copy()
    base_date = datetime.strptime(base["invoice_date"], "%Y-%m-%d")
    
    dup1 = base.copy()
    dup1["invoice_id"] = f"INV-2025-{idx:05d}"
    idx += 1
    
    dup2 = base.copy()
    dup2["invoice_id"] = f"INV-2025-{idx:05d}"
    dup2["invoice_date"] = (base_date + timedelta(days=random.randint(1, 3))).strftime("%Y-%m-%d")
    idx += 1
    
    invoices.extend([dup1, dup2])

# Anomaly B: Threshold Splitting / Structuring
for _ in range(75):
    v_id = random.choice(df_vendors["vendor_id"])
    split_date = (start_date + timedelta(days=random.randint(0, 360))).strftime("%Y-%m-%d")
    approver = random.choice(approvers)
    
    for split_amt in [49200.00, 49500.00]:
        invoices.append({
            "invoice_id": f"INV-2025-{idx:05d}",
            "vendor_id": v_id,
            "dept_id": "D01",
            "invoice_date": split_date,
            "amount_inr": split_amt,
            "approver_id": approver,
            "payment_status": "Paid"
        })
        idx += 1

# Anomaly C: Weekend Approvals
for _ in range(150):
    d = start_date + timedelta(days=random.randint(0, 360))
    while d.weekday() < 5:
        d += timedelta(days=1)
        
    invoices.append({
        "invoice_id": f"INV-2025-{idx:05d}",
        "vendor_id": random.choice(df_vendors["vendor_id"]),
        "dept_id": random.choice(departments)["dept_id"],
        "invoice_date": d.strftime("%Y-%m-%d"),
        "amount_inr": round(random.uniform(35000, 95000), 2),
        "approver_id": random.choice(approvers),
        "payment_status": "Approved"
    })
    idx += 1

df_invoices = pd.DataFrame(invoices)
df_invoices = df_invoices.sample(frac=1, random_state=42).reset_index(drop=True)

# Save to CSV
df_dept.to_csv("dim_departments.csv", index=False)
df_vendors.to_csv("dim_vendors.csv", index=False)
df_invoices.to_csv("fact_invoices.csv", index=False)

print(f"Success! Generated {len(df_invoices)} invoices, {len(df_vendors)} vendors, and {len(df_dept)} departments.")
