import sys
import json
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import DB_FILE, CLEAN_ORDERS_FILE
from src.cleaning import run_pipeline
from src.analytics import load_orders, load_quality, build_answer_table
from ui.components import load_css, card_html, sql_blocks, highlight

st.set_page_config(
    page_title="Zippto Night Owl | Executive Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="auto",
)

# -----------------------------------------------------------------------------
# Design system
# -----------------------------------------------------------------------------
NAVY = "#17243B"
NAVY_2 = "#223552"
BLUE = "#4263EB"
TEAL = "#0F9D83"
RED = "#E15B64"
AMBER = "#D99A32"
INK = "#17243B"
MUTED = "#718096"
BORDER = "#E7ECF3"
BG = "#F4F7FB"

load_css()

# -----------------------------------------------------------------------------
# Data access
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Preparing the cleaned analytics model…")
def get_data():
    if not DB_FILE.exists() or not CLEAN_ORDERS_FILE.exists():
        run_pipeline()
    return load_orders(), load_quality()

try:
    orders, quality = get_data()
except Exception as exc:
    st.error(f"Could not load the analytical dataset: {exc}")
    st.info("Run `python -m src.pipeline` from the project directory and refresh.")
    st.stop()

answers, city_net, assignments, margin_city = build_answer_table(orders)
launch = orders.loc[orders["since_launch"]].copy()

# -----------------------------------------------------------------------------
# Sidebar navigation and filters
# -----------------------------------------------------------------------------
st.sidebar.markdown("<div class='brand'><i>☾</i><div><b>ZIPTTO</b><span>NIGHT OWL – BUSINESS INTELLIGENCE</span></div></div>", unsafe_allow_html=True)
st.sidebar.markdown("<div class='side-title'>Workspace</div>", unsafe_allow_html=True)
pages = [
    "Executive overview",
    "Unit economics",
    "Experiment analysis",
    "Data quality",
    "12 business questions",
]
page = st.sidebar.radio("Navigate", pages, label_visibility="collapsed",
                        format_func=lambda p: f":material/{dict(zip(pages, ['dashboard','payments','science','verified','quiz']))[p]}: {p}")
st.sidebar.divider()
st.sidebar.markdown("<div class='side-title'>Report filters</div>", unsafe_allow_html=True)
cities = ["All cities"] + sorted(launch["city"].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("City", cities, index=0)
if selected_city != "All cities":
    launch = launch.loc[launch["city"].eq(selected_city)]
with st.sidebar.expander("Time window and cohort"):
    st.markdown("**Night:** 00:00–03:59 IST  \n**Day:** 04:00–23:59 IST  \n**Launch cohort:** 28 Sep 2026 onward")

night = launch.loc[launch["is_night"]]
day = launch.loc[~launch["is_night"]]
money = lambda x: f"-₹{-x:,.2f}" if x < 0 else f"₹{x:,.2f}"
period = f"{launch.order_date_ist.min():%d %b %Y} – {launch.order_date_ist.max():%d %b %Y}" if len(launch) else "No orders"
night_share = (len(night) / len(launch) * 100) if len(launch) else 0
night_margin = night["contribution_margin"].mean() if len(night) else 0
day_margin = day["contribution_margin"].mean() if len(day) else 0

# Consistent Plotly styling
def polish(fig, height=340):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=12, r=12, t=28, b=12),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Inter, sans-serif", color="#65748B", size=11),
        title_font=dict(family="Inter, sans-serif", color=INK, size=15),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor=NAVY, font=dict(color="white", family="Inter")),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=BORDER)
    fig.update_yaxes(gridcolor="#EDF1F6", zerolinecolor="#CBD5E1")
    return fig


def metric_card(label, value, icon, foot, accent=BLUE):
    st.markdown(card_html(label, value, icon, foot, accent), unsafe_allow_html=True)


def metric_row():
    ok = len(night) and len(day)
    def gap(n, d, fmt, higher_is_good=True):
        if not ok:
            return None, "neutral"
        diff = n - d
        return f"{'▲' if diff >= 0 else '▼'} {fmt(abs(diff))} vs day", "good" if (diff >= 0) == higher_is_good else "bad"
    aov_n, aov_d = night.gmv.mean(), day.gmv.mean()
    ot_n, ot_d = night.is_ontime.mean() * 100, day.is_ontime.mean() * 100
    cards = [
        ("Delivered orders", f"{len(launch):,}", "▦", "Cleaned orders since launch", BLUE),
        ("Night order share", f"{night_share:.2f}%", "☾", "Orders placed 00:00–03:59 IST", AMBER),
        ("Night contribution / order", money(night_margin) if len(night) else "—", "₹", "After variable and store costs", RED if night_margin < 0 else TEAL, *gap(night_margin, day_margin, money)),
        ("Day contribution / order", money(day_margin) if len(day) else "—", "₹", "After variable and store costs", TEAL if day_margin >= 0 else RED),
        ("Night average order value", money(aov_n) if len(night) else "—", "◈", "Mean GMV per delivered order", BLUE, *gap(aov_n, aov_d, money)),
        ("Night on-time rate", f"{ot_n:.2f}%" if len(night) else "—", "◷", "Delivered within promised time", BLUE, *gap(ot_n, ot_d, lambda v: f"{v:.2f} pts")),
    ]
    st.markdown("<div class='grid'>" + "".join(card_html(*c) for c in cards) + "</div>", unsafe_allow_html=True)


def page_header(kicker, title, description):
    st.markdown(
        f"<div class='intro'><h1>{title}</h1><p>{description}</p></div>",
        unsafe_allow_html=True,
    )

# -----------------------------------------------------------------------------
# Executive overview
# -----------------------------------------------------------------------------
if page == "Executive overview":
    st.markdown(
        f"<div class='hero'><h2>Are late-night orders making or losing money?</h2><p>Midnight-to-4 AM grocery economics for Zippto.</p>"
        f"<span class='chip'>{period}</span><span class='chip'>{selected_city}</span><span class='chip'>India AI Open, Round 2</span></div>",
        unsafe_allow_html=True,
    )
    metric_row()
    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.subheader("Orders by time band")
        bands = pd.DataFrame({"Time band": ["Night · 00–04", "Day · 04–24"], "Orders": [len(night), len(day)]})
        fig = px.bar(
            bands, x="Time band", y="Orders", color="Time band", text_auto=",",
            color_discrete_map={"Night · 00–04": BLUE, "Day · 04–24": "#A8B6CC"},
        )
        fig.update_traces(marker_line_width=0, textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False, yaxis_title="Delivered orders", xaxis_title="")
        st.plotly_chart(polish(fig, 350), use_container_width=True)
    with right:
        st.subheader("Contribution margin per order")
        cm = pd.DataFrame({"Time band": ["Night", "Day"], "Contribution margin": [night_margin, day_margin]})
        fig = px.bar(
            cm, x="Time band", y="Contribution margin", color="Time band", text_auto=".2f",
            color_discrete_map={"Night": RED, "Day": TEAL},
        )
        fig.add_hline(y=0, line_dash="dot", line_color="#65748B", line_width=1.5)
        fig.update_traces(marker_line_width=0, textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False, yaxis_title="₹ per order", xaxis_title="")
        st.plotly_chart(polish(fig, 350), use_container_width=True)

    st.subheader("Net GMV by city")
    city_view = launch.groupby("city", as_index=False).agg(Net_GMV=("net_gmv", "sum"), Orders=("order_id", "count"))
    city_view = city_view.sort_values("Net_GMV", ascending=True)
    fig = px.bar(city_view, x="Net_GMV", y="city", orientation="h", text_auto=",",
                 color="Net_GMV", color_continuous_scale=["#C9D5F5", BLUE], hover_data={"Orders": True})
    fig.update_traces(marker_line_width=0, textposition="outside", cliponaxis=False)
    fig.update_layout(coloraxis_showscale=False, xaxis_title="Net GMV (₹)", yaxis_title="", height=300)
    st.plotly_chart(polish(fig, 310), use_container_width=True)

    if night_margin < 0:
        st.markdown(
            f"<div class='insight'><strong>Executive signal:</strong> Night orders currently average <strong>{money(night_margin)} contribution per order</strong>. Protect the repeat-demand opportunity, but prioritize rider utilization, store-cost allocation and city-level pricing before expanding the midnight service.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div class='insight'><strong>Executive signal:</strong> Night orders are contribution-positive at <strong>{money(night_margin)} per order</strong>. Validate that this remains true across cities and weeks before scaling.</div>",
            unsafe_allow_html=True,
        )

# -----------------------------------------------------------------------------
# Unit economics
# -----------------------------------------------------------------------------
elif page == "Unit economics":
    page_header("FINANCIAL PERFORMANCE", "Unit economics", "Understand where each rupee is earned or spent across night and day orders.")
    metric_row()
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Operating performance comparison")
    comparison = pd.DataFrame({
        "Metric": ["Orders", "Average GMV / order", "On-time rate", "Refund rate", "Contribution margin / order"],
        "Night": [len(night), night.gmv.mean(), night.is_ontime.mean() * 100,
                  night.refund_gmv.sum() / night.gmv.sum() * 100 if night.gmv.sum() else 0, night_margin],
        "Day": [len(day), day.gmv.mean(), day.is_ontime.mean() * 100,
                day.refund_gmv.sum() / day.gmv.sum() * 100 if day.gmv.sum() else 0, day_margin],
    })
    st.dataframe(comparison, hide_index=True, use_container_width=True,
                 column_config={"Night": st.column_config.NumberColumn(format="%.2f"),
                                "Day": st.column_config.NumberColumn(format="%.2f")})

    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Night margin by city")
        mc = night.groupby("city", as_index=False).agg(
            Contribution=("contribution_margin", "mean"), Orders=("order_id", "count"),
            Store_cost=("night_store_cost_per_order", "mean"))
        fig = px.bar(mc.sort_values("Contribution"), x="Contribution", y="city", orientation="h",
                     color="Contribution", color_continuous_scale=[RED, AMBER, TEAL], color_continuous_midpoint=0,
                     hover_data=["Orders", "Store_cost"], text_auto=".2f")
        fig.add_vline(x=0, line_dash="dot", line_color="#64748B")
        fig.update_layout(coloraxis_showscale=False, xaxis_title="₹ contribution / order", yaxis_title="", height=340)
        st.plotly_chart(polish(fig, 350), use_container_width=True)
    with right:
        st.subheader("Average margin components")
        components = pd.DataFrame({
            "Component": ["Net revenue", "Rider cost", "Packaging", "Night store cost"],
            "Night": [night.net_revenue.mean(), -night.rider_cost.mean(), -night.packaging_cost.mean(), -night.night_store_cost_per_order.mean()],
            "Day": [day.net_revenue.mean(), -day.rider_cost.mean(), -day.packaging_cost.mean(), -day.night_store_cost_per_order.mean()],
        })
        st.dataframe(components, hide_index=True, use_container_width=True,
                     column_config={"Night": st.column_config.NumberColumn(format="₹%.2f"),
                                    "Day": st.column_config.NumberColumn(format="₹%.2f")})
        st.caption("Negative values represent costs deducted from net revenue.")
    a, b = st.columns(2, gap="large")
    for col, title, names, cols in [
        (a, "Revenue per order", ["GMV", "Net GMV", "Net revenue"], ["gmv", "net_gmv", "net_revenue"]),
        (b, "Cost per order", ["Rider", "Packaging", "Night store"], ["rider_cost", "packaging_cost", "night_store_cost_per_order"]),
    ]:
        with col:
            st.subheader(title)
            data = pd.DataFrame({"Item": names * 2, "Band": ["Night"] * 3 + ["Day"] * 3,
                                 "₹ per order": [f[c].mean() for f in (night, day) for c in cols]})
            fig = px.bar(data, x="Item", y="₹ per order", color="Band", barmode="group",
                         color_discrete_map={"Night": BLUE, "Day": "#A8B6CC"})
            fig.update_layout(xaxis_title="", legend_title_text="")
            st.plotly_chart(polish(fig, 320), use_container_width=True)
    st.markdown("<div class='insight'><strong>How to read this:</strong> Contribution margin includes net revenue after discounts and linked refunds, less rider, packaging and allocated store costs. A positive AOV or GMV does not by itself imply a profitable order.</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Experiment analysis
# -----------------------------------------------------------------------------
elif page == "Experiment analysis":
    page_header("CAUSAL IMPACT", "Free-delivery experiment", "Compare night-order frequency between randomly assigned free-delivery and control customers.")
    con_groups = assignments.groupby("experiment_group").agg(
        Assigned_users=("customer_id", "nunique"), Night_orders=("night_orders", "sum"),
        Orders_per_user=("night_orders", "mean")).reset_index()
    treatment = con_groups.loc[con_groups.experiment_group.eq("free_delivery"), "Orders_per_user"].iloc[0]
    control = con_groups.loc[con_groups.experiment_group.eq("control"), "Orders_per_user"].iloc[0]
    lift = (treatment / control - 1) * 100 if control else 0
    c1, c2, c3 = st.columns(3, gap="medium")
    with c1: metric_card("Free-delivery orders / user", f"{treatment:.4f}", "＋", "Treatment group", BLUE)
    with c2: metric_card("Control orders / user", f"{control:.4f}", "＝", "Control group", AMBER)
    with c3: metric_card("Relative demand lift", f"{lift:+.2f}%", "↗", "Treatment vs control", TEAL if lift >= 0 else RED)
    q12 = answers.loc[answers.question.eq(12), "answer"].iloc[0]
    found = re.search(r"lift (-?[\d.]+)% \(95% bootstrap CI (-?[\d.]+)% to (-?[\d.]+)%; Welch p=([^)]+)\)", q12)
    if selected_city != "All cities":
        st.info("The experiment is read across all cities; the city filter does not apply here.")
    if found:
        point, low, high = map(float, found.groups()[:3])
        p_value = float(found[4])
        verdict = ("Statistically significant lift" if p_value < 0.05 and low > 0 else
                   "Statistically significant drop" if p_value < 0.05 and high < 0 else "Not statistically significant")
        (st.success if p_value < 0.05 and low > 0 else st.warning)(
            f"{verdict} at the 5% level. 95% bootstrap CI: {low:.2f}% to {high:.2f}%. Welch p = {found[4]}.")
        fig = go.Figure(go.Scatter(x=[point], y=["Relative lift"], mode="markers", marker=dict(size=16, color=BLUE),
                                   error_x=dict(type="data", symmetric=False, array=[high - point], arrayminus=[point - low], thickness=3, width=10)))
        fig.add_vline(x=0, line_dash="dot")
        fig.update_layout(xaxis_title="Lift vs control (%) with 95% CI")
        st.plotly_chart(polish(fig, 190), use_container_width=True)
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.subheader("Assignment and order outcomes")
        st.dataframe(con_groups, hide_index=True, use_container_width=True,
                     column_config={"Orders_per_user": st.column_config.NumberColumn(format="%.4f")})
    with right:
        st.subheader("Night orders per assigned user")
        fig = px.bar(con_groups, x="experiment_group", y="Orders_per_user", color="experiment_group",
                     text_auto=".4f", color_discrete_sequence=[BLUE, "#A8B6CC"])
        fig.update_traces(marker_line_width=0, textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Orders per user")
        st.plotly_chart(polish(fig, 330), use_container_width=True)
    st.warning("A demand lift does not prove a profit lift. Compare incremental contribution margin and delivery-fee subsidy before scaling free delivery.")

# -----------------------------------------------------------------------------
# Data quality
# -----------------------------------------------------------------------------
elif page == "Data quality":
    page_header("TRUST & GOVERNANCE", "Data quality & cleaning audit", "A transparent record of the transformations applied before business metrics are calculated.")
    qcols = st.columns(4, gap="medium")
    quality_metrics = [
        ("Raw order rows", f"{quality['raw_order_rows']:,}", "▤", BLUE),
        ("Duplicate rows removed", f"{quality['duplicate_order_rows_removed']:,}", "⌫", AMBER),
        ("UTC timestamp rows", f"{quality['raw_utc_timestamp_rows']:,}", "◷", BLUE),
        ("Clean delivered orders", f"{quality['delivered_orders_after_cleaning']:,}", "✓", TEAL),
    ]
    for col, args in zip(qcols, quality_metrics):
        with col:
            metric_card(args[0], args[1], args[2], "Pipeline audit metric", args[3])
    kept = quality["delivered_orders_after_cleaning"] / quality["raw_order_rows"]
    st.progress(min(kept, 1.0), text=f"{kept:.1%} of raw rows remain as clean delivered orders")
    st.subheader("Validation checks on the loaded data")
    for name, passed in [("Order IDs are unique", orders.order_id.is_unique),
                         ("Every order has DELIVERED status", orders.status.str.upper().eq("DELIVERED").all()),
                         ("No test orders remain", not orders.is_test.any())]:
        (st.success if passed else st.error)(f"{'Passed' if passed else 'Failed'}: {name}")
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.subheader("Cleaning rules applied")
        for rule in quality["cleaning_policy"]:
            st.markdown(f"- {rule}")
    with right:
        st.subheader("Pipeline audit export")
        st.markdown("Download the machine-readable audit to inspect row counts, issue handling and cleaning decisions.")
        st.download_button("↓  Download data-quality audit JSON", data=json.dumps(quality, indent=2),
                           file_name="data_quality_audit.json", mime="application/json", use_container_width=True)
    with st.expander("View complete audit payload"):
        st.json(quality)

# -----------------------------------------------------------------------------
# Twelve business questions
# -----------------------------------------------------------------------------
else:
    page_header("CHALLENGE ANSWER KEY", "12 business questions", "The complete answer set, with calculation definitions and downloadable evidence.")
    st.markdown("<div class='insight'><strong>Scope:</strong> Cleaned, delivered orders in the post-launch cohort. Answers cover all cities; the sidebar city filter does not change them. Q1, Q10 and Q11 use the full dataset or raw input.</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    queries = sql_blocks(Path(__file__).resolve().parent / "sql" / "answers.sql")
    for row in answers.itertuples():
        st.markdown(f"<div class='card q'><b>Question {row.question}</b><div class='a'>{highlight(row.answer)}</div><small>{row.method}</small></div>", unsafe_allow_html=True)
        if row.question in queries:
            with st.expander(f"SQL for question {row.question}"):
                st.code(queries[row.question], language="sql")
    with st.expander("All answers as a table"):
        st.dataframe(answers, hide_index=True, use_container_width=True)
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("↓  Download 12 answers (CSV)", answers.to_csv(index=False),
                           file_name="zippto_12_answers.csv", mime="text/csv", use_container_width=True)
    with c2:
        st.download_button("↓  Download city net GMV (CSV)", city_net.to_csv(index=False),
                           file_name="city_net_gmv.csv", mime="text/csv", use_container_width=True)
    with st.expander("SQL implementation reference"):
        sql_path = Path(__file__).resolve().parent / "sql" / "answers.sql"
        if sql_path.exists():
            st.code(sql_path.read_text(encoding="utf-8"), language="sql")
        else:
            st.info("SQL reference file is not present in this project package.")

# -----------------------------------------------------------------------------
# Footer
# -----------------------------------------------------------------------------
st.markdown("<br><hr>", unsafe_allow_html=True)
st.markdown(
    "<div style='display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;color:#8A97AA;font-size:.72rem'>"
    "<span><strong style='color:#53627A'>ZIPTTO NIGHT OWL</strong> · Executive analytics workspace</span>"
    "<span>India AI Open · Round 2 · Currency: INR · IST</span></div>",
    unsafe_allow_html=True,
)
