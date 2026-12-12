from __future__ import annotations
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Kale Business Performance Dashboard", page_icon="K", layout="wide", initial_sidebar_state="expanded")
ROOT = Path(__file__).resolve().parent
DATA, MOCK = ROOT / "data", ROOT / "data" / "mock"
POWERBI, REFERENCE, FORECAST = DATA / "powerbi", DATA / "reference", DATA / "forecast"
CHANNELS = {"bkk_credit": "Bangkok", "rb_credit": "Ratchaburi", "nkp_credit": "Nakhon Pathom"}
EVENTS = {"chinese_new_year":"Chinese New Year", "new_year":"New Year", "songkran":"Songkran", "vegetarian_festival":"Vegetarian Festival", "vegetarian_start":"Vegetarian Festival Begins", "long_weekend":"Long Weekend", "moon_festival":"Mid-Autumn Festival", "qingming":"Qingming Festival", "sart_chin":"Sart Chin"}
PALETTE = {"Bangkok":"#C96845", "Ratchaburi":"#287D68", "Nakhon Pathom":"#D2A64A"}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&display=swap');
:root { --ink:#edf4f1; --muted:#afbfba; --green:#20a879; --line:#2b3a40; --paper:#0b1117; }
html, body, [class*="css"] { font-family:'IBM Plex Sans Thai',sans-serif; }
.stApp, [data-testid="stAppViewContainer"] { background:var(--paper) !important; color:var(--ink) !important; }
.stAppHeader, [data-testid="stHeader"], [data-testid="stToolbar"] { background:var(--paper) !important; color:var(--ink) !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label, [data-testid="stSidebar"] [data-testid="stWidgetLabel"] { color:var(--ink) !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div, [data-testid="stSidebar"] [data-baseweb="input"] > div { background:#151e27 !important; border-color:#35464d !important; color:var(--ink) !important; }
[data-testid="stSidebar"] [data-baseweb="select"] *, [data-testid="stSidebar"] [data-baseweb="input"] * { color:var(--ink) !important; }
.block-container { max-width:1440px; padding-top:5.5rem !important; padding-bottom:3rem; }
[data-testid="stSidebar"] { background:#101820; border-right:1px solid var(--line); }
[data-testid="stSidebar"] * { color:var(--ink); }
[data-testid="stMetric"] { background:#151e27; border:1px solid var(--line); border-radius:16px; padding:18px 20px; box-shadow:0 3px 14px #18352d0a; }
[data-testid="stMetricLabel"] { display:block !important; width:100%; min-width:0; color:#b9c8c3; font-weight:500; white-space:normal !important; overflow:visible !important; text-overflow:clip !important; overflow-wrap:anywhere; word-break:normal; line-height:1.35; min-height:2.7em; align-items:flex-start; }
[data-testid="stMetricLabel"] *, [data-testid="stMetricLabel"] p { white-space:normal !important; overflow:visible !important; text-overflow:clip !important; overflow-wrap:anywhere; }
[data-testid="stMetricValue"] { color:var(--ink) !important; font-weight:700; font-size:1.65rem; white-space:normal !important; overflow-wrap:anywhere; word-break:break-word; line-height:1.25; }
[data-testid="stAlert"] { border-radius:14px; background:#18262c; }
hr { border-color:var(--line); }
h1,h2,h3 { color:#edf4f1 !important; letter-spacing:-.02em; }
[data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] p { color:#c0cec9; }
[data-testid="stAlert"] p, [data-testid="stAlert"] li { color:#e4efea !important; }
.hero { background:linear-gradient(115deg,#102b2a,#14644f); color:white; border-radius:22px; padding:28px 32px; margin-bottom:20px; }
.hero h1 { color:white !important; font-size:2rem; margin:0 0 4px; }
.hero p { color:#d8e7e2; margin:0; }
.insight { background:#162721; border:1px solid #294c3c; border-left:5px solid #20a879; border-radius:14px; padding:16px 20px; margin:12px 0 20px; color:#e5f0eb; line-height:1.75; }
.insight b { color:#8de0ba; }
[data-testid="stExpander"] { background:#121c23; border:1px solid #2b3a40; border-radius:14px; }
[data-testid="stDataFrame"] [role="columnheader"], [data-testid="stDataFrame"] [role="gridcell"] { white-space:normal !important; overflow-wrap:anywhere; }
.small-note { color:var(--muted); font-size:.88rem; }

/* Text-only navigation tabs; no radio indicators */
[data-testid="stSegmentedControl"] { width:100%; border-bottom:1px solid #35464d; border-radius:0 !important; background:transparent !important; margin:0 0 1.5rem; }
[data-testid="stSegmentedControl"] [role="radiogroup"] { display:flex !important; flex-wrap:nowrap; gap:30px; background:transparent !important; }
[data-testid="stSegmentedControl"] button { color:#c3cccf !important; background:transparent !important; border:0 !important; border-bottom:3px solid transparent !important; border-radius:0 !important; box-shadow:none !important; padding:13px 0 11px !important; white-space:nowrap; }
[data-testid="stSegmentedControl"] button:hover { color:#f3f5f6 !important; background:transparent !important; border-bottom-color:#687a80 !important; }
[data-testid="stSegmentedControl"] button[aria-pressed="true"] { color:#f3f5f6 !important; font-weight:600; border-bottom-color:#e34b5b !important; }
@media (max-width: 900px) { [data-testid="stSegmentedControl"] [role="radiogroup"] { gap:16px; overflow-x:auto; } }

</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading data for analysis…")
def load_data():
    sales_path = MOCK / "sales_rows_mock.csv"
    if not sales_path.exists(): raise FileNotFoundError("Sales data was not found. Please check the files in data/mock.")
    sales = pd.read_csv(sales_path, parse_dates=["date"], low_memory=False)
    ok = (~sales["is_daily_cash_row"].fillna(False).astype(bool) & ~sales["has_oh_prik"].fillna(False).astype(bool) & sales["in_farm_window"].fillna(False).astype(bool) & (pd.to_numeric(sales["qty_kale"],errors="coerce")>0) & (pd.to_numeric(sales["price"],errors="coerce")>0) & (sales["buy_price_source"].fillna("none")!="none"))
    sales=sales.loc[ok].copy(); sales["year"]=sales.date.dt.year; sales["month"]=sales.date.dt.to_period("M").dt.to_timestamp()
    read=lambda p: pd.read_csv(p)
    return sales, read(POWERBI/"customer_margin.csv"), read(POWERBI/"order_size_margin.csv"), read(POWERBI/"channel_margin.csv"), read(REFERENCE/"event_effect_summary.csv"), read(REFERENCE/"event_profile.csv"), read(REFERENCE/"season_summary.csv"), read(REFERENCE/"weather_kanchanaburi.csv"), read(FORECAST/"forecast_results.csv"), read(POWERBI/"newsvendor_scenarios.csv")

try:
    sales, customers, order_size, channel, event_effect, event_profile, season, weather, forecast, scenarios = load_data()
except Exception as e:
    st.error(f"Unable to load data: {e}"); st.info("Please check that the required files are available in data/mock, data/powerbi, data/reference, and data/forecast."); st.stop()

page_options=["Executive Summary","Channel Performance","Customer Performance","Margin Improvement","Seasonality & Events"]
page=st.segmented_control("Select report section",page_options,selection_mode="single",default=page_options[0],required=True,label_visibility="collapsed",key="page_tabs",width="stretch",wrap=False)
with st.sidebar:
    st.markdown("## Kale Business Insights")
    st.caption("Business performance and planning")
    years=sorted(sales.year.dropna().astype(int).unique().tolist())
    if page in ["Executive Summary","Channel Performance"]:
        year_range=st.select_slider("Year range",options=years,value=(years[0],years[-1]),help="Select the first and last calendar years to include.")

    else:
        year_range=(years[0],years[-1])


filtered=sales[sales.year.between(year_range[0],year_range[1])].copy()
if filtered.empty: st.warning("Select a year range to continue."); st.stop()
bags=filtered.qty_kale.sum(); revenue=filtered.total.sum(); margin=filtered.margin.sum(); mpb=margin/bags if bags else 0

def kpis(df):
    bags=df.qty_kale.sum(); records=len(df); revenue=df.total.sum(); margin=df.margin.sum()
    margin_rate=(margin/revenue*100) if revenue else 0
    loss_rate=(df.margin.lt(0).mean()*100) if records else 0
    a,b,c,d=st.columns(4)
    a.metric("Credit Volume · Selected Period",f"{bags/1e6:,.2f}M bags",help=f"Total: {bags:,.0f} bags")
    b.metric("Credit Transactions · Selected Period",f"{records:,.0f}")
    c.metric("Gross Margin Rate",f"{margin_rate:.1f}%",help="Gross margin as a share of credit sales revenue.")
    d.metric("Loss-Making Transactions",f"{loss_rate:.1f}%",help="Share of analyzed credit transactions with negative gross margin.")

def annual_summary(df):
    annual=df.groupby("year",as_index=False).agg(bags=("qty_kale","sum"),transactions=("margin","size"),revenue=("total","sum"),margin=("margin","sum"),loss_rows=("margin",lambda v:(v<0).sum()))
    annual["gross_margin_rate"]=annual.margin/annual.revenue*100
    annual["loss_rate"]=annual.loss_rows/annual.transactions*100
    out=annual[["year","bags","transactions","gross_margin_rate","loss_rate"]].rename(columns={"year":"Year","bags":"Credit Volume (bags)","transactions":"Credit Transactions","gross_margin_rate":"Gross Margin Rate (%)","loss_rate":"Loss-Making Transactions (%)"})
    st.dataframe(out.style.format({"Credit Volume (bags)":"{:,.0f}","Credit Transactions":"{:,.0f}","Gross Margin Rate (%)":"{:.1f}%","Loss-Making Transactions (%)":"{:.1f}%"}),hide_index=True,use_container_width=True)


def chart(fig,height=360):
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font={"family":"IBM Plex Sans Thai, sans-serif","color":"#e5efeb"},title_font_size=16,margin={"l":15,"r":15,"t":55,"b":15},legend_title_text="",hoverlabel={"bgcolor":"#202c35","font":{"color":"#f3f7f5","size":13},"bordercolor":"#52656b"})
    fig.update_layout(title_font={"color":"#f1f6f4","size":17},legend={"font":{"color":"#d9e4e0"}})
    fig.update_xaxes(showgrid=False,zeroline=False,color="#b7c5c0",title_font={"color":"#dce7e3"},tickfont={"color":"#b7c5c0"})
    fig.update_yaxes(gridcolor="#2b3940",zeroline=False,color="#b7c5c0",title_font={"color":"#dce7e3"},tickfont={"color":"#b7c5c0"})
    st.plotly_chart(fig,use_container_width=True, config={"displayModeBar":False})

st.markdown(f'<div class="hero"><h1>{page}</h1><p>Based on actual business records • Monetary values rescaled for privacy • Dates and quantities are unchanged</p></div>',unsafe_allow_html=True)
if page in ["Executive Summary","Channel Performance"]:
    st.caption("Headline KPIs are totals across the selected years. The annual tables below show calendar-year results separately.")
else:
    st.caption("Customer, seasonality, and event analyses cover the full study period (2022–2025).")

if page=="Executive Summary":
    kpis(filtered)
    ch=filtered.groupby("channel",as_index=False).agg(bags=("qty_kale","sum"),revenue=("total","sum"),margin=("margin","sum")); ch["name"]=ch.channel.map(CHANNELS); ch["share"]=ch.bags/ch.bags.sum()*100; ch["margin_share"]=ch.margin/ch.margin.sum()*100; ch["margin_rate"]=ch.margin/ch.revenue*100
    low=ch.sort_values("margin_rate").iloc[0]; high=ch.sort_values("margin_rate").iloc[-1]
    st.markdown(f'<div class="insight"><b>Management takeaway</b><br>{low["name"]} has the lowest gross margin rate ({low["margin_rate"]:.1f}%), compared with {high["name"]} ({high["margin_rate"]:.1f}%). Review pricing, delivery costs, and terms for major customers before pursuing additional volume.</div>',unsafe_allow_html=True)
    st.markdown("### Annual Credit-Sales Results")
    annual_summary(filtered)
    st.caption("Calendar-year totals. 2022 begins in April; 2025 data ends on December 11, so those years are partial.")
    monthly=filtered.groupby("month",as_index=False).agg(bags=("qty_kale","sum"),revenue=("total","sum"),margin=("margin","sum")); monthly["margin_rate"]=monthly.margin/monthly.revenue*100
    left,right=st.columns(2)
    with left: chart(px.bar(monthly,x="month",y="bags",title="Monthly Credit Volume",labels={"month":"Month","bags":"Bags"},color_discrete_sequence=["#287D68"],hover_data=[]))
    with right: chart(px.line(monthly,x="month",y="margin_rate",title="Monthly Gross Margin Rate",labels={"month":"Month","margin_rate":"Gross Margin Rate (%)"},markers=True,color_discrete_sequence=["#C96845"],hover_data=[]))
    bkk=ch[ch.name=="Bangkok"].iloc[0]; bkk["margin_rate"]=bkk.margin/bkk.revenue*100
    st.markdown(f"## Executive Readout · {year_range[0]}–{year_range[1]}")
    st.markdown("Credit-sales records with complete price and purchase-cost information show that higher sales volume does not necessarily produce a proportionate increase in gross margin. Management should review commercial terms against delivery costs and customer mix, while planning inventory around daily demand variability.")
    a,b,c=st.columns(3)
    with a:
        st.markdown("### 1. Review Pricing and Terms")
        st.write(f"Bangkok has the lowest gross margin rate in the selected period ({bkk['margin_rate']:.1f}%). It contributes {bkk['share']:.0f}% of credit volume and {bkk['margin_share']:.0f}% of gross margin. Review pricing, delivery costs, and key-customer terms before expanding volume.")
    with b:
        st.markdown("### 2. Plan for Recurring Events")
        st.write("Credit demand in the week before Chinese New Year was above its normal level in all three observed years. This recurring pattern may help inform preparation. Other events did not show the same consistency.")
    with c:
        st.markdown("### 3. Use Forecasts Cautiously")
        st.write("Linear regression achieved an 18.0% WAPE, compared with 19.1% for the previous-day baseline. The improvement is modest and was evaluated on one test year; monitor live results before using the forecast to guide purchasing.")
    st.markdown("## Forecast Performance")
    f=forecast.copy().sort_values("WAPE_pct"); best=f.iloc[0]; baseline=f[f.model.str.contains("yesterday",case=False,na=False)]
    improvement=(baseline.iloc[0].WAPE_pct-best.WAPE_pct) if len(baseline) else 0
    a,b,c=st.columns(3)
    model_name="Linear Regression" if best.model.lower().startswith("linear regression") else best.model.split("|")[0].strip()
    a.metric("Best-Performing Model",model_name,help="WAPE is total absolute forecast error divided by total observed volume.")
    b.metric("Model WAPE",f"{best.WAPE_pct:.1f}%")
    c.metric("Baseline: Previous-Day Sales",f"{baseline.iloc[0].WAPE_pct:.1f}%" if len(baseline) else "—")
    st.markdown(f'<div class="insight"><b>Interpretation:</b> The model reduces WAPE by {improvement:.1f} percentage points versus the previous-day baseline. The gain is limited, and the evaluation covers only 2025. Demand remains difficult to predict; use forecasts as planning input and monitor stockouts and leftovers rather than treating them as automatic purchase instructions.</div>',unsafe_allow_html=True)
    with st.expander("Scope and Limitations"):
        st.markdown("""
        - The analysis uses eligible credit-sales transactions only. Cash sales are excluded because the records are incomplete and do not reconcile with the profit-and-loss statement.
        - Dates and quantities are unchanged. Monetary values have been rescaled for privacy and do not represent actual baht amounts.
        - Gross margin deducts purchase cost under the stated method but excludes labor, rent, salaries, and operating expenses.
        - Forecast performance was evaluated on 2025 only. Each event has three to four observations, so event findings are indicative rather than conclusive.
        - Weather data represent one estimated location; correlation does not establish causation.
        """)

elif page=="Channel Performance":
    kpis(filtered)
    x=filtered.groupby("channel",as_index=False).agg(bags=("qty_kale","sum"),revenue=("total","sum"),margin=("margin","sum"),transactions=("margin","size"),loss_rows=("margin",lambda v:(v<0).sum()))
    x["Channel"]=x.channel.map(CHANNELS)
    x["Credit Volume Share (%)"]=x.bags/x.bags.sum()*100
    x["Gross Margin Share (%)"]=x.margin/x.margin.sum()*100
    x["Gross Margin Rate (%)"]=x.margin/x.revenue*100
    x["Loss-Making Transactions (%)"]=x.loss_rows/x.transactions*100
    left,right=st.columns(2)
    with left: chart(px.bar(x,x="Channel",y="Credit Volume Share (%)",color="Channel",color_discrete_map={"Bangkok":"#C96845","Ratchaburi":"#287D68","Nakhon Pathom":"#D2A64A"},title="Share of Credit Volume by Channel",hover_data=[]))
    with right: chart(px.bar(x,x="Channel",y="Gross Margin Rate (%)",color="Channel",color_discrete_map={"Bangkok":"#C96845","Ratchaburi":"#287D68","Nakhon Pathom":"#D2A64A"},title="Gross Margin Rate by Channel",hover_data=[]))
    st.markdown("### Annual Channel Results")
    annual_channel=filtered.groupby(["year","channel"],as_index=False).agg(bags=("qty_kale","sum"),revenue=("total","sum"),margin=("margin","sum"),transactions=("margin","size"),loss_rows=("margin",lambda v:(v<0).sum()))
    annual_channel["Gross Margin Rate (%)"]=annual_channel.margin/annual_channel.revenue*100
    annual_channel["Loss-Making Transactions (%)"]=annual_channel.loss_rows/annual_channel.transactions*100
    annual_channel["Channel"]=annual_channel.channel.map(CHANNELS)
    annual_channel=annual_channel.rename(columns={"year":"Year","bags":"Credit Volume (bags)","transactions":"Credit Transactions"})
    st.dataframe(annual_channel[["Year","Channel","Credit Volume (bags)","Credit Transactions","Gross Margin Rate (%)","Loss-Making Transactions (%)"]].style.format({"Credit Volume (bags)":"{:,.0f}","Credit Transactions":"{:,.0f}","Gross Margin Rate (%)":"{:.1f}%","Loss-Making Transactions (%)":"{:.1f}%"}),hide_index=True,use_container_width=True)
    st.caption("Each row represents one channel in one calendar year. 2022 and 2025 are partial years.")
elif page=="Customer Performance":
    st.subheader("Purchase Volume Does Not Necessarily Track Gross Margin")
    min_bags=st.slider("Minimum Purchase Volume per Customer (bags, full study period)",10000,100000,10000,5000)
    x=customers[customers.bags>=min_bags].copy()
    x["Gross Margin Index"]=(x.margin_per_bag/x.median_margin_big_customers)*100
    x["Purchase Volume (log)"]=x.bags
    fig=px.scatter(x,x="Purchase Volume (log)",y="Gross Margin Index",size="bags",color="Gross Margin Index",hover_name="buyer_id",hover_data={"bags":":,.0f","Gross Margin Index":":.1f","price_vs_median":":.2f","buyer_id":False,"total_margin":False,"margin_per_bag":False,"median_margin_big_customers":False,"upside_to_median":False,"is_big_customer":False,"is_low_margin":False,"days_bought":False},color_continuous_scale=["#C96845","#287D68"],title="Purchase Volume vs. Gross Margin Index",labels={"Purchase Volume (log)":"Purchase Volume (log scale)","Gross Margin Index":"Index vs. Median (100)","bags":"Purchase Volume (bags)","price_vs_median":"Price vs. Median"})
    fig.add_hline(y=100,line_dash="dash",line_color="#aab7b2",annotation_text="Median = 100")
    fig.update_xaxes(type="log",tickformat="~s"); fig.update_traces(marker={"sizemin":5,"sizemode":"area","sizeref":2.*x.bags.max()/(35.**2) if len(x) else 1,"opacity":.76}); chart(fig,460)
    st.caption("Adjust the purchase-volume threshold to focus on larger customers. Hover over a point to view the customer ID and relative metrics.")
    table=x.sort_values("bags",ascending=False)[["buyer_id","bags","Gross Margin Index","price_vs_median"]].rename(columns={"buyer_id":"Customer ID","bags":"Purchase Volume (bags)","price_vs_median":"Price vs. Median"})
    st.dataframe(table.style.format({"Purchase Volume (bags)":"{:,.0f}","Gross Margin Index":"{:.1f}","Price vs. Median":"{:.2f}x"}),hide_index=True,use_container_width=True)
elif page=="Margin Improvement":
    x=customers[customers.is_low_margin.astype(bool)].copy(); x["Gross Margin Index"]=(x.margin_per_bag/x.median_margin_big_customers)*100
    big_count=int(customers.is_big_customer.sum()); low_share=(x.buyer_id.nunique()/big_count*100) if big_count else 0
    a,b,c=st.columns(3); a.metric("Customers Below Threshold",f"{x.buyer_id.nunique():,}"); b.metric("Share of Large-Customer Group",f"{low_share:.1f}%"); c.metric("Volume from These Customers",f"{x.bags.sum()/1e6:,.2f}M bags")
    st.markdown('<div class="insight">Customers are flagged when gross margin per bag falls below the large-customer median by at least the established threshold. Use this list to prioritize pricing and contract reviews; it is not an estimate of expected profit improvement.</div>',unsafe_allow_html=True)
    left,right=st.columns([1.2,1])
    with left:
        top=x.sort_values("Gross Margin Index").head(12)
        chart(px.bar(top,x="Gross Margin Index",y="buyer_id",orientation="h",title="12 Customers with the Lowest Gross Margin Index",labels={"Gross Margin Index":"Index vs. Median (100)","buyer_id":"Customer ID"},color_discrete_sequence=["#287D68"],hover_data=[]))
    with right:
        size=order_size.sort_values("sort_order").copy(); ref=size.margin_per_bag.iloc[0]; size["Gross Margin Index"]=(size.margin_per_bag/ref)*100
        chart(px.bar(size,x="order_size",y="Gross Margin Index",title="Gross Margin Index by Order Size",labels={"order_size":"Order Size (bags)","Gross Margin Index":"Index vs. Small Orders (100)"},color_discrete_sequence=["#D2A64A"],hover_data=[]))
elif page=="Seasonality & Events":
    e=event_effect.copy(); e["Event"]=e.event.map(EVENTS).fillna(e.event); e=e.sort_values("pre_week_index")
    e["Consistency"]=e.apply(lambda row:f"{int(row.years_above_normal)}/{int(row.years)} years above normal",axis=1)
    e["Chart Label"]=[f"{idx:.2f}× · {label}" for idx,label in zip(e["pre_week_index"],e["Consistency"])]
    evfig=px.bar(e,x="pre_week_index",y="Event",orientation="h",text="Chart Label",title="Pre-Event Credit Demand: Average Index and Consistency",labels={"pre_week_index":"Index vs. Normal (1.0)","Event":"","years":"Years Observed","Consistency":"Years Above Normal"},color_discrete_sequence=["#287D68"],hover_data={"pre_week_index":":.3f","Consistency":True,"years":True,"consistent":False})
    evfig.update_traces(textposition="outside",cliponaxis=False)
    evfig.update_xaxes(range=[0,max(1.5,float(e.pre_week_index.max())*1.25)])
    chart(evfig,440)
    newyear=e[e.event=="new_year"].iloc[0]; cny=e[e.event=="chinese_new_year"].iloc[0]
    st.markdown(f'<div class="insight"><b>Why Chinese New Year Is the More Consistent Signal</b><br>New Year has the higher average index at {newyear.pre_week_index:.2f}x (+{(newyear.pre_week_index-1)*100:.0f}%), but demand was above normal in only {int(newyear.years_above_normal)} of {int(newyear.years)} observed years. Chinese New Year averaged {cny.pre_week_index:.2f}x (+{(cny.pre_week_index-1)*100:.0f}%) and was above normal in {int(cny.years_above_normal)} of {int(cny.years)} years. It is not the highest average; it is the more repeatable planning signal in this dataset. Each event has only three to four observations.</div>',unsafe_allow_html=True)
    st.subheader("Weather Associations with Demand and Prices")
    if "rain_mm" in weather.columns:
        st.markdown('<div class="insight">Rainfall and temperature show very weak associations with demand, prices, and gross margin (maximum absolute correlation about 0.07). The analysis does not show that weather improves forecast accuracy. Weather values are estimates for one location in Kanchanaburi, and correlation does not establish causation.</div>',unsafe_allow_html=True)
    else: st.warning("Weather data is not available for this analysis.")
    st.caption("Seasonality: credit volume was higher in the rainy than cool season in 4 of 4 years. Buying prices, selling prices, and gross margin did not show a consistent seasonal pattern.")
st.divider(); st.caption("Kale Business Performance · Actual business records · Financial values rescaled for privacy · Gross margin before operating expenses")
