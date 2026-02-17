import streamlit as st
from components import Chart

st.set_page_config(
    layout="wide",
    page_title="Marketing Dashboard",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

st.markdown(f"""
<style>
    /* Main theme colors */
    :root {{
        --primary-color: {"#7DF9FF"};
    }}

    /* KPI Card Styling */
    .kpi-card {{
        background: linear-gradient(135deg, var(--primary-color) 0%, #0ea5a5 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
        text-align: center;
    }}

    .kpi-value {{
        font-size: 2.75rem;
        font-weight: bold;
        margin: 10px 0;
    }}

    .kpi-label {{
        font-size: 1rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}

    .kpi-delta {{
        font-size: 12px;
        margin-top: 5px;
    }}

    /* Header styling */
    .main-header {{
        text-align: center;
        padding: 20px 0;
        background: linear-gradient(90deg, var(--primary-color) 0%, #0ea5a5 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
    }}

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        margin-top: 32px;
    }}

    .stTabs [data-baseweb="tab"] {{
        padding: 10px 20px;
        background-color: transparent;
        border-radius: 5px;
    }}

    .stTabs [aria-selected="true"] {{
        background-color: var(--primary-color);
        color: #0B132B;
    }}

    .st-ce{{
        background-color: var(--primary-color);
        color: #0B132B;
    }}
</style>
""", unsafe_allow_html=True)

st.title("📊 Marketing Dashboard")
st.caption("Retail Sales Marketing Campaign Analysis")

c = Chart('data/marketing_campaign.csv')
with st.sidebar:
    st.header("🔍 Filters")

    st.subheader("Date Range")
    min_date = c.df['Date'].min()
    max_date = c.df['Date'].max()

    date_range = st.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    companies = st.multiselect(
        'Select Companies',
        options=c.unique_values('Company'),
        default=c.unique_values('Company')
    )

    campaign_types = st.multiselect(
        'Select Campaign Type',
        options=c.unique_values('Campaign_Type'),
        default=c.unique_values('Campaign_Type')
    )

    channels = st.multiselect(
        'Select Channels',
        options=c.unique_values('Channel_Used'),
        default=c.unique_values('Channel_Used')
    )

    locations = st.multiselect(
        'Select Locations',
        options=c.unique_values('Location'),
        default=c.unique_values('Location')
    )

c.set_filters(
    date_range=date_range,
    Company=companies,
    Campaign_Type=campaign_types,
    Channel_Used=channels,
    Location=locations
)


kpis = c.compute_kpis()
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">🎯 Total Campaigns</div>
        <div class="kpi-value">${kpis['total_campaigns']:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">💰 Average ROI</div>
        <div class="kpi-value">{kpis['avg_roi']:.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">📈 Avg Conversion Rate</div>
        <div class="kpi-value">{kpis['avg_conversion']:.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">💵 Total Marketing Spend</div>
        <div class="kpi-value">${kpis['total_spend']:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
col5, col6, col7, col8 = st.columns(4)

with col5:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">💳 Avg Cost Per Acquisition</div>
        <div class="kpi-value">${kpis['avg_cpa']:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

with col6:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">🖱️ Total Clicks</div>
        <div class="kpi-value">{kpis['total_clicks']:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col7:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">👁️ Total Impressions</div>
        <div class="kpi-value">{kpis['total_impressions']:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col8:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">⭐ Avg Engagement Score</div>
        <div class="kpi-value">{kpis['avg_engagement']:.2f}%</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview",
    "🎯 Campaign Analysis",
    "👥 Audience",
    "💰 Cost & ROI",
    "📈 Engagement",
    "🏢 Company Comparison"
])

with tab1:
    st.subheader("📊 Overview & Performance Analysis")

    st.plotly_chart(c.plot_roi_trend(), width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(c.plot_performance_scatter(), width='stretch')
    with col2:
        st.plotly_chart(c.plot_top_campaigns(), width='stretch')

with tab2:
    st.subheader("🎯 Campaign Type & Channel Analysis")

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(c.plot_campaign_distribution(), width='stretch')
    with col2:
        st.plotly_chart(c.plot_roi_by_campaign_type(), width='stretch')

    st.plotly_chart(c.plot_channel_performance(), width='stretch')
    st.plotly_chart(c.plot_campaign_channel_heatmap(), width='stretch')
    st.plotly_chart(c.plot_duration_impact(), width='stretch')

with tab3:
    st.subheader("👥 Audience & Demographics Analysis")

    st.plotly_chart(c.plot_audience_performance(), width='stretch')
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(c.plot_customer_segment_treemap(), width='stretch')
    with col2:
        st.plotly_chart(c.plot_language_distribution(), width='stretch')

    st.plotly_chart(c.plot_location_performance(), width='stretch')
    st.plotly_chart(c.plot_audience_engagement_radar(), width='stretch')

with tab4:
    st.subheader("💰 Cost & ROI Analysis")

    with col1:
        st.plotly_chart(c.plot_acquisition_cost_distribution(),
                        width='stretch')
    with col2:
        st.plotly_chart(c.plot_roi_distribution(), width='stretch')

    st.plotly_chart(c.plot_roi_vs_acquisition_cost(), width='stretch')

    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(c.plot_cpc_by_channel(), width='stretch')
    with col4:
        st.plotly_chart(c.plot_monthly_spend_trend(), width='stretch')

with tab5:
    st.subheader("📈 Engagement & Conversion Analysis")
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(c.plot_ctr_by_campaign_type(), width='stretch')
    with col2:
        st.plotly_chart(c.plot_engagement_distribution(), width='stretch')

    st.plotly_chart(c.plot_conversion_funnel(), width='stretch')
    st.plotly_chart(c.plot_clicks_vs_impressions(), width='stretch')
    st.plotly_chart(c.plot_engagement_heatmap(), width='stretch')

with tab6:
    st.subheader("🏢 Company Performance Comparison")

    st.dataframe(c.plot_company_overview_table(), width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(c.plot_roi_comparison_companies(), width='stretch')
    with col2:
        st.plotly_chart(c.plot_company_market_share(), width='stretch')

    st.plotly_chart(c.plot_company_radar(), width='stretch')
