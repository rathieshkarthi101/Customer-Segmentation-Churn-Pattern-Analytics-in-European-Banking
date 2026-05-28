# 🏦 European Bank Customer Churn Analytics

**Unified Mentor Project | European Central Bank**

A full interactive analytics dashboard built with Streamlit to explore customer churn patterns across European banking segments.

---

## 📦 Project Files

```
churn_project/
├── app.py                  # Main Streamlit dashboard
├── European_Bank.csv       # Dataset (10,000 customers)
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

---

## 🚀 How to Run

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Run the app
```bash
streamlit run app.py
```

### Step 3 — Open in browser
The app will open automatically at: **http://localhost:8501**

---

## 📊 Dashboard Features

| Tab | Content |
|-----|---------|
| 📊 Overview | KPI cards, churn vs retained pie, segment risk table |
| 🌍 Geography | Country churn bars, geo × age heatmap |
| 👥 Demographics | Age, gender, tenure, activity, products |
| 💰 Financial Profile | Balance & salary analysis, distribution histograms |
| 🔍 High-Value Customers | Dynamic threshold slider, revenue-at-risk, customer drill-down |

### Sidebar Filters
- Country (France / Spain / Germany)
- Gender
- Age group
- Membership activity
- Balance range slider
- Salary range slider

All charts and KPIs update dynamically based on your filters.

---

## 🔑 Key Findings

| Finding | Value |
|---------|-------|
| Overall churn rate | **20.4%** |
| Germany churn rate | **32.4%** — highest country |
| Age 46–60 churn rate | **51.1%** — highest age group |
| Inactive member churn | **26.9%** vs 14.3% active (1.9× higher) |
| Female churn rate | **25.1%** vs 16.5% male |
| High-balance churn | **25.2%** — €100k+ customers |
| Revenue at risk | **€110M+** in churned balances |

---

## 🛠 Tech Stack

- **Python 3.9+**
- **Streamlit** — web app framework
- **Pandas** — data processing
- **Plotly** — interactive charts

---

*Project completed for Unified Mentor | Guided by European Central Bank context*
