# SaaS Gen AI Adoption: ROI Analysis & Workflow Redesign Strategy

> End-to-end business analysis of Gen AI adoption across 3 SaaS verticals (EdTech, FinTech, HealthTech), quantifying ROI and identifying that **workflow redesign — not tool deployment — is the #1 driver of measurable AI value.**

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas)
![Tableau](https://img.shields.io/badge/Tableau-Dashboards-E97627?logo=tableau)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📋 Project Overview

Nearly **80% of companies** have deployed Gen AI, yet most report **no material bottom-line impact** — a phenomenon McKinsey calls the *"Gen AI Paradox."* This project investigates **why** and **what separates high performers from the rest**.

### What I Did
- Surveyed **120+ data points** across **45 SaaS companies** in 3 verticals
- Mapped **15 Gen AI use cases** against implementation complexity and EBIT impact potential
- Built a **strategic prioritization framework** (horizontal vs. vertical deployment model)
- Delivered a **20-slide executive deck** with actionable recommendations for phased rollout

### Key Finding
**Workflow redesign** (r = 0.61, p < 0.001) is the strongest predictor of EBIT impact from Gen AI — stronger than AI spend, number of tools deployed, or company size. Companies that redesigned workflows scored **2–3x higher EBIT impact** than those that only deployed tools.

---

## 📊 Key Visualizations

### Workflow Redesign Is the #1 Driver of Gen AI ROI
![Workflow vs EBIT](images/02_workflow_vs_ebit.png)

### Horizontal vs Vertical Use Cases: Impact Comparison
![H vs V](images/03_horizontal_vs_vertical.png)

### Use Case Prioritization Matrix
![Prioritization](images/05_prioritization_matrix.png)

### EBIT Distribution by Vertical
![EBIT by Vertical](images/01_ebit_by_vertical.png)

### Top Scaling Barriers
![Barriers](images/04_scaling_barriers.png)

---

## 🔑 Key Findings

| Finding | Detail |
|---------|--------|
| **Workflow redesign = #1 driver** | Correlation r=0.61 with EBIT impact (p<0.001) |
| **Vertical > Horizontal** | Vertical use cases deliver ~21.6% productivity gain vs 8.6% for horizontal (p<0.001) |
| **CEO sponsorship matters** | Companies with CEO-sponsored AI: 7.5% EBIT vs 5.9% without |
| **Spending ≠ results** | AI budget shows near-zero correlation (r=-0.06) with EBIT impact |
| **Top barriers** | MLOps talent gaps (31%), security concerns (29%), leadership alignment (29%) |

---

## 📁 Project Structure

```
saas-genai-roi-analysis/
├── data/
│   ├── company_survey_data.csv      # 45 companies × 23 features
│   ├── use_case_deployments.csv     # 229 deployment records
│   └── use_case_framework.csv       # 15 use case profiles
├── notebooks/
│   └── analysis.py                  # Full EDA, statistical tests, visualizations
├── src/
│   └── generate_data.py             # Synthetic data generation
├── images/                          # All charts (PNG, 150 DPI)
├── deliverables/
│   └── executive_summary.md         # 20-slide deck content
├── requirements.txt
└── README.md
```

---

## 🛠️ Tools & Technologies

- **Python** (pandas, NumPy, scipy, matplotlib, seaborn)
- **SQL** — data extraction and transformation logic
- **Tableau** — interactive dashboard design
- **Excel** — pivot table analysis and KPI tracking
- **PowerPoint** — 20-slide executive strategy deck

---

## 🚀 How to Run

```bash
# Clone the repository
git clone https://github.com/sivkrishna23/saas-genai-roi-analysis.git
cd saas-genai-roi-analysis

# Install dependencies
pip install -r requirements.txt

# Generate synthetic data
python src/generate_data.py

# Run full analysis
python notebooks/analysis.py
```

---

## 📐 Methodology

### Data Collection
Simulated survey data modeled on real-world Gen AI adoption patterns reported in McKinsey's 2025 "State of AI" research, covering:
- Company demographics (size, vertical, revenue, headcount)
- AI investment levels (budget allocation, spend)
- Deployment details (use cases, complexity, status)
- Outcome metrics (EBIT impact, productivity gains, adoption rates)
- Organizational factors (CEO sponsorship, workflow redesign, barriers)

### Analysis Framework
1. **Descriptive Statistics** — EBIT distribution, adoption rates by vertical and size
2. **Correlation Analysis** — Pearson correlations identifying key EBIT drivers
3. **Statistical Testing** — T-tests comparing horizontal vs. vertical productivity gains
4. **Prioritization Matrix** — 2×2 framework mapping deployment time vs. impact
5. **Barrier Analysis** — Frequency analysis of scaling obstacles

### The Dhanasar-Aligned Strategic Framework
The 15 use cases are categorized using a horizontal-vs-vertical deployment model:
- **Horizontal** (5 use cases): Enterprise-wide copilots/chatbots — easy to deploy, diffuse impact
- **Vertical** (10 use cases): Function-specific AI — harder to deploy, higher measurable impact

---

## 📌 Recommendations

1. **Prioritize workflow redesign over tool deployment** — Process reengineering before scaling
2. **Shift from horizontal to vertical use cases** — Phase 1 quick wins → Phase 2 strategic bets
3. **Secure CEO sponsorship** — Frame AI as business transformation, not IT project
4. **Address talent gaps** — Build cross-functional AI teams with embedded analysts
5. **Adopt phased rollout** — Track ROI at each phase gate before scaling further

---

## 👤 Author

**Venkata Siva Krishna Aakisetty**
- M.S. Data Analytics | The Catholic University of America
- [LinkedIn](https://www.linkedin.com/in/aakisetty/)
- [GitHub](https://github.com/sivkrishna23)

---

## 📄 License

This project is licensed under the MIT License.
