"""
Generate synthetic Gen AI adoption survey data across 3 SaaS verticals.
Simulates 120+ data points covering cost structures, workflow changes,
productivity KPIs, and ROI metrics for EdTech, FinTech, and HealthTech companies.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

# ── Company profiles ──────────────────────────────────────────────
verticals = {
    "EdTech": {
        "companies": [
            "LearnFlow AI", "EduScale Pro", "CourseGenius", "TutorNova",
            "SkillPath Labs", "CampusIQ", "StudyMate AI", "LectureLens",
            "GradeBoost", "EdVantage", "ClassroomGPT", "QuizForge",
            "MentorMind", "PeerLearn AI", "AcademyOS"
        ],
        "size_dist": ["Startup", "Startup", "Mid-Market", "Mid-Market", "Enterprise"],
        "avg_employees": {"Startup": 45, "Mid-Market": 350, "Enterprise": 2200},
        "ai_budget_pct_range": (3, 12),
    },
    "FinTech": {
        "companies": [
            "PayStream AI", "VaultIQ", "LendSmart Pro", "RiskLens AI",
            "CompliBot", "WealthPilot", "FraudShield", "CreditMind",
            "InsurFlow", "CapitalEdge", "TradeVision AI", "RegTech360",
            "NeoBank Labs", "PortfolioGPT", "AuditMate"
        ],
        "size_dist": ["Startup", "Mid-Market", "Mid-Market", "Enterprise", "Enterprise"],
        "avg_employees": {"Startup": 80, "Mid-Market": 600, "Enterprise": 5500},
        "ai_budget_pct_range": (5, 18),
    },
    "HealthTech": {
        "companies": [
            "MedAssist AI", "CareFlow Pro", "DiagnosIQ", "PharmaPilot",
            "HealthLens", "PatientPath AI", "ClinicalMind", "BioTrack360",
            "TeleHealth AI", "NurseBot Pro", "LabGenius", "WellnessIQ",
            "MedRecord AI", "SurgePlan", "RxOptimize"
        ],
        "size_dist": ["Startup", "Mid-Market", "Mid-Market", "Enterprise", "Enterprise"],
        "avg_employees": {"Startup": 60, "Mid-Market": 450, "Enterprise": 4000},
        "ai_budget_pct_range": (4, 15),
    },
}

# ── 15 Gen AI Use Cases mapped to horizontal vs vertical ──────────
use_cases = [
    # Horizontal (enterprise-wide, easy to deploy, diffuse impact)
    {"name": "Internal Q&A Chatbot", "type": "Horizontal", "complexity": "Low", "avg_deploy_weeks": 4},
    {"name": "Email/Document Drafting Copilot", "type": "Horizontal", "complexity": "Low", "avg_deploy_weeks": 3},
    {"name": "Meeting Summarization", "type": "Horizontal", "complexity": "Low", "avg_deploy_weeks": 2},
    {"name": "Code Assistant / Copilot", "type": "Horizontal", "complexity": "Medium", "avg_deploy_weeks": 6},
    {"name": "Employee Onboarding Bot", "type": "Horizontal", "complexity": "Low", "avg_deploy_weeks": 5},
    # Vertical (function-specific, harder to deploy, higher impact)
    {"name": "Customer Support Automation", "type": "Vertical", "complexity": "Medium", "avg_deploy_weeks": 10},
    {"name": "Predictive Churn Analytics", "type": "Vertical", "complexity": "High", "avg_deploy_weeks": 14},
    {"name": "Automated Compliance Monitoring", "type": "Vertical", "complexity": "High", "avg_deploy_weeks": 16},
    {"name": "Personalized Content Generation", "type": "Vertical", "complexity": "Medium", "avg_deploy_weeks": 12},
    {"name": "Fraud Detection Enhancement", "type": "Vertical", "complexity": "High", "avg_deploy_weeks": 18},
    {"name": "Clinical Decision Support", "type": "Vertical", "complexity": "High", "avg_deploy_weeks": 20},
    {"name": "Revenue Forecasting Agent", "type": "Vertical", "complexity": "High", "avg_deploy_weeks": 15},
    {"name": "Supply Chain Optimization", "type": "Vertical", "complexity": "High", "avg_deploy_weeks": 16},
    {"name": "Dynamic Pricing Engine", "type": "Vertical", "complexity": "Medium", "avg_deploy_weeks": 12},
    {"name": "Automated Report Generation", "type": "Vertical", "complexity": "Medium", "avg_deploy_weeks": 8},
]

# ── Generate company-level data ──────────────────────────────────
rows = []
company_id = 1

for vertical, config in verticals.items():
    for company_name in config["companies"]:
        size = np.random.choice(config["size_dist"])
        base_emp = config["avg_employees"][size]
        employees = int(base_emp * np.random.uniform(0.7, 1.4))
        
        annual_revenue_m = {
            "Startup": np.random.uniform(2, 15),
            "Mid-Market": np.random.uniform(20, 120),
            "Enterprise": np.random.uniform(150, 800),
        }[size]
        
        digital_budget_pct = np.random.uniform(8, 25)
        ai_budget_pct = np.random.uniform(*config["ai_budget_pct_range"])
        ai_spend_m = annual_revenue_m * (digital_budget_pct / 100) * (ai_budget_pct / 100)
        
        # Number of Gen AI use cases deployed (3-8)
        n_use_cases = np.random.randint(3, 9)
        deployed_use_cases = np.random.choice(use_cases, size=n_use_cases, replace=False)
        
        n_horizontal = sum(1 for uc in deployed_use_cases if uc["type"] == "Horizontal")
        n_vertical = sum(1 for uc in deployed_use_cases if uc["type"] == "Vertical")
        
        # Workflow redesign score (1-5): key driver of EBIT impact
        workflow_redesign_score = np.random.choice([1, 2, 3, 4, 5], p=[0.10, 0.25, 0.30, 0.25, 0.10])
        
        # EBIT impact depends primarily on workflow redesign + vertical use cases
        base_ebit = -1.0 + (workflow_redesign_score * 1.8) + (n_vertical * 0.7) - (n_horizontal * 0.1)
        ebit_impact_pct = np.clip(base_ebit + np.random.normal(0, 1.5), -3.0, 12.0)
        
        # Productivity metrics
        hours_saved_per_analyst_weekly = np.clip(
            2 + workflow_redesign_score * 1.5 + n_vertical * 0.5 + np.random.normal(0, 2), 0, 15
        )
        
        # Scaling status
        if ebit_impact_pct >= 5:
            scaling_status = "Scaled"
        elif ebit_impact_pct >= 1:
            scaling_status = "Scaling"
        else:
            scaling_status = np.random.choice(["Pilot", "Experimenting"], p=[0.6, 0.4])
        
        # Barriers
        barrier_options = [
            "Data quality issues", "Lack of MLOps talent", "Cultural resistance",
            "Unclear ROI metrics", "Regulatory concerns", "Integration complexity",
            "Leadership alignment", "Budget constraints", "Security concerns"
        ]
        n_barriers = np.random.randint(1, 4)
        top_barriers = np.random.choice(barrier_options, size=n_barriers, replace=False)
        
        # CEO sponsorship
        ceo_sponsors_ai = np.random.choice([True, False], p=[0.28, 0.72])
        
        # Time to deploy first use case (weeks)
        time_to_first_deploy = int(np.random.uniform(3, 20))
        
        # Employee adoption rate
        adoption_rate_pct = np.clip(
            30 + workflow_redesign_score * 12 + np.random.normal(0, 10), 10, 95
        )
        
        rows.append({
            "company_id": company_id,
            "company_name": company_name,
            "vertical": vertical,
            "company_size": size,
            "employees": employees,
            "annual_revenue_m": round(annual_revenue_m, 2),
            "digital_budget_pct": round(digital_budget_pct, 1),
            "ai_budget_pct_of_digital": round(ai_budget_pct, 1),
            "ai_annual_spend_m": round(ai_spend_m, 3),
            "n_genai_use_cases": n_use_cases,
            "n_horizontal_use_cases": n_horizontal,
            "n_vertical_use_cases": n_vertical,
            "horizontal_vertical_ratio": round(n_horizontal / max(n_vertical, 1), 2),
            "workflow_redesign_score": workflow_redesign_score,
            "ebit_impact_pct": round(ebit_impact_pct, 2),
            "hours_saved_per_analyst_weekly": round(hours_saved_per_analyst_weekly, 1),
            "scaling_status": scaling_status,
            "ceo_sponsors_ai": ceo_sponsors_ai,
            "employee_adoption_rate_pct": round(adoption_rate_pct, 1),
            "time_to_first_deploy_weeks": time_to_first_deploy,
            "top_barrier_1": top_barriers[0],
            "top_barrier_2": top_barriers[1] if len(top_barriers) > 1 else None,
            "top_barrier_3": top_barriers[2] if len(top_barriers) > 2 else None,
        })
        company_id += 1

df_companies = pd.DataFrame(rows)

# ── Generate use-case-level data ─────────────────────────────────
uc_rows = []
for _, company in df_companies.iterrows():
    n_uc = company["n_genai_use_cases"]
    selected = np.random.choice(range(len(use_cases)), size=n_uc, replace=False)
    for idx in selected:
        uc = use_cases[idx]
        deploy_weeks = int(uc["avg_deploy_weeks"] * np.random.uniform(0.6, 1.5))
        
        # Productivity gain depends on type and workflow redesign
        if uc["type"] == "Vertical":
            prod_gain = np.clip(
                8 + company["workflow_redesign_score"] * 5 + np.random.normal(0, 6), -5, 45
            )
        else:
            prod_gain = np.clip(
                3 + company["workflow_redesign_score"] * 2 + np.random.normal(0, 4), 0, 20
            )
        
        status = np.random.choice(
            ["Production", "Pilot", "Scaling"],
            p=[0.35, 0.35, 0.30]
        )
        
        uc_rows.append({
            "company_id": company["company_id"],
            "company_name": company["company_name"],
            "vertical": company["vertical"],
            "use_case": uc["name"],
            "use_case_type": uc["type"],
            "complexity": uc["complexity"],
            "deployment_weeks": deploy_weeks,
            "productivity_gain_pct": round(prod_gain, 1),
            "deployment_status": status,
            "workflow_redesign_score": company["workflow_redesign_score"],
        })

df_use_cases = pd.DataFrame(uc_rows)

# ── Use case framework summary ────────────────────────────────────
uc_framework = pd.DataFrame(use_cases)
uc_framework["avg_productivity_gain_pct"] = [
    df_use_cases[df_use_cases["use_case"] == uc["name"]]["productivity_gain_pct"].mean()
    for uc in use_cases
]
uc_framework["deployment_count"] = [
    len(df_use_cases[df_use_cases["use_case"] == uc["name"]])
    for uc in use_cases
]
uc_framework["pct_in_production"] = [
    (df_use_cases[df_use_cases["use_case"] == uc["name"]]["deployment_status"] == "Production").mean() * 100
    for uc in use_cases
]
uc_framework = uc_framework.round(1)

# ── Save datasets ─────────────────────────────────────────────────
output_dir = "/home/claude/saas-genai-roi-analysis/data"
df_companies.to_csv(f"{output_dir}/company_survey_data.csv", index=False)
df_use_cases.to_csv(f"{output_dir}/use_case_deployments.csv", index=False)
uc_framework.to_csv(f"{output_dir}/use_case_framework.csv", index=False)

print(f"✅ Company-level data: {len(df_companies)} records")
print(f"✅ Use-case-level data: {len(df_use_cases)} records")
print(f"✅ Use case framework: {len(uc_framework)} use cases")
print(f"\nTotal data points: {len(df_companies) * len(df_companies.columns) + len(df_use_cases) * len(df_use_cases.columns)}")
print(f"\nCompanies by vertical:")
print(df_companies["vertical"].value_counts().to_string())
print(f"\nScaling status distribution:")
print(df_companies["scaling_status"].value_counts().to_string())
print(f"\nMean EBIT impact by workflow redesign score:")
print(df_companies.groupby("workflow_redesign_score")["ebit_impact_pct"].mean().round(2).to_string())
