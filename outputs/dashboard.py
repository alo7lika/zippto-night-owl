from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
st.set_page_config(page_title="Zippto | Night Owl", page_icon="🔷", layout="wide", initial_sidebar_state="expanded")


@st.cache_data(show_spinner="Loading cleaned orders…")
def load_orders():
    base = pd.read_csv(ROOT / "cleaned_since_launch.csv", parse_dates=["timestamp_ist"])
    assigned = pd.read_csv(ROOT / "data" / "experiment_assignment.csv")
    base = base.merge(assigned[["customer_id", "experiment_group"]], on="customer_id", how="left")
    base["period"] = base.timestamp_ist.dt.strftime("%G-W%V")
    base["time_band"] = base["night"].map({True: "Night", False: "Day"})
    return base


def money(v, d=0):
    return f"{'−' if round(v, d) < 0 else ''}₹{abs(v):,.{d}f}"


orders = load_orders()

BG, SURFACE, SURFACE_2, STROKE = "#0d1117", "#131923", "#171d27", "#262c38"
WHITE, MUTED, ORANGE, ORANGE_LIGHT = "#F2F6FD", "#8b93a1", "#f2751a", "#ffb06a"
GOOD, BAD = "#a8d5a2", "#ff7262"

st.markdown(f"""<style>
*, *::before, *::after {{ box-sizing:border-box; }}
.stApp {{ background:{BG}; color:{WHITE}; }}
[data-testid="stHeader"] {{ height:0; background:transparent; }}
[data-testid="stToolbar"], footer {{ visibility:hidden; }}
[data-testid="stSidebar"][aria-expanded="true"] {{ width:215px !important; min-width:215px !important; max-width:215px !important; }}
[data-testid="stSidebar"] {{ background:#10141c; border-right:1px solid {STROKE}; }}
.block-container {{ padding:1rem 2rem 2rem; max-width:none; }}
[data-testid="stMarkdownContainer"] {{ color:{WHITE}; }}
.brand {{ font:italic 900 30px 'Trebuchet MS',sans-serif; color:{ORANGE}; }}
.brand-sub,.side-label {{ color:{MUTED}; font-size:10px; letter-spacing:1.8px; }}
.side-label {{ margin:22px 0 4px; font-weight:800; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ width:100%; padding:8px 12px; border-radius:8px; border-left:3px solid transparent; }}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{ display:none; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background:#2a1b11; border-left-color:{ORANGE}; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{ color:{ORANGE_LIGHT}; font-weight:700; }}
[data-baseweb="select"] > div, [data-baseweb="input"] > div {{ background:{SURFACE_2}; border-color:{STROKE}; color:{WHITE}; }}
[data-testid="stTextInput"] input {{ color:{WHITE}; }}
.stDownloadButton button {{ background:{SURFACE_2}; border:1px solid {STROKE}; color:{WHITE}; }}
.page-kicker {{ color:{ORANGE}; letter-spacing:2px; font-size:10px; font-weight:900; }}
.page-title {{ font:800 32px/1.15 Georgia,serif; margin:8px 0 4px; }}
.page-sub,.section-sub {{ color:{MUTED}; font-size:12px; }}
.section-title {{ font-size:15px; font-weight:750; }}
.kpi,.panel,.blue-panel {{ box-sizing:border-box; background:{SURFACE}; border:1px solid {STROKE}; border-radius:10px; padding:18px 22px; }}
.st-key-flow, .st-key-service, .st-key-city, .st-key-recent {{ min-width:0 !important; width:100% !important; max-width:100% !important; box-sizing:border-box !important; overflow:hidden !important; }}
:is(.st-key-flow,.st-key-service,.st-key-city,.st-key-recent) :is([data-testid="stElementContainer"],[data-testid="element-container"],[data-testid="stFullScreenFrame"],[data-testid="stMarkdown"],[data-testid="stMarkdownContainer"],[data-testid="stPlotlyChart"]) {{ width:100% !important; max-width:100% !important; min-width:0 !important; box-sizing:border-box; }}
.st-key-flow .js-plotly-plot, .st-key-flow .plot-container {{ max-width:100% !important; }}
.row > span, .row > b {{ min-width:0; }}
.track {{ min-width:0; }}
.val {{ flex:none; }}
.orders {{ margin:0 !important; }}
.st-key-flow,.st-key-service,.st-key-city,.st-key-recent {{ box-sizing:border-box; width:100% !important; max-width:100% !important; min-width:0 !important; overflow:hidden; background:{SURFACE}; border-color:{STROKE} !important; border-radius:10px; }}
:is(.st-key-flow,.st-key-service,.st-key-city,.st-key-recent) :is([data-testid="stElementContainer"],.element-container,[data-testid="stMarkdown"],[data-testid="stMarkdownContainer"],[data-testid="stPlotlyChart"],.stPlotlyChart) {{ width:100% !important; max-width:100% !important; min-width:0; }}
:is(.st-key-flow,.st-key-service,.st-key-city,.st-key-recent) [data-testid="stMarkdownContainer"] {{ margin-bottom:0; }}
.row,.track,.table-wrap {{ box-sizing:border-box; min-width:0; }}
.kpi {{ min-height:100px; }}
.kpi span {{ display:block; color:{MUTED}; font-size:11px; text-transform:uppercase; }}
.kpi b {{ font-size:26px; }}
.kpi.night,.blue-panel {{ background:#1e1813; border-color:#4d301c; }}
.kpi.night span {{ color:{ORANGE_LIGHT}; }}
.kpi.night b {{ color:{BAD}; }}
.st-key-flow {{ min-height:362px; }}
.st-key-city,.st-key-recent {{ min-height:222px; }}
.insight-label {{ color:{ORANGE_LIGHT}; text-transform:uppercase; letter-spacing:1.3px; font-weight:800; font-size:10px; }}
.insight-number {{ font-size:25px; font-weight:800; }}
.insight-copy {{ color:#A8B8CE; font-size:12px; }}
.headline {{ font-size:13px; font-weight:750; margin:14px 0 10px; line-height:1.55; }}
.row {{ display:flex; justify-content:space-between; align-items:center; gap:10px; padding:7px 0; font-size:12px; width:100%; min-width:0; overflow:hidden; }}
.row > span:first-child {{ flex:1 1 auto; min-width:0; }}
.row > b {{ flex:0 0 auto; text-align:right; }}
.st-key-service .row {{ display:grid; grid-template-columns:minmax(0,1fr) max-content; width:100%; overflow:hidden; }}
.st-key-service .row span {{ overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.st-key-service .row b {{ justify-self:end; white-space:nowrap; }}
.track {{ flex:1; height:10px; border-radius:6px; background:#2a2119; overflow:hidden; }}
.track i {{ display:block; height:100%; border-radius:6px; }}
.name {{ width:78px; font-weight:700; }}
.val {{ width:48px; text-align:right; }}
.orders {{ display:table; width:100% !important; max-width:100% !important; table-layout:fixed; border-collapse:collapse; font-size:12px; }}
.orders tr, .orders th, .orders td {{ border:0 !important; text-align:left; padding:9px 12px; }}
.orders th {{ background:{SURFACE_2}; color:{MUTED}; font-size:10px; text-transform:uppercase; }}
.table-wrap {{ width:100%; min-width:0; overflow:hidden; }}
.orders td {{ overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.st-key-service,.st-key-city,.st-key-recent {{ width:100%; min-width:0; overflow:hidden; }}
</style>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand">zippto</div><div class="brand-sub">NIGHT OWL · BI</div><div class="side-label">WORKSPACE</div>', unsafe_allow_html=True)
    page = st.radio("Main navigation", ["Overview", "Night shift", "City performance", "Experiment"], label_visibility="collapsed", key="navigation")
    st.markdown('<div class="side-label">FILTERS</div>', unsafe_allow_html=True)
    city_pick = st.multiselect("City", sorted(orders.city.unique()), default=sorted(orders.city.unique()), key="city_filter")
    week_pick = st.multiselect("Week", sorted(orders.period.unique()), default=sorted(orders.period.unique()), format_func=lambda p: p.split("-")[-1], key="week_filter")

# Same rows as before: orders without an experiment group stay excluded.
mask = orders.experiment_group.notna()
if city_pick:
    mask &= orders.city.isin(city_pick)
if week_pick:
    mask &= orders.period.isin(week_pick)
filtered = orders[mask]
query = st.session_state.get("order_search", "").strip().casefold()
if query:
    cols = filtered[["order_id", "customer_id", "city", "time_band", "experiment_group"]].astype(str)
    filtered = filtered[cols.apply(lambda c: c.str.casefold().str.contains(query, regex=False)).any(axis=1)]

with st.sidebar:
    st.download_button("↓  Export data", filtered.to_csv(index=False).encode("utf-8"), "zippto_filtered_orders.csv", "text/csv", use_container_width=True)
    st.caption("28 Sep — 22 Nov 2026 · IST")

night, day = filtered[filtered.night], filtered[~filtered.night]

header, search_col = st.columns([3.6, 1.1])
with header:
    heading = {"Overview": "After midnight, demand keeps moving.", "Experiment": "Free delivery experiment"}.get(page, page)
    st.markdown(f'<div class="page-kicker">ZIPPTO / NIGHT OWL · OPERATIONS INTELLIGENCE</div><div class="page-title">{heading}</div><div class="page-sub">A clear read on late-night delivery, customer habit, and contribution.</div>', unsafe_allow_html=True)
with search_col:
    st.text_input("Search orders", placeholder="Search orders, customer, city", label_visibility="collapsed", key="order_search")

if page == "Overview":
    if filtered.empty:
        st.info("No orders match. Clear the search or change the filters.")
        st.stop()
    night_cm = money(night.contribution_margin.mean(), 2) if len(night) else "—"
    gmv = filtered.gmv.sum() - filtered.refund_gmv.sum()
    gmv_text = f"₹{gmv / 1e6:.1f}M" if gmv >= 1e6 else money(gmv)
    kpis = [("Delivered orders", f"{len(filtered):,}", ""), ("Net GMV after refunds", gmv_text, ""), ("Night contribution / order", night_cm, "night")]
    for col, (label, value, cls) in zip(st.columns(3), kpis):
        col.markdown(f'<div class="kpi {cls}"><span>{label}</span><b>{value}</b></div>', unsafe_allow_html=True)

    center, right = st.columns([6.7, 3.3], gap="small")
    with center, st.container(border=True, key="flow"):
        n_weeks = filtered.period.nunique()
        st.markdown(f'<div class="section-title">Weekly order flow</div><div class="section-sub">Delivered day orders and night orders · {n_weeks} week{"s" if n_weeks != 1 else ""}</div>', unsafe_allow_html=True)
        weekly = filtered.groupby(["period", "time_band"]).size().unstack(fill_value=0).reindex(columns=["Day", "Night"], fill_value=0)
        weeks = [p.split("-")[-1] for p in weekly.index]
        fig = go.Figure([
            go.Bar(x=weeks, y=weekly.Day, name="Day orders", marker_color=ORANGE, width=.32, offset=-.33),
            go.Bar(x=weeks, y=weekly.Night, name="Night orders", marker_color=ORANGE_LIGHT, width=.22, offset=.03),
        ])
        fig.update_layout(height=270, barmode="overlay", barcornerradius=4, margin=dict(l=0, r=0, t=8, b=0),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color=MUTED, size=11),
                          legend=dict(orientation="h", x=0, y=-.18), xaxis=dict(showgrid=False, tickangle=0),
                          yaxis=dict(gridcolor=STROKE, dtick=5000 if weekly.values.max() >= 10000 else None))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with right:
        st.markdown(f'<div class="blue-panel"><div class="insight-label">Night shift pulse</div><div class="headline">Demand is meaningful;<br>unit economics need work.</div><div class="row"><span>Night share of orders</span><b style="color:{ORANGE_LIGHT}">{len(night) / len(filtered):.1%}</b></div><div class="row"><span>Night margin / order</span><b style="color:{BAD}">{night_cm}</b></div></div>', unsafe_allow_html=True)
        with st.container(border=True, key="service"):
            ontime = filtered.delivered_minutes.le(filtered.promised_minutes).mean()
            repeat = filtered.groupby("customer_id").size().ge(2).mean()
            rows = [("Average order value", money(filtered.gmv.mean()), WHITE), ("On-time delivery", f"{ontime:.1%}", ORANGE_LIGHT), ("Repeat rate", f"{repeat:.1%}", ORANGE_LIGHT)]
            st.markdown('<div class="section-title">Service & customer</div>' + "".join(f'<div class="row"><span>{a}</span><b style="color:{c}">{b}</b></div>' for a, b, c in rows), unsafe_allow_html=True)

    city_col, recent_col = st.columns([4, 6])
    with city_col, st.container(border=True, key="city"):
        margins = night.groupby("city").contribution_margin.mean().sort_values()
        biggest = max(margins.abs().max(), 1) if len(margins) else 1
        html = '<div class="section-title">City night margin</div><div class="section-sub">Contribution per night order · ranked</div>'
        for i, (city, v) in enumerate(margins.items()):
            color = GOOD if v >= 0 else [BAD, "#e87d43", "#c9925f"][min(i, 2)]
            html += f'<div class="row"><span class="name" style="color:{color}">{escape(city)}</span><div class="track"><i style="width:{abs(v) / biggest * 88:.1f}%;background:{color}"></i></div><span class="val" style="color:{color}">{money(v)}</span></div>'
        st.markdown(html, unsafe_allow_html=True)
    with recent_col, st.container(border=True, key="recent"):
        body = "".join(
            f'<tr><td>{escape(str(r.order_id))}</td><td>{escape(r.city)}</td><td style="color:{ORANGE_LIGHT}">{r.time_band}</td><td>{money(r.gmv)}</td><td style="color:{GOOD if r.contribution_margin >= 0 else BAD}">{money(r.contribution_margin, 2)}</td></tr>'
            for r in filtered.nlargest(3, "timestamp_ist").itertuples())
        st.markdown(f'<div class="section-title">Recent orders</div><div class="section-sub">Latest delivered orders in the current selection</div><div class="table-wrap"><table class="orders"><tr><th>Order ID</th><th>City</th><th>Time band</th><th>GMV</th><th>Contribution</th></tr>{body}</table></div>', unsafe_allow_html=True)

else:
    def style(fig, height):
        fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=SURFACE, font=dict(color=WHITE), margin=dict(l=5, r=5, t=10, b=5),
                          xaxis=dict(title=None, color=MUTED, showgrid=False), yaxis=dict(color=MUTED, gridcolor=STROKE), legend=dict(orientation="h", y=1.12, x=0))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    def card(label, value, copy, cls="blue-panel"):
        st.markdown(f'<div class="{cls}"><div class="insight-label">{label}</div><div class="insight-number">{value}</div><div class="insight-copy">{copy}</div></div>', unsafe_allow_html=True)

    def title(text, sub=""):
        st.markdown(f'<div class="section-title">{text}</div><div class="section-sub">{sub}</div>', unsafe_allow_html=True)

    def table(df):
        st.dataframe(df, use_container_width=True, hide_index=True)

    if page == "Night shift":
        title("Night versus day", "The fixed night-store cost is included in contribution margin.")
        data = filtered.assign(ontime=filtered.delivered_minutes.le(filtered.promised_minutes))
        compare = data.groupby("time_band").agg(Orders=("order_id", "size"), AOV=("gmv", "mean"), Margin=("contribution_margin", "mean"), On_time=("ontime", "mean"), refunds=("refund_gmv", "sum"), gmv=("gmv", "sum")).reset_index()
        compare["Refund rate"] = compare.refunds / compare.gmv
        table(compare.drop(columns=["refunds", "gmv"]))
        left, right = st.columns([1.7, 1])
        with left:
            style(px.bar(night.groupby("period").size().rename("Orders").reset_index(), x="period", y="Orders", color_discrete_sequence=[ORANGE]), 320)
        with right:
            if len(night):
                card("Night repeat rate", f"{night.groupby('customer_id').size().ge(2).mean():.1%}", "Share of night customers who placed at least two night orders.")
            if len(night) and len(day):
                card("On-time after midnight", f"{night.delivered_minutes.le(night.promised_minutes).mean():.1%}", f"versus {day.delivered_minutes.le(day.promised_minutes).mean():.1%} in daytime orders.", "panel")

    elif page == "City performance":
        title("City scorecard", "Compare demand and economics across the four launch markets.")
        city = filtered.groupby(["city", "time_band"]).agg(Orders=("order_id", "size"), GMV=("gmv", "sum"), AOV=("gmv", "mean"), Margin_per_order=("contribution_margin", "mean")).reset_index()
        fig = px.bar(city, x="city", y="Margin_per_order", color="time_band", barmode="group", color_discrete_map={"Day": ORANGE, "Night": ORANGE_LIGHT})
        fig.add_hline(y=0, line_color="#536176")
        style(fig, 340)
        table(city)

    else:
        title("Free delivery experiment", "Intention-to-treat · assigned users stay in their original group.")
        exp = pd.read_csv(ROOT / "experiment_summary.csv", index_col=0)
        tests = pd.read_csv(ROOT / "experiment_tests.csv")
        left, right = st.columns([1.6, 1])
        with left:
            shown = exp.reset_index().rename(columns={"experiment_group": "Group", "mean_night_orders": "Night orders / user", "conversion": "Conversion", "frequency": "Orders / user", "aov": "AOV", "margin": "Contribution / user"})
            table(shown[["Group", "users", "Night orders / user", "Conversion", "Orders / user", "AOV", "Contribution / user"]])
            title("Weekly night orders per assigned user")
            wk = pd.read_csv(ROOT / "experiment_weekly.csv")
            style(px.line(wk, x="week", y="orders_per_assigned_user", color="experiment_group", markers=True, color_discrete_map={"control": ORANGE, "free_delivery": ORANGE_LIGHT}), 280)
        with right:
            lift = exp.loc["free_delivery", "mean_night_orders"] / exp.loc["control", "mean_night_orders"] - 1
            card("Night-order lift", f"{lift:+.1%}", "Free delivery versus control, measured per assigned user.")
            title("Treatment effect checks")
            table(tests[["metric", "difference", "ci95_low", "ci95_high", "p_value"]])
        st.caption("Zippto Night Owl · all order timestamps are interpreted in IST · orange accent palette")
