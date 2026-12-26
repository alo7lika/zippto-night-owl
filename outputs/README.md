# Zippto Night Owl analysis

This is a local, reproducible build from the provided dataset. It contains cleaned analysis outputs, an answer table with query logic, a report, and a Streamlit dashboard.

## Start here

1. `report.md` — findings, data-quality decisions, answers, experiment readout and CFO memo.
2. `answers.csv` — each of the 12 required answers and its query logic.
3. `analyze.py` — analysis and cleaning pipeline; inputs are in `data/`.
4. `dashboard.py` — interactive dashboard with city, hour band and week filters plus order drill-down.

## Rebuild

```powershell
python analyze.py
streamlit run dashboard.py
```

Python packages used: pandas, numpy, scipy, streamlit. The analysis also uses matplotlib/plotly environment dependencies only if extending visuals.

## Outputs

- `cleaned_all_orders.csv` and `cleaned_since_launch.csv`
- `unit_economics.csv`, `weekly_metrics.csv`
- `experiment_summary.csv`, `experiment_tests.csv`, `experiment_weekly.csv`
- `answers.csv`, `report.md`

The provided raw files are kept under `data/` for reproducibility. No publishing or remote repository actions are part of this build.
