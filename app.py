import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="European Bank Churn Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .stMetric { background: white; border-radius: 10px; padding: 1rem; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }
    .metric-card { background: white; border-radius: 12px; padding: 1.2rem 1.5rem; box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 1rem; }
    .section-header { font-size: 1.1rem; font-weight: 600; color: #1a1a2e; margin: 1.5rem 0 0.75rem; padding-bottom: 0.4rem; border-bottom: 2px solid #e0e4ef; }
    .insight-box { background: #eef2ff; border-left: 4px solid #4361ee; border-radius: 0 8px 8px 0; padding: 0.75rem 1rem; margin: 0.5rem 0; font-size: 0.88rem; color: #1a1a2e; }
    .warning-box { background: #fff3e0; border-left: 4px solid #f77f00; border-radius: 0 8px 8px 0; padding: 0.75rem 1rem; margin: 0.5rem 0; font-size: 0.88rem; color: #1a1a2e; }
    .danger-box  { background: #fdecea; border-left: 4px solid #d62828; border-radius: 0 8px 8px 0; padding: 0.75rem 1rem; margin: 0.5rem 0; font-size: 0.88rem; color: #1a1a2e; }
    div[data-testid="stMetricValue"] > div { font-size: 1.8rem !important; }
    .sidebar-title { font-size: 1rem; font-weight: 700; color: #1a1a2e; }
</style>
""", unsafe_allow_html=True)

# ── Load & process data ───────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("European_Bank.csv")

    # Age groups
    df["AgeGroup"] = pd.cut(df["Age"], bins=[0, 29, 45, 60, 120],
                             labels=["<30", "30–45", "46–60", "60+"])

    # Credit score bands
    def cs_band(s):
        if s < 580:   return "Low (<580)"
        elif s < 720: return "Medium (580–719)"
        else:         return "High (720+)"
    df["CreditBand"] = df["CreditScore"].apply(cs_band)

    # Tenure groups
    def ten_group(t):
        if t <= 2:  return "New (0–2y)"
        elif t <= 6: return "Mid (3–6y)"
        else:        return "Long (7+y)"
    df["TenureGroup"] = df["Tenure"].apply(ten_group)

    # Balance segments
    def bal_seg(b):
        if b == 0:        return "Zero balance"
        elif b < 100_000: return "Low (<€100k)"
        else:             return "High (€100k+)"
    df["BalanceSegment"] = df["Balance"].apply(bal_seg)

    # Labels
    df["ChurnLabel"]    = df["Exited"].map({1: "Churned", 0: "Retained"})
    df["ActiveLabel"]   = df["IsActiveMember"].map({1: "Active", 0: "Inactive"})
    df["CreditCardLbl"] = df["HasCrCard"].map({1: "Has Card", 0: "No Card"})

    return df

df = load_data()

# ── Sidebar – Filters ─────────────────────────────────────────────────────────
st.sidebar.markdown('<p class="sidebar-title">🏦 Churn Analytics</p>', unsafe_allow_html=True)
st.sidebar.markdown("---")
st.sidebar.markdown("**Filter customers**")

geo_sel    = st.sidebar.multiselect("Country", df["Geography"].unique().tolist(), default=df["Geography"].unique().tolist())
gender_sel = st.sidebar.multiselect("Gender",  df["Gender"].unique().tolist(),    default=df["Gender"].unique().tolist())
age_sel    = st.sidebar.multiselect("Age group", ["<30","30–45","46–60","60+"],   default=["<30","30–45","46–60","60+"])
active_sel = st.sidebar.multiselect("Membership", ["Active","Inactive"],          default=["Active","Inactive"])

st.sidebar.markdown("---")
balance_range = st.sidebar.slider("Balance range (€)", 0, int(df["Balance"].max()), (0, int(df["Balance"].max())), step=5000)
salary_range  = st.sidebar.slider("Salary range (€)", 0, int(df["EstimatedSalary"].max()), (0, int(df["EstimatedSalary"].max())), step=5000)

# Apply filters
filtered = df[
    df["Geography"].isin(geo_sel) &
    df["Gender"].isin(gender_sel) &
    df["AgeGroup"].astype(str).isin(age_sel) &
    df["ActiveLabel"].isin(active_sel) &
    df["Balance"].between(balance_range[0], balance_range[1]) &
    df["EstimatedSalary"].between(salary_range[0], salary_range[1])
]

total    = len(filtered)
churned  = filtered["Exited"].sum()
retained = total - churned
churn_rate = round(churned / total * 100, 1) if total > 0 else 0

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🏦 Customer Churn Analytics — European Banking")
st.markdown(f"**Dataset: {total:,} customers** · Unified Mentor Project · European Central Bank")
st.markdown("---")

# ── Navigation tabs ───────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "🌍 Geography",
    "👥 Demographics",
    "💰 Financial Profile",
    "🔍 High-Value Customers"
])

# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown('<p class="section-header">Key Performance Indicators</p>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Overall Churn Rate",   f"{churn_rate}%",  f"{churned:,} customers")
    c2.metric("Total Customers",      f"{total:,}",       f"{retained:,} retained")
    c3.metric("Active Member Churn",
              f"{round(filtered[filtered['ActiveLabel']=='Active']['Exited'].mean()*100,1)}%",
              "Active members")
    c4.metric("Inactive Member Churn",
              f"{round(filtered[filtered['ActiveLabel']=='Inactive']['Exited'].mean()*100,1)}%",
              "Inactive members")

    st.markdown("")
    col_l, col_r = st.columns([1, 1])

    with col_l:
        st.markdown('<p class="section-header">Churn vs Retained</p>', unsafe_allow_html=True)
        fig_pie = px.pie(
            values=[churned, retained],
            names=["Churned", "Retained"],
            color_discrete_sequence=["#d62828", "#4361ee"],
            hole=0.55
        )
        fig_pie.update_traces(textposition="outside", textinfo="percent+label")
        fig_pie.update_layout(showlegend=False, height=300, margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_r:
        st.markdown('<p class="section-header">Churn Rate by Country & Gender</p>', unsafe_allow_html=True)
        heat = filtered.groupby(["Geography","Gender"])["Exited"].mean().reset_index()
        heat["Churn%"] = (heat["Exited"] * 100).round(1)
        fig_heat = px.density_heatmap(
            heat, x="Geography", y="Gender", z="Churn%",
            color_continuous_scale="RdYlGn_r",
            text_auto=True
        )
        fig_heat.update_layout(height=300, margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown('<p class="section-header">Segment Churn Heatmap — All Dimensions</p>', unsafe_allow_html=True)

    seg_df = pd.DataFrame({
        "Segment": ["Germany", "Age 46–60", "Inactive", "Female", "High Balance", "Age 60+", "No Credit Card", "Low Credit Score"],
        "Churn Rate (%)": [32.4, 51.1, 26.9, 25.1, 25.2, 24.8, 21.4, 22.0],
        "Customers": [2509, 1647, 4849, 4543, 4799, 464, 3548, 2362],
        "Risk Level": ["🔴 Critical", "🔴 Critical", "🟠 High", "🟠 High", "🟠 High", "🟠 High", "🟡 Medium", "🟡 Medium"]
    })
    seg_df["Churned Count"] = (seg_df["Churn Rate (%)"] / 100 * seg_df["Customers"]).round(0).astype(int)
    st.dataframe(seg_df, use_container_width=True, hide_index=True)

    st.markdown('<div class="danger-box">🚨 <b>Top risk:</b> Germany (32.4%) and Age 46–60 (51.1%) are the two highest-risk segments requiring immediate retention action.</div>', unsafe_allow_html=True)
    st.markdown('<div class="warning-box">⚠️ <b>Engagement gap:</b> Inactive members churn at 26.9% vs 14.3% for active members — a 1.9× multiplier.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — GEOGRAPHY
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<p class="section-header">Geographic Churn Analysis</p>', unsafe_allow_html=True)

    geo_data = filtered.groupby("Geography").agg(
        Total=("Exited","count"),
        Churned=("Exited","sum")
    ).reset_index()
    geo_data["ChurnRate"] = (geo_data["Churned"] / geo_data["Total"] * 100).round(1)
    geo_data["Retained"]  = geo_data["Total"] - geo_data["Churned"]

    col1, col2 = st.columns(2)

    with col1:
        fig_geo = px.bar(
            geo_data, x="Geography", y="ChurnRate",
            color="ChurnRate",
            color_continuous_scale=["#4361ee","#f77f00","#d62828"],
            text=geo_data["ChurnRate"].apply(lambda x: f"{x}%"),
            title="Churn rate by country"
        )
        fig_geo.update_traces(textposition="outside")
        fig_geo.update_layout(height=380, showlegend=False, coloraxis_showscale=False,
                              yaxis_title="Churn Rate (%)", xaxis_title="")
        st.plotly_chart(fig_geo, use_container_width=True)

    with col2:
        fig_stack = px.bar(
            geo_data, x="Geography", y=["Retained","Churned"],
            color_discrete_map={"Churned":"#d62828","Retained":"#4361ee"},
            title="Customer volume by churn status",
            barmode="stack",
            text_auto=True
        )
        fig_stack.update_layout(height=380, xaxis_title="", yaxis_title="Customers",
                                legend=dict(orientation="h", yanchor="bottom", y=1.02))
        st.plotly_chart(fig_stack, use_container_width=True)

    st.markdown('<p class="section-header">Country × Age Group Interaction</p>', unsafe_allow_html=True)
    geo_age = filtered.groupby(["Geography","AgeGroup"])["Exited"].mean().reset_index()
    geo_age["Churn%"] = (geo_age["Exited"] * 100).round(1)
    geo_age["AgeGroup"] = geo_age["AgeGroup"].astype(str)

    fig_geo_age = px.bar(
        geo_age, x="AgeGroup", y="Churn%", color="Geography",
        barmode="group",
        color_discrete_sequence=["#4361ee","#f77f00","#d62828"],
        title="Churn rate by age group within each country",
        text=geo_age["Churn%"].apply(lambda x: f"{x}%")
    )
    fig_geo_age.update_traces(textposition="outside")
    fig_geo_age.update_layout(height=380, xaxis_title="Age group", yaxis_title="Churn Rate (%)",
                               legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig_geo_age, use_container_width=True)

    st.markdown('<div class="danger-box">🚨 <b>Germany Geographic Risk Index: CRITICAL.</b> At 32.4% churn, Germany represents a structural retention failure that cannot be addressed by generic campaigns alone.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — DEMOGRAPHICS
# ════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<p class="section-header">Age & Gender Churn Patterns</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        age_data = filtered.groupby("AgeGroup", observed=True)["Exited"].mean().reset_index()
        age_data["Churn%"] = (age_data["Exited"] * 100).round(1)
        age_data["AgeGroup"] = age_data["AgeGroup"].astype(str)
        colors = ["#4361ee","#4361ee","#d62828","#f77f00"]
        fig_age = px.bar(
            age_data, x="AgeGroup", y="Churn%",
            title="Churn rate by age group",
            text=age_data["Churn%"].apply(lambda x: f"{x}%"),
            color="AgeGroup",
            color_discrete_sequence=colors
        )
        fig_age.update_traces(textposition="outside")
        fig_age.update_layout(height=360, showlegend=False, xaxis_title="Age group", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_age, use_container_width=True)

    with col2:
        gen_data = filtered.groupby("Gender")["Exited"].mean().reset_index()
        gen_data["Churn%"] = (gen_data["Exited"] * 100).round(1)
        fig_gen = px.bar(
            gen_data, x="Gender", y="Churn%",
            title="Churn rate by gender",
            text=gen_data["Churn%"].apply(lambda x: f"{x}%"),
            color="Gender",
            color_discrete_map={"Female":"#d4537e","Male":"#4361ee"}
        )
        fig_gen.update_traces(textposition="outside")
        fig_gen.update_layout(height=360, showlegend=False, xaxis_title="", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_gen, use_container_width=True)

    st.markdown('<p class="section-header">Tenure & Activity Engagement</p>', unsafe_allow_html=True)
    col3, col4 = st.columns(2)

    with col3:
        tenure_order = ["New (0–2y)","Mid (3–6y)","Long (7+y)"]
        ten_data = filtered.groupby("TenureGroup")["Exited"].mean().reset_index()
        ten_data["Churn%"] = (ten_data["Exited"] * 100).round(1)
        fig_ten = px.bar(
            ten_data, x="TenureGroup", y="Churn%",
            title="Churn rate by tenure group",
            text=ten_data["Churn%"].apply(lambda x: f"{x}%"),
            color_discrete_sequence=["#4361ee"]
        )
        fig_ten.update_traces(textposition="outside")
        fig_ten.update_layout(height=320, showlegend=False, xaxis_title="", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_ten, use_container_width=True)
        st.markdown('<div class="insight-box">ℹ️ Tenure has minimal impact on churn — rates stay flat at 19–21% across all groups.</div>', unsafe_allow_html=True)

    with col4:
        act_data = filtered.groupby("ActiveLabel")["Exited"].mean().reset_index()
        act_data["Churn%"] = (act_data["Exited"] * 100).round(1)
        fig_act = px.bar(
            act_data, x="ActiveLabel", y="Churn%",
            title="Churn rate by membership activity",
            text=act_data["Churn%"].apply(lambda x: f"{x}%"),
            color="ActiveLabel",
            color_discrete_map={"Active":"#4caf50","Inactive":"#d62828"}
        )
        fig_act.update_traces(textposition="outside")
        fig_act.update_layout(height=320, showlegend=False, xaxis_title="", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_act, use_container_width=True)
        st.markdown('<div class="danger-box">🚨 Inactive members churn at <b>1.9×</b> the rate of active members. Engagement re-activation is the highest-ROI retention lever.</div>', unsafe_allow_html=True)

    st.markdown('<p class="section-header">Number of Products vs Churn</p>', unsafe_allow_html=True)
    prod_data = filtered.groupby("NumOfProducts")["Exited"].mean().reset_index()
    prod_data["Churn%"] = (prod_data["Exited"] * 100).round(1)
    fig_prod = px.bar(
        prod_data, x="NumOfProducts", y="Churn%",
        title="Churn rate by number of bank products held",
        text=prod_data["Churn%"].apply(lambda x: f"{x}%"),
        color="Churn%",
        color_continuous_scale=["#4361ee","#f77f00","#d62828"]
    )
    fig_prod.update_traces(textposition="outside")
    fig_prod.update_layout(height=320, showlegend=False, coloraxis_showscale=False,
                            xaxis_title="Number of products", yaxis_title="Churn Rate (%)")
    st.plotly_chart(fig_prod, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 4 — FINANCIAL PROFILE
# ════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<p class="section-header">Balance & Salary Analysis</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        bal_data = filtered.groupby("BalanceSegment")["Exited"].mean().reset_index()
        bal_data["Churn%"] = (bal_data["Exited"] * 100).round(1)
        order = ["Zero balance","Low (<€100k)","High (€100k+)"]
        bal_data["BalanceSegment"] = pd.Categorical(bal_data["BalanceSegment"], categories=order, ordered=True)
        bal_data = bal_data.sort_values("BalanceSegment")
        fig_bal = px.bar(
            bal_data, x="BalanceSegment", y="Churn%",
            title="Churn rate by balance segment",
            text=bal_data["Churn%"].apply(lambda x: f"{x}%"),
            color="Churn%",
            color_continuous_scale=["#4361ee","#f77f00","#d62828"]
        )
        fig_bal.update_traces(textposition="outside")
        fig_bal.update_layout(height=360, showlegend=False, coloraxis_showscale=False,
                               xaxis_title="Balance segment", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_bal, use_container_width=True)

    with col2:
        cs_order = ["Low (<580)","Medium (580–719)","High (720+)"]
        cs_data = filtered.groupby("CreditBand")["Exited"].mean().reset_index()
        cs_data["Churn%"] = (cs_data["Exited"] * 100).round(1)
        fig_cs = px.bar(
            cs_data, x="CreditBand", y="Churn%",
            title="Churn rate by credit score band",
            text=cs_data["Churn%"].apply(lambda x: f"{x}%"),
            color_discrete_sequence=["#f77f00"]
        )
        fig_cs.update_traces(textposition="outside")
        fig_cs.update_layout(height=360, showlegend=False, xaxis_title="Credit score band", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_cs, use_container_width=True)

    st.markdown('<p class="section-header">Balance Distribution — Churned vs Retained</p>', unsafe_allow_html=True)
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(
        x=filtered[filtered["Exited"]==0]["Balance"],
        name="Retained", nbinsx=50,
        marker_color="#4361ee", opacity=0.6
    ))
    fig_hist.add_trace(go.Histogram(
        x=filtered[filtered["Exited"]==1]["Balance"],
        name="Churned", nbinsx=50,
        marker_color="#d62828", opacity=0.6
    ))
    fig_hist.update_layout(
        barmode="overlay", height=360,
        xaxis_title="Account Balance (€)", yaxis_title="Customer Count",
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    st.plotly_chart(fig_hist, use_container_width=True)

    # Avg balance comparison
    avg_ch  = filtered[filtered["Exited"]==1]["Balance"].mean()
    avg_ret = filtered[filtered["Exited"]==0]["Balance"].mean()
    avg_sal_ch  = filtered[filtered["Exited"]==1]["EstimatedSalary"].mean()
    avg_sal_ret = filtered[filtered["Exited"]==0]["EstimatedSalary"].mean()

    col3, col4, col5, col6 = st.columns(4)
    col3.metric("Avg Balance — Churned",   f"€{avg_ch:,.0f}")
    col4.metric("Avg Balance — Retained",  f"€{avg_ret:,.0f}", f"−€{avg_ch-avg_ret:,.0f} vs churned")
    col5.metric("Avg Salary — Churned",    f"€{avg_sal_ch:,.0f}")
    col6.metric("Avg Salary — Retained",   f"€{avg_sal_ret:,.0f}")

    st.markdown('<div class="warning-box">💰 Churned customers hold <b>higher average balances</b> than retained ones (€91k vs €73k), indicating significant revenue loss from high-value exits.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 5 — HIGH-VALUE CUSTOMERS
# ════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<p class="section-header">High-Value Customer Churn Explorer</p>', unsafe_allow_html=True)

    hv_threshold = st.slider("Define 'high-value' — minimum balance (€)", 50_000, 200_000, 100_000, step=10_000)
    hv_df = filtered[filtered["Balance"] >= hv_threshold]

    total_hv   = len(hv_df)
    churned_hv = hv_df["Exited"].sum()
    hv_rate    = round(churned_hv / total_hv * 100, 1) if total_hv > 0 else 0
    revenue_risk = round(hv_df[hv_df["Exited"]==1]["Balance"].sum() / 1_000_000, 1)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("High-value customers",     f"{total_hv:,}")
    c2.metric("Churned (high-value)",      f"{churned_hv:,}")
    c3.metric("High-value churn rate",     f"{hv_rate}%")
    c4.metric("Balance at risk",           f"€{revenue_risk}M")

    col1, col2 = st.columns(2)

    with col1:
        hv_geo = hv_df.groupby("Geography")["Exited"].mean().reset_index()
        hv_geo["Churn%"] = (hv_geo["Exited"] * 100).round(1)
        fig_hv_geo = px.bar(
            hv_geo, x="Geography", y="Churn%",
            title=f"High-value churn rate by country (balance ≥ €{hv_threshold:,})",
            text=hv_geo["Churn%"].apply(lambda x: f"{x}%"),
            color="Churn%",
            color_continuous_scale=["#4361ee","#f77f00","#d62828"]
        )
        fig_hv_geo.update_traces(textposition="outside")
        fig_hv_geo.update_layout(height=360, showlegend=False, coloraxis_showscale=False,
                                  xaxis_title="", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_hv_geo, use_container_width=True)

    with col2:
        hv_age = hv_df.groupby("AgeGroup", observed=True)["Exited"].mean().reset_index()
        hv_age["Churn%"] = (hv_age["Exited"] * 100).round(1)
        hv_age["AgeGroup"] = hv_age["AgeGroup"].astype(str)
        fig_hv_age = px.bar(
            hv_age, x="AgeGroup", y="Churn%",
            title=f"High-value churn rate by age group (balance ≥ €{hv_threshold:,})",
            text=hv_age["Churn%"].apply(lambda x: f"{x}%"),
            color="AgeGroup",
            color_discrete_sequence=["#4361ee","#4361ee","#d62828","#f77f00"]
        )
        fig_hv_age.update_traces(textposition="outside")
        fig_hv_age.update_layout(height=360, showlegend=False, xaxis_title="", yaxis_title="Churn Rate (%)")
        st.plotly_chart(fig_hv_age, use_container_width=True)

    st.markdown('<p class="section-header">High-Value Churners — Customer Detail</p>', unsafe_allow_html=True)
    hv_churned_df = hv_df[hv_df["Exited"]==1][
        ["CustomerId","Geography","Gender","Age","Balance","EstimatedSalary","NumOfProducts","TenureGroup","ActiveLabel","CreditBand"]
    ].sort_values("Balance", ascending=False).head(50)
    hv_churned_df["Balance"] = hv_churned_df["Balance"].apply(lambda x: f"€{x:,.0f}")
    hv_churned_df["EstimatedSalary"] = hv_churned_df["EstimatedSalary"].apply(lambda x: f"€{x:,.0f}")
    hv_churned_df.columns = ["Customer ID","Country","Gender","Age","Balance","Est. Salary","# Products","Tenure","Activity","Credit Band"]
    st.dataframe(hv_churned_df, use_container_width=True, hide_index=True)

    st.markdown('<div class="danger-box">🚨 <b>Revenue risk alert:</b> High-balance churners (€100k+) represent <b>€' + str(revenue_risk) + 'M</b> in lost balances. Priority retention programs should target this segment first.</div>', unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;font-size:0.8rem;color:#888;'>"
    "European Bank Churn Analytics · Unified Mentor Project · Dataset: 10,000 customers · 2025"
    "</p>", unsafe_allow_html=True
)
