import pandas as pd
import streamlit as st
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


@st.cache_data
def load_data(csv_file: str) -> pd.DataFrame:
    df = pd.read_csv(csv_file)
    return df


def get_title_style():
    theme = st.get_option("theme.base") or "light"

    return {
        'font': {
            'size': 22,
            'color': 'white' if theme != "dark" else "#2d3748"
        }
    }


class Data:
    def __init__(self, csv_file):
        self.df = load_data(csv_file)
        self.filtered_df = self.df.copy()
        self.init_feat_df()

        self.filters = {
            "date_range": None,
            'Company': None,
            'Campaign_Type': None,
            'Channel_Used': None,
            'Location': None
        }

    def init_feat_df(self):
        self.df['Acquisition_Cost'] = self.df['Acquisition_Cost'].str.replace(
            '$', '').str.replace(',', '').astype(float)

        self.df['Date'] = pd.to_datetime(self.df['Date'])
        self.df['CTR'] = (self.df['Clicks'] / self.df['Impressions']) * 100
        self.df['CPC'] = self.df['Acquisition_Cost'] / self.df['Clicks']
        self.df['CPM'] = (self.df['Acquisition_Cost'] /
                          self.df['Impressions']) * 1000
        self.df['Revenue'] = self.df['Acquisition_Cost'] * (1 + self.df['ROI'])
        self.df['Estimated_Conversions'] = self.df['Clicks'] * \
            self.df['Conversion_Rate']
        self.df['Month'] = self.df['Date'].dt.to_period('M').astype(str)
        self.df['Year'] = self.df['Date'].dt.year

    def set_filters(self, **kwargs):
        self.filters.update(kwargs)
        self.apply_filters()

    def apply_filters(self):
        df = self.df.copy()

        date_range = self.filters.get("date_range")
        if date_range and len(date_range) == 2:
            start_date = pd.to_datetime(date_range[0])
            end_date = pd.to_datetime(date_range[1])
            df = df[
                (df['Date'] >= start_date) &
                (df['Date'] <= end_date)
            ]

        for column in ["Company", "Campaign_Type", "Channel_Used", 'Location']:
            values = self.filters.get(column)
            if values and len(values) > 0:
                df = df[df[column].isin(values)]

        self.filtered_df = df

    def unique_values(self, column):
        return sorted(self.df[column].dropna().unique())

    def compute_kpis(self):
        df = self.filtered_df
        total_campaigns = len(df)
        avg_roi = df['ROI'].mean()
        avg_conversion = df['Conversion_Rate'].mean() * 100
        total_spend = df['Acquisition_Cost'].sum()
        avg_cpa = df['Acquisition_Cost'].mean()
        total_clicks = df['Clicks'].sum()
        total_impressions = df['Impressions'].sum()
        avg_engagement = df['Engagement_Score'].mean()

        return {
            'total_campaigns': total_campaigns,
            'avg_roi': avg_roi,
            'avg_conversion': avg_conversion,
            'total_spend': total_spend,
            'avg_cpa': avg_cpa,
            'total_clicks': total_clicks,
            'total_impressions': total_impressions,
            'avg_engagement': avg_engagement
        }


class Chart(Data):
    def __init__(self, csv_file: str, theme: str = "plotly"):
        super().__init__(csv_file)
        self.theme = theme

    def plot_roi_trend(self):
        monthly_data = self.filtered_df.groupby(
            'Month').agg({'ROI': 'mean'}).reset_index()

        fig = px.line(
            monthly_data,
            x='Month',
            y='ROI',
            title='Average ROI Trend by Month',
            markers=True
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Month',
            yaxis_title='Average ROI',
            hovermode='x unified',
            template='plotly_white'
        )

        return fig

    def plot_performance_scatter(self):

        fig = px.scatter(
            self.filtered_df,
            x='Conversion_Rate',
            y='ROI',
            size='Acquisition_Cost',
            color='Campaign_Type',
            hover_data=['Company', 'Channel_Used', 'Clicks', 'Impressions'],
            title='Campaign Performance Analysis'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Conversion Rate',
            yaxis_title='ROI',
            template='plotly_white'
        )

        return fig

    def plot_top_campaigns(self):
        top_campaigns = self.filtered_df.nlargest(
            10, 'ROI')[['Campaign_ID', 'ROI', 'Campaign_Type', 'Company']]

        fig = px.bar(
            top_campaigns,
            x='ROI',
            y='Campaign_ID',
            color='Campaign_Type',
            orientation='h',
            title='Top 10 Best Performing Campaigns',
            hover_data=['Company']
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='ROI',
            yaxis_title='Campaign ID',
            template='plotly_white',
            showlegend=True
        )

        return fig

    # Chart Functions for Tab 2: Campaign Analysis
    def plot_campaign_distribution(self):
        campaign_counts = self.filtered_df['Campaign_Type'].value_counts(
        ).reset_index()
        campaign_counts.columns = ['Campaign_Type', 'Count']

        fig = px.pie(
            campaign_counts,
            values='Count',
            names='Campaign_Type',
            title='Distribution of Campaign Types',
            hole=0.4
        )

        fig.update_layout(
            title=get_title_style(),
            template='plotly_white'
        )

        return fig

    def plot_roi_by_campaign_type(self):

        fig = px.box(
            self.filtered_df,
            x='Campaign_Type',
            y='ROI',
            color='Campaign_Type',
            title='ROI Distribution Across Campaign Types'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Campaign Type',
            yaxis_title='ROI',
            template='plotly_white',
            showlegend=False
        )

        return fig

    def plot_channel_performance(self):

        channel_metrics = self.filtered_df.groupby('Channel_Used').agg({
            'ROI': 'mean',
            'Conversion_Rate': 'mean',
            'Engagement_Score': 'mean'
        }).reset_index()

        channel_metrics['Conversion_Rate'] = channel_metrics['Conversion_Rate'] * 100

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Avg ROI',
            x=channel_metrics['Channel_Used'],
            y=channel_metrics['ROI'],
            marker_color='lightblue'
        ))

        fig.add_trace(go.Bar(
            name='Avg Conversion Rate (%)',
            x=channel_metrics['Channel_Used'],
            y=channel_metrics['Conversion_Rate'],
            marker_color='lightcoral'
        ))

        fig.add_trace(go.Bar(
            name='Avg Engagement Score',
            x=channel_metrics['Channel_Used'],
            y=channel_metrics['Engagement_Score'],
            marker_color='lightgreen'
        ))

        fig.update_layout(
            title={'text': 'Channel Performance Metrics Comparison',
                   **get_title_style()},
            xaxis_title='Channel',
            yaxis_title='Value',
            barmode='group',
            template='plotly_white',
            hovermode='x unified'
        )

        return fig

    def plot_campaign_channel_heatmap(self):

        heatmap_data = self.filtered_df.pivot_table(
            values='ROI',
            index='Campaign_Type',
            columns='Channel_Used',
            aggfunc='mean'
        )

        fig = px.imshow(
            heatmap_data,
            title='Average ROI by Campaign Type and Channel',
            labels=dict(x="Channel", y="Campaign Type", color="Avg ROI"),
            color_continuous_scale='RdYlGn',
            aspect='auto'
        )

        fig.update_layout(
            title=get_title_style(),
            template='plotly_white'
        )

        return fig

    def plot_duration_impact(self):

        duration_metrics = self.filtered_df.groupby('Duration').agg({
            'ROI': 'mean',
            'Conversion_Rate': 'mean'
        }).reset_index()

        duration_metrics['Duration_Days'] = duration_metrics['Duration'].str.extract(
            '(\d+)').astype(int)
        duration_metrics = duration_metrics.sort_values('Duration_Days')
        duration_metrics['Conversion_Rate'] = duration_metrics['Conversion_Rate'] * 100

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=duration_metrics['Duration_Days'],
            y=duration_metrics['ROI'],
            mode='lines+markers',
            name='Average ROI',
            line=dict(color='blue', width=3),
            marker=dict(size=10)
        ))

        fig.add_trace(go.Scatter(
            x=duration_metrics['Duration_Days'],
            y=duration_metrics['Conversion_Rate'],
            mode='lines+markers',
            name='Conversion Rate (%)',
            line=dict(color='green', width=3),
            marker=dict(size=10),
            yaxis='y2'
        ))

        fig.update_layout(
            title={'text': 'Impact of Campaign Duration', **get_title_style()},
            xaxis_title='Duration (Days)',
            yaxis_title='Average ROI',
            yaxis2=dict(
                title='Conversion Rate (%)',
                overlaying='y',
                side='right'
            ),
            template='plotly_white',
            hovermode='x unified'
        )

        return fig

    # Chart Functions for Tab 3: Audience & Demographics
    def plot_audience_performance(self):
        audience_roi = self.filtered_df.groupby('Target_Audience').agg({
            'ROI': 'mean',
            'Campaign_ID': 'count'
        }).reset_index()
        audience_roi.columns = ['Target_Audience', 'Avg_ROI', 'Campaign_Count']
        audience_roi = audience_roi.sort_values('Avg_ROI', ascending=True)

        fig = px.bar(
            audience_roi,
            x='Avg_ROI',
            y='Target_Audience',
            orientation='h',
            title='Average ROI by Target Audience',
            color='Avg_ROI',
            color_continuous_scale='Viridis',
            hover_data=['Campaign_Count']
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Average ROI',
            yaxis_title='Target Audience',
            template='plotly_white'
        )

        return fig

    def plot_customer_segment_treemap(self):
        segment_data = self.filtered_df.groupby('Customer_Segment').agg({
            'Campaign_ID': 'count',
            'ROI': 'mean',
            'Acquisition_Cost': 'sum'
        }).reset_index()
        segment_data.columns = ['Customer_Segment',
                                'Campaign_Count', 'Avg_ROI', 'Total_Spend']

        fig = px.treemap(
            segment_data,
            path=['Customer_Segment'],
            values='Campaign_Count',
            color='Avg_ROI',
            color_continuous_scale='RdYlGn',
            title='Customer Segments by Campaign Count and Average ROI',
            hover_data=['Total_Spend']
        )

        fig.update_layout(
            title=get_title_style(),
            template='plotly_white'
        )

        return fig

    def plot_location_performance(self):
        location_data = self.filtered_df.groupby('Location').agg({
            'ROI': 'mean',
            'Conversion_Rate': 'mean',
            'Campaign_ID': 'count'
        }).reset_index()
        location_data.columns = ['Location', 'Avg_ROI',
                                 'Avg_Conversion_Rate', 'Campaign_Count']
        location_data = location_data.sort_values('Avg_ROI', ascending=False)

        fig = px.bar(
            location_data,
            x='Location',
            y='Avg_ROI',
            title='Average ROI by Location',
            color='Avg_Conversion_Rate',
            color_continuous_scale='Blues',
            hover_data=['Campaign_Count']
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Location',
            yaxis_title='Average ROI',
            template='plotly_white'
        )

        return fig

    def plot_language_distribution(self):
        language_counts = self.filtered_df['Language'].value_counts(
        ).reset_index()
        language_counts.columns = ['Language', 'Count']

        fig = px.pie(
            language_counts,
            values='Count',
            names='Language',
            title='Campaign Distribution by Language',
            hole=0.3
        )

        fig.update_layout(
            title=get_title_style(),
            template='plotly_white'
        )
        return fig

    def plot_audience_engagement_radar(self):
        audience_metrics = self.filtered_df.groupby('Target_Audience').agg({
            'Engagement_Score': 'mean',
            'CTR': 'mean',
            'ROI': 'mean',
            'Conversion_Rate': 'mean'
        }).reset_index()

        audience_metrics['Engagement_Norm'] = (
            audience_metrics['Engagement_Score'] / audience_metrics['Engagement_Score'].max()) * 10
        audience_metrics['CTR_Norm'] = (
            audience_metrics['CTR'] / audience_metrics['CTR'].max()) * 10
        audience_metrics['ROI_Norm'] = (
            audience_metrics['ROI'] / audience_metrics['ROI'].max()) * 10
        audience_metrics['Conversion_Norm'] = (
            audience_metrics['Conversion_Rate'] / audience_metrics['Conversion_Rate'].max()) * 10

        fig = go.Figure()

        categories = ['Engagement', 'CTR', 'ROI', 'Conversion']

        for idx, row in audience_metrics.head(5).iterrows():
            fig.add_trace(go.Scatterpolar(
                r=[row['Engagement_Norm'], row['CTR_Norm'],
                    row['ROI_Norm'], row['Conversion_Norm']],
                theta=categories,
                fill='toself',
                name=row['Target_Audience']
            ))

        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
            title={
                'text': 'Audience Performance Across Metrics (Normalized)', **get_title_style()},
            template='plotly_white'
        )

        return fig

    # Chart Functions for Tab 4: Cost & ROI Analysis
    def plot_acquisition_cost_distribution(self):

        fig = px.histogram(
            self.filtered_df,
            x='Acquisition_Cost',
            nbins=50,
            title='Distribution of Acquisition Costs',
            color_discrete_sequence=['skyblue']
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Acquisition Cost ($)',
            yaxis_title='Frequency',
            template='plotly_white'
        )

        return fig

    def plot_roi_vs_acquisition_cost(self):
        fig = px.scatter(
            self.filtered_df,
            x='Acquisition_Cost',
            y='ROI',
            color='Campaign_Type',
            size='Engagement_Score',
            hover_data=['Company', 'Channel_Used', 'Conversion_Rate'],
            title='ROI vs Acquisition Cost by Campaign Type'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Acquisition Cost ($)',
            yaxis_title='ROI',
            template='plotly_white'
        )

        return fig

    def plot_cpc_by_channel(self):
        cpc_data = self.filtered_df.groupby(
            'Channel_Used')['CPC'].mean().reset_index()
        cpc_data = cpc_data.sort_values('CPC', ascending=True)

        fig = px.bar(
            cpc_data,
            x='CPC',
            y='Channel_Used',
            orientation='h',
            title='Average Cost Per Click Across Channels',
            color='CPC',
            color_continuous_scale='Reds_r'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Average CPC ($)',
            yaxis_title='Channel',
            template='plotly_white'
        )

        return fig

    def plot_monthly_spend_trend(self):
        monthly_spend = self.filtered_df.groupby(['Month', 'Campaign_Type'])[
            'Acquisition_Cost'].sum().reset_index()

        fig = px.area(
            monthly_spend,
            x='Month',
            y='Acquisition_Cost',
            color='Campaign_Type',
            title='Marketing Spend Trend by Campaign Type'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Month',
            yaxis_title='Total Spend ($)',
            template='plotly_white',
            hovermode='x unified'
        )

        return fig

    def plot_roi_distribution(self):
        st.subheader("📊 ROI Distribution Analysis")
        fig = px.histogram(
            self.filtered_df,
            x='ROI',
            nbins=40,
            title='Distribution of ROI Across All Campaigns',
            color_discrete_sequence=['lightgreen'],
            marginal='box'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='ROI',
            yaxis_title='Frequency',
            template='plotly_white'
        )

        return fig

    # Chart Functions for Tab 5: Engagement & Conversions
    def plot_ctr_by_campaign_type(self):
        ctr_data = self.filtered_df.groupby('Campaign_Type')[
            'CTR'].mean().reset_index()
        ctr_data = ctr_data.sort_values('CTR', ascending=False)

        fig = px.bar(
            ctr_data,
            x='Campaign_Type',
            y='CTR',
            title='Average Click-Through Rate by Campaign Type',
            color='CTR',
            color_continuous_scale='Blues'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Campaign Type',
            yaxis_title='CTR (%)',
            template='plotly_white'
        )

        return fig

    def plot_engagement_distribution(self):
        fig = px.box(
            self.filtered_df,
            x='Campaign_Type',
            y='Engagement_Score',
            color='Campaign_Type',
            title='Engagement Score Distribution by Campaign Type'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Campaign Type',
            yaxis_title='Engagement Score',
            template='plotly_white',
            showlegend=False
        )

        return fig

    def plot_conversion_funnel(self):
        total_impressions = self.filtered_df['Impressions'].sum()
        total_clicks = self.filtered_df['Clicks'].sum()
        total_conversions = self.filtered_df['Estimated_Conversions'].sum()

        funnel_data = pd.DataFrame({
            'Stage': ['Impressions', 'Clicks', 'Conversions'],
            'Count': [total_impressions, total_clicks, total_conversions]
        })

        fig = px.funnel(
            funnel_data,
            x='Count',
            y='Stage',
            title='Campaign Conversion Funnel'
        )

        fig.update_layout(
            title=get_title_style(),
            template='plotly_white'
        )

        return fig

    def plot_clicks_vs_impressions(self):

        fig = px.scatter(
            self.filtered_df,
            x='Impressions',
            y='Clicks',
            color='Campaign_Type',
            size='Engagement_Score',
            hover_data=['Company', 'Channel_Used', 'CTR'],
            title='Clicks vs Impressions by Campaign Type'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Impressions',
            yaxis_title='Clicks',
            template='plotly_white'
        )

        return fig

    def plot_engagement_heatmap(self):

        engagement_heatmap = self.filtered_df.pivot_table(
            values='Engagement_Score',
            index='Customer_Segment',
            columns='Channel_Used',
            aggfunc='mean'
        )

        fig = px.imshow(
            engagement_heatmap,
            title='Average Engagement Score by Customer Segment and Channel',
            labels=dict(x="Channel", y="Customer Segment",
                        color="Avg Engagement"),
            color_continuous_scale='YlOrRd',
            aspect='auto'
        )

        fig.update_layout(
            title=get_title_style(),
            template='plotly_white'
        )

        return fig

    # Chart Functions for Tab 6: Company Comparison
    def plot_company_overview_table(self):
        company_metrics = self.filtered_df.groupby('Company').agg({
            'Campaign_ID': 'count',
            'ROI': 'mean',
            'Conversion_Rate': 'mean',
            'Acquisition_Cost': 'sum',
            'Engagement_Score': 'mean'
        }).reset_index()

        company_metrics.columns = ['Company', 'Total Campaigns', 'Avg ROI',
                                   'Avg Conversion Rate', 'Total Spend', 'Avg Engagement']
        company_metrics['Avg Conversion Rate'] = (
            company_metrics['Avg Conversion Rate'] * 100).round(2)
        company_metrics['Avg ROI'] = company_metrics['Avg ROI'].round(2)
        company_metrics['Avg Engagement'] = company_metrics['Avg Engagement'].round(
            2)
        company_metrics['Total Spend'] = company_metrics['Total Spend'].apply(
            lambda x: f"${x:,.0f}")

        return company_metrics

    def plot_roi_comparison_companies(self):
        fig = px.box(
            self.filtered_df,
            x='Company',
            y='ROI',
            color='Company',
            title='ROI Distribution by Company'
        )

        fig.update_layout(
            title=get_title_style(),
            xaxis_title='Company',
            yaxis_title='ROI',
            template='plotly_white',
            showlegend=False
        )

        return fig

    def plot_company_market_share(self):

        company_spend = self.filtered_df.groupby(
            'Company')['Acquisition_Cost'].sum().reset_index()

        fig = px.pie(
            company_spend,
            values='Acquisition_Cost',
            names='Company',
            title='Market Share by Total Marketing Spend',
            hole=0.4
        )

        fig.update_layout(
            title=get_title_style(),
            template='plotly_white'
        )

        return fig

    def plot_company_radar(self):
        company_metrics = self.filtered_df.groupby('Company').agg({
            'ROI': 'mean',
            'Conversion_Rate': 'mean',
            'Engagement_Score': 'mean',
            'CTR': 'mean'
        }).reset_index()

        # Normalize metrics
        for col in ['ROI', 'Conversion_Rate', 'Engagement_Score', 'CTR']:
            company_metrics[f'{col}_norm'] = (
                company_metrics[col] / company_metrics[col].max()) * 10

        fig = go.Figure()

        categories = ['ROI', 'Conversion Rate', 'Engagement', 'CTR']

        for idx, row in company_metrics.iterrows():
            fig.add_trace(go.Scatterpolar(
                r=[row['ROI_norm'], row['Conversion_Rate_norm'],
                    row['Engagement_Score_norm'], row['CTR_norm']],
                theta=categories,
                fill='toself',
                name=row['Company']
            ))

        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
            title={
                'text': 'Company Performance Comparison (Normalized)', **get_title_style()},
            template='plotly_white'
        )

        return fig
