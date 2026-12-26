# 🌙 Zippto Night Owl

### Late-night orders: growth engine or margin drain?

An end-to-end analysis of Zippto’s midnight-to-4 AM delivery launch across four cities. This project examines order economics, customer behavior, service performance, data quality, and a free-delivery experiment.

> **Decision:** Night delivery attracts repeat demand, but currently loses money per order. Improve the unit economics and validate the demand benefit before scaling.

## 📊 Dashboard preview

![Zippto Night Owl dashboard preview](assets/dashboard-preview.png)

**Live dashboard:** _Add the public Streamlit link after deployment._

## 📌 Key findings

| Metric | Result |
|---|---:|
| Delivered orders after cleaning, all 16 weeks | **316,981** |
| Night share of orders since launch | **16.89%** |
| Night contribution per order | **−₹21.52** |
| Day contribution per order | **₹97.17** |
| Night repeat rate | **85.72%** |
| Free-delivery lift in night orders per assigned user | **14.85%** |

The experiment increased night-order frequency. Contribution per assigned user was lower in the free-delivery group, so demand lift alone does not establish that the offer is profitable.

## 🔎 What’s included

- **Data cleaning:** duplicate removal, test-order exclusion, city normalization, timestamp handling, and linked refunds.
- **Unit economics:** revenue after discounts, rider costs, packaging, and allocated night-store costs.
- **Experiment analysis:** free-delivery versus control, including conversion, order frequency, AOV, contribution, confidence intervals, and weekly trends.
- **CFO decision memo** and an AI judgment section documenting how AI was checked.
- **Interactive Streamlit dashboard** with city and week filters.

## 🗂️ Project files

```text
Zippto/
├── README.md
├── .gitignore
├── assets/
│   └── dashboard-preview.png
└── outputs/
    ├── dashboard.py
    ├── analyze.py
    ├── report.md
    ├── answers.csv
    ├── cleaned_all_orders.csv
    ├── cleaned_since_launch.csv
    ├── unit_economics.csv
    ├── weekly_metrics.csv
    ├── experiment_summary.csv
    ├── experiment_tests.csv
    ├── experiment_weekly.csv
    └── data/
```

## ▶️ Run locally

From the `outputs` folder:

```powershell
python analyze.py
streamlit run dashboard.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## 🧭 Definitions

- **Night orders:** orders placed from 00:00 to before 04:00 IST.
- **Launch period:** 28 September 2026 onward.
- **Contribution per order:** net revenue after discounts, minus rider, packaging, and allocated night-store costs.
- **Experiment lift:** free-delivery night orders per assigned user compared with control.

## 📄 Report

See [`outputs/report.md`](outputs/report.md) for data-quality decisions, all 12 answers, unit economics, experiment results, risks, and the CFO memo.

## 🛠️ Tools

Python · pandas · NumPy · SciPy · Plotly · Streamlit
