import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import DB_FILE, CLEAN_ORDERS_FILE
from src.cleaning import run_pipeline
from src.analytics import load_orders, load_quality, build_answer_table

st.set_page_config(
    page_title="Zippto Night Owl | Executive Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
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

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

    :root {{
      --zip-navy: {NAVY}; --zip-blue: {BLUE}; --zip-bg: {BG};
      --zip-ink: {INK}; --zip-muted: {MUTED}; --zip-border: {BORDER};
    }}
    html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}
    .stApp {{ background: var(--zip-bg); color: var(--zip-ink); }}
    [data-testid="stHeader"] {{ background: rgba(244,247,251,.88); }}
    [data-testid="stToolbar"] {{ right: 1.2rem; }}
    .block-container {{ max-width: 1580px; padding-top: 1.35rem; padding-bottom: 3rem; }}

    [data-testid="stSidebar"] {{
      background: linear-gradient(180deg, {NAVY} 0%, #1D2D48 100%);
      border-right: 0;
    }}
    [data-testid="stSidebar"] > div:first-child {{ padding-top: 1.35rem; }}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{ color: #D5DEEC !important; }}
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {{ color: #FFFFFF !important; }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label {{
      background: rgba(255,255,255,.055); border: 1px solid rgba(255,255,255,.07);
      border-radius: 10px; padding: .52rem .65rem; margin: .16rem 0;
      transition: all .18s ease;
    }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
      background: rgba(255,255,255,.12); border-color: rgba(255,255,255,.2);
    }}
    [data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
      background: #293B58; border-color: #415573; color: #fff; border-radius: 10px;
    }}
    [data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,.15); }}

    h1, h2, h3 {{ color: var(--zip-ink); font-family: 'Manrope', sans-serif; letter-spacing: -.035em; }}
    h1 {{ font-size: 2.15rem !important; font-weight: 800 !important; }}
    h2 {{ font-size: 1.42rem !important; font-weight: 750 !important; }}
    h3 {{ font-size: 1.08rem !important; font-weight: 750 !important; }}
    p, li {{ color: #46556B; }}
    [data-testid="stCaptionContainer"] {{ color: var(--zip-muted); }}

    .brand-lockup {{ display:flex; align-items:center; gap:11px; padding:.35rem .15rem 1.2rem; }}
    .brand-mark {{ width:42px; height:42px; display:flex; align-items:center; justify-content:center;
      border-radius:13px; background:linear-gradient(135deg,#F8C65C,#E99B39); color:#17243B;
      font-size:22px; box-shadow:0 7px 18px rgba(0,0,0,.18); }}
    .brand-name {{ color:#fff; font-family:'Manrope',sans-serif; font-weight:800; font-size:1.03rem; line-height:1.2; }}
    .brand-sub {{ color:#AAB9CF; font-size:.72rem; margin-top:3px; }}

    .eyebrow {{ text-transform:uppercase; letter-spacing:.13em; font-size:.69rem; font-weight:800;
      color:{BLUE}; margin-bottom:.4rem; }}
    .hero {{ background:linear-gradient(115deg,{NAVY} 0%,{NAVY_2} 65%,#314D76 100%);
      padding:1.55rem 1.8rem; border-radius:20px; color:white; margin:.15rem 0 1.25rem;
      box-shadow:0 12px 28px rgba(23,36,59,.12); position:relative; overflow:hidden; }}
    .hero:after {{ content:' '; position:absolute; width:230px; height:230px; border-radius:50%;
      right:-65px; top:-110px; background:rgba(255,255,255,.055); }}
    .hero-kicker {{ color:#B8C9E2; font-size:.72rem; letter-spacing:.13em; text-transform:uppercase; font-weight:800; }}
    .hero-title {{ color:#fff; font-family:'Manrope',sans-serif; font-size:1.75rem; font-weight:800;
      letter-spacing:-.045em; margin:.32rem 0 .35rem; }}
    .hero-copy {{ color:#D3DDED; font-size:.9rem; margin:0; }}
    .hero-pill {{ display:inline-block; background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.16);
      color:#E8EFF9; border-radius:30px; padding:.35rem .65rem; font-size:.72rem; margin-top:.9rem; }}

    .metric-card {{ background:#fff; border:1px solid var(--zip-border); border-radius:16px;
      padding:1rem 1.05rem .95rem; min-height:122px; box-shadow:0 3px 12px rgba(25,42,70,.035);
      transition:transform .18s ease, box-shadow .18s ease; }}
    .metric-card:hover {{ transform:translateY(-2px); box-shadow:0 9px 22px rgba(25,42,70,.075); }}
    .metric-top {{ display:flex; align-items:center; justify-content:space-between; gap:8px; }}
    .metric-label {{ color:#718096; font-size:.76rem; font-weight:700; }}
    .metric-icon {{ width:29px; height:29px; display:flex; align-items:center; justify-content:center;
      border-radius:9px; background:#EFF3FF; color:{BLUE}; font-size:.9rem; }}
    .metric-value {{ color:{INK}; font-family:'Manrope',sans-serif; font-size:1.75rem; font-weight:800;
      letter-spacing:-.055em; margin-top:.55rem; line-height:1.05; }}
    .metric-foot {{ color:#98A2B3; font-size:.68rem; margin-top:.42rem; }}
    .section-card {{ background:#fff; border:1px solid var(--zip-border); border-radius:17px;
      padding:1.1rem 1.2rem; box-shadow:0 3px 12px rgba(25,42,70,.03); }}
    .section-kicker {{ color:#8492A6; text-transform:uppercase; letter-spacing:.12em; font-size:.66rem; font-weight:800; }}
    .insight {{ background:#EDF4FF; border:1px solid #DCE8FF; border-left:4px solid {BLUE};
      border-radius:12px; padding:.9rem 1rem; color:#344563; font-size:.86rem; }}
    .insight strong {{ color:{NAVY}; }}
    .status-dot {{ display:inline-block; width:7px; height:7px; border-radius:50%; background:#36B37E; margin-right:6px; }}
    .page-intro {{ margin-bottom:1rem; }}
    .page-intro p {{ color:{MUTED}; margin-top:-.45rem; }}
    .stButton button, .stDownloadButton button {{ border-radius:10px; font-weight:700; border:1px solid {BORDER}; }}
    .stButton button[kind="primary"] {{ background:{BLUE}; border-color:{BLUE}; }}
    [data-testid="stDataFrame"] {{ border:1px solid {BORDER}; border-radius:12px; overflow:hidden; }}
    [data-testid="stAlert"] {{ border-radius:12px; }}
    footer {{ visibility:hidden; }}
    </style>
    """,
    unsafe_allow_html=True,
)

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
st.sidebar.markdown(
    """
    <div class="brand-lockup">
      <div class="brand-mark">☾</div>
      <div><div class="brand-name">ZIPTTO</div><div class="brand-sub">NIGHT OWL · BUSINESS INTELLIGENCE</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.markdown("<div class='section-kicker'>WORKSPACE</div>", unsafe_allow_html=True)
pages = [
    "Executive overview",
    "Unit economics",
    "Experiment analysis",
    "Data quality",
    "12 business questions",
]
page = st.sidebar.radio("Navigate", pages, label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.markdown("<div class='section-kicker'>REPORT FILTERS</div>", unsafe_allow_html=True)
cities = ["All cities"] + sorted(launch["city"].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("City", cities, index=0)
if selected_city != "All cities":
    launch = launch.loc[launch["city"].eq(selected_city)]
st.sidebar.markdown("<br>", unsafe_allow_html=True)
st.sidebar.caption("TIME WINDOW")
st.sidebar.markdown("**Night:** 00:00–03:59 IST  \n**Day:** 04:00–23:59 IST")
st.sidebar.caption("**Launch cohort:** 28 Sep 2026 onward")
st.sidebar.divider()
st.sidebar.markdown(
    "<div style='color:#AAB9CF;font-size:.72rem;line-height:1.6'>Data workspace<br><span class='status-dot'></span>Cleaned delivered orders loaded</div>",
    unsafe_allow_html=True,
)

night = launch.loc[launch["is_night"]]
day = launch.loc[~launch["is_night"]]
money = lambda x: f"₹{x:,.2f}"
night_share = (len(night) / len(launch) * 100) if len(launch) else 0
night_margin = night["contribution_margin"].mean() if len(night) else 0
day_margin = day["contribution_margin"].mean() if len(day) else 0

# Consistent Plotly styling
def polish(fig, height=340):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=12, r=12, t=28, b=12),
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family="DM Sans, sans-serif", color="#65748B", size=11),
        title_font=dict(family="Manrope, sans-serif", color=INK, size=15),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor=NAVY, font=dict(color="white", family="DM Sans")),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=BORDER)
    fig.update_yaxes(gridcolor="#EDF1F6", zerolinecolor="#CBD5E1")
    return fig


def metric_card(label, value, icon, foot, accent=BLUE):
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-top"><div class="metric-label">{label}</div>
            <div class="metric-icon" style="background:{accent}14;color:{accent}">{icon}</div>
          </div>
          <div class="metric-value">{value}</div>
          <div class="metric-foot">{foot}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_row():
    cols = st.columns(4, gap="medium")
    values = [
        ("Delivered orders", f"{len(launch):,}", "▦", "Cleaned orders since launch", BLUE),
        ("Night order share", f"{night_share:.2f}%", "☾", "Orders placed 00:00–03:59 IST", AMBER),
        ("Night contribution / order", money(night_margin) if len(night) else "—", "↘", "Average contribution after variable costs", RED if night_margin < 0 else TEAL),
        ("Day contribution / order", money(day_margin) if len(day) else "—", "↗", "Average contribution after variable costs", TEAL if day_margin >= 0 else RED),
    ]
    for col, args in zip(cols, values):
        with col:
            metric_card(*args)


def page_header(kicker, title, description):
    st.markdown(
        f"<div class='page-intro'><div class='eyebrow'>{kicker}</div><h1>{title}</h1><p>{description}</p></div>",
        unsafe_allow_html=True,
    )

# -----------------------------------------------------------------------------
# Executive overview
# -----------------------------------------------------------------------------
if page == "Executive overview":
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-kicker">India AI Open · Round 2 · Data analyst build</div>
          <div class="hero-title">Are late-night orders making or losing money?</div>
          <p class="hero-copy">A decision-ready view of Zippto's midnight-to-4 AM grocery economics.</p>
          <span class="hero-pill">● LIVE ANALYTICS &nbsp; · &nbsp; {selected_city.upper()} VIEW</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    metric_row()
    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.markdown("<div class='section-kicker'>DEMAND MIX</div>", unsafe_allow_html=True)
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
        st.markdown("<div class='section-kicker'>PROFITABILITY</div>", unsafe_allow_html=True)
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

    st.markdown("<div class='section-kicker'>CITY PERFORMANCE</div>", unsafe_allow_html=True)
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
    st.markdown("<div class='section-kicker'>NIGHT VS DAY</div>", unsafe_allow_html=True)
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
        st.markdown("<div class='section-kicker'>CITY CONTRIBUTION</div>", unsafe_allow_html=True)
        st.subheader("Night margin by city")
        mc = night.groupby("city", as_index=False).agg(
            Contribution=("contribution_margin", "mean"), Orders=("order_id", "count"),
            Store_cost=("night_store_cost_per_order", "mean"))
        fig = px.bar(mc.sort_values("Contribution"), x="Contribution", y="city", orientation="h",
                     color="Contribution", color_continuous_scale=[RED, AMBER, TEAL],
                     hover_data=["Orders", "Store_cost"], text_auto=".2f")
        fig.add_vline(x=0, line_dash="dot", line_color="#64748B")
        fig.update_layout(coloraxis_showscale=False, xaxis_title="₹ contribution / order", yaxis_title="", height=340)
        st.plotly_chart(polish(fig, 350), use_container_width=True)
    with right:
        st.markdown("<div class='section-kicker'>COST STRUCTURE</div>", unsafe_allow_html=True)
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
    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown("<div class='section-kicker'>EXPERIMENT COHORTS</div>", unsafe_allow_html=True)
        st.subheader("Assignment and order outcomes")
        st.dataframe(con_groups, hide_index=True, use_container_width=True,
                     column_config={"Orders_per_user": st.column_config.NumberColumn(format="%.4f")})
    with right:
        st.markdown("<div class='section-kicker'>DEMAND RESPONSE</div>", unsafe_allow_html=True)
        st.subheader("Night orders per assigned user")
        fig = px.bar(con_groups, x="experiment_group", y="Orders_per_user", color="experiment_group",
                     text_auto=".4f", color_discrete_sequence=[BLUE, "#A8B6CC"])
        fig.update_traces(marker_line_width=0, textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Orders per user")
        st.plotly_chart(polish(fig, 330), use_container_width=True)
    st.warning("A demand lift does not prove a profit lift. Compare incremental contribution margin and delivery-fee subsidy before scaling free delivery.")
    st.caption("The detailed statistical readout, including the significance test and confidence interval where available, is documented in the answer report.")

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
    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("<div class='section-kicker'>TRANSFORMATION POLICY</div>", unsafe_allow_html=True)
        st.subheader("Cleaning rules applied")
        for rule in quality["cleaning_policy"]:
            st.markdown(f"- {rule}")
    with right:
        st.markdown("<div class='section-kicker'>REPRODUCIBILITY</div>", unsafe_allow_html=True)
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
    st.markdown("<div class='insight'><strong>Scope:</strong> Cleaned, delivered orders in the post-launch cohort. Use the city filter in the sidebar to inspect a specific market.</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(
        answers, hide_index=True, use_container_width=True,
        column_config={
            "question": st.column_config.NumberColumn("#", format="%d", width="small"),
            "answer": st.column_config.TextColumn("Answer", width="large"),
            "method": st.column_config.TextColumn("Calculation / definition", width="large"),
        },
    )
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
