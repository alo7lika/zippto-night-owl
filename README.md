# 🌙 Zippto Night Owl

### Late-night orders: growth engine or margin drain?

An end-to-end analysis of Zippto’s midnight-to-4 AM delivery launch across four cities. This project examines order economics, customer behavior, service performance, data quality, and a free-delivery experiment.

> **Decision:** Night delivery attracts repeat demand, but currently loses money per order. The analysis recommends improving unit economics and validating the demand benefit before scaling.

---

## 📊 Key findings

| Metric | Result |
|---|---:|
| Delivered orders after cleaning, all 16 weeks | **316,981** |
| Night share of orders since launch | **16.89%** |
| Night contribution per order | **−₹21.52** |
| Day contribution per order | **₹97.17** |
| Night repeat rate | **85.72%** |
| Free-delivery lift in night orders per assigned user | **14.85%** |

The experiment increased night-order frequency. Contribution per assigned user was lower in the free-delivery group, so demand lift alone does not establish that the offer is profitable.

---

## 📈 Dashboard

Explore order volume, net GMV, contribution, service levels, city economics, and experiment results.

**Live dashboard:** [Add your published dashboard link here]

The local dashboard source is [`outputs/dashboard.py`](outputs/dashboard.py).

---

## 🔎 What’s included

- **Data cleaning:** duplicate removal, test-order exclusion, city normalization, timestamp handling, and linked refunds.
- **Unit economics:** revenue after discounts, rider costs, packaging, and allocated night-store costs.
- **Experiment analysis:** free-delivery versus control, including conversion, order frequency, AOV, contribution, confidence intervals, and weekly trends.
- **CFO decision memo** and an AI judgment section documenting how AI was checked.
- **Interactive Streamlit dashboard** with city and week filters.

---

## 🗂️ Project files

```text
outputs/
├── dashboard.py                 # Streamlit dashboard
├── analyze.py                   # Analysis and cleaning pipeline
├── report.md                    # Decision report and CFO memo
├── answers.csv                  # Answers to the 12 questions and query logic
├── cleaned_all_orders.csv       # Cleaned delivered orders, all weeks
├── cleaned_since_launch.csv     # Cleaned delivered orders since launch
├── unit_economics.csv           # Economics by city and hour band
├── weekly_metrics.csv           # Weekly metrics
├── experiment_summary.csv       # Experiment group summary
├── experiment_tests.csv         # Effects, confidence intervals, p-values
├── experiment_weekly.csv        # Weekly experiment trend
└── data/                        # Source dataset files
```

---

## ▶️ Run locally

Requires Python and the packages used by the analysis and dashboard: `pandas`, `numpy`, `scipy`, `plotly`, and `streamlit`.

In a terminal:

```powershell
cd outputs
python analyze.py
streamlit run dashboard.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

---

## 🧭 Definitions

- **Night orders:** orders placed from 00:00 to before 04:00 IST.
- **Launch period:** 28 September 2026 onward.
- **Contribution per order:** net revenue after discounts, minus rider, packaging, and allocated night-store costs.
- **Experiment lift:** free-delivery night orders per assigned user compared with control.

---

## 📄 Report

Read the full analysis, all 12 answers, experiment methodology, risks, and CFO memo in [`outputs/report.md`](outputs/report.md).

---

## 🛠️ Tools

Python · pandas · NumPy · SciPy · Plotly · Streamlit
