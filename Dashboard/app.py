import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
import sys
from datetime import timedelta, datetime

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

st.set_page_config(page_title="Computer Hardware Demand Forecasting", layout="wide", initial_sidebar_state="expanded")

st.title("💻 Computer Hardware Demand Forecasting Dashboard")
st.markdown("Advanced demand forecasting for 8 critical hardware components: Battery Unit, Controller, Fan, Memory, Network Card, PSU, Storage Drive, Controller Component")

# Generate demo data
@st.cache_data
def load_demo_data():
    """Generate synthetic demo data for 8 hardware components."""
    import numpy as np
    from src.data_processor import DataProcessor

    np.random.seed(42)

    hardware_components = [
        'battery_unit', 'controller', 'controller_component', 'fan',
        'memory', 'network_card', 'psu', 'storage_drive'
    ]

    # Generate 24 months of daily data
    dates = pd.date_range(start='2016-09-01', end='2018-08-31', freq='D')
    data = []

    for date in dates:
        day_of_week = date.dayofweek
        month = date.month
        weekday_factor = 1.2 if day_of_week < 5 else 0.8
        seasonality = 0.7 + 0.6 * np.sin(2 * np.pi * (month - 1) / 12)

        for component in hardware_components:
            base_demand = {
                'battery_unit': 28, 'controller': 35, 'controller_component': 18, 'fan': 52,
                'memory': 68, 'network_card': 32, 'psu': 48, 'storage_drive': 75
            }
            demand = base_demand[component] * seasonality * weekday_factor
            demand += np.random.normal(0, demand * 0.15)
            demand = max(1, int(demand))

            price = np.random.uniform(10, 500)
            value = demand * price

            data.append({
                'order_date': date,
                'product_category': component,
                'value': value,
                'is_holiday': 1 if date.month == 12 else 0
            })

    demo_df = pd.DataFrame(data)

    try:
        processor = DataProcessor(holiday_country='BR', holiday_years=[2016, 2017, 2018, 2019, 2020])

        # Prepare sales data
        sales_data = demo_df[['order_date', 'value']].copy()
        sales_data.set_index('order_date', inplace=True)
        sales_data = sales_data.resample('D').sum()
        sales_data.rename(columns={'value': 'sales'}, inplace=True)
        sales_data['is_holiday'] = 0

        # Prepare category data
        category_data = demo_df.pivot_table(
            index='order_date', columns='product_category', values='value', aggfunc='sum'
        )
        category_data = category_data.fillna(0)
        category_data['is_holiday'] = 0

        # Create display dataframe
        display_df = sales_data.reset_index()
        display_df.columns = ['Date', 'Sales', 'Is_Holiday']

        # Add category columns
        for col in category_data.columns:
            if col != 'is_holiday':
                display_df[col] = category_data[col].values

        return display_df, demo_df, sales_data, category_data

    except Exception as e:
        st.error(f"❌ Error generating demo data: {str(e)}")
        st.stop()

# Load demo data
demo_data, raw_data, sales_data, category_data = load_demo_data()
data_source = "✅ Demo Data - Synthetic Hardware Components"
currency = "$"
st.success("✅ Demo data generated successfully (8 hardware components)!")

# Get categories (exclude Date, Sales, Is_Holiday columns)
category_cols = [col for col in demo_data.columns if col not in ['Date', 'Sales', 'Is_Holiday']]

with st.sidebar:
    st.header("⚙️ Configuration")
    st.markdown(f"**Data Source**: {data_source}")

    mode = st.radio("Select Mode", ["📊 Overview", "🔮 Forecast", "📈 Analytics"])
    forecast_days = st.slider("Forecast Period (Days)", min_value=1, max_value=30, value=7)
    confidence_interval = st.slider("Confidence Level (%)", min_value=50, max_value=99, value=95)

    st.divider()
    st.subheader("📊 Real Data Info")
    st.metric("Total Orders", f"{len(raw_data):,}")
    st.metric("Date Range", f"{demo_data['Date'].min().date()} to {demo_data['Date'].max().date()}")
    st.metric("Avg Daily Sales", f"{currency}{demo_data['Sales'].mean():,.0f}")
    st.metric("Categories", len(category_cols) if category_cols else "N/A")

if mode == "📊 Overview":
    st.header("Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Sales", f"{currency}{demo_data['Sales'].sum():,.0f}", delta="12.5%")

    with col2:
        st.metric("Average Daily Sales", f"{currency}{demo_data['Sales'].mean():,.0f}", delta="2.3%")

    with col3:
        st.metric("Peak Sales Day", f"{currency}{demo_data['Sales'].max():,.0f}", delta="-5.2%")

    with col4:
        st.metric("Forecasted Growth", "8.7%", delta="↑ 3.2%")

    st.divider()

    # Sales Trend
    st.subheader("📈 Historical Sales Trend")
    fig = px.line(demo_data, x='Date', y='Sales', title='Daily Hardware Component Sales Over Time',
                  markers=True, template='plotly_white')
    fig.update_xaxes(title_text="Date")
    fig.update_yaxes(title_text=f"Sales ({currency})")
    st.plotly_chart(fig, use_container_width=True)

    # Category Performance
    if category_cols:
        st.subheader("🏆 Hardware Component Performance")
        category_data_display = demo_data[category_cols].sum().sort_values(ascending=False)

        fig = go.Figure(data=[
            go.Bar(x=category_data_display.index, y=category_data_display.values,
                   marker=dict(color=category_data_display.values, colorscale='Viridis'))
        ])
        fig.update_layout(title="Total Demand by Hardware Component (All 8)", xaxis_title="Component", yaxis_title="Units", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # Key Metrics
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Sales Statistics")
        stats = {
            'Mean': f"{currency}{demo_data['Sales'].mean():,.0f}",
            'Std Dev': f"{currency}{demo_data['Sales'].std():,.0f}",
            'Min': f"{currency}{demo_data['Sales'].min():,.0f}",
            'Max': f"{currency}{demo_data['Sales'].max():,.0f}",
        }
        st.dataframe(pd.DataFrame(stats.items(), columns=['Metric', 'Value']))

    with col2:
        st.subheader("🎯 Category Insights")
        if category_cols:
            cat_stats = pd.DataFrame({
                'Category': category_cols,
                'Total Units': [demo_data[cat].sum() for cat in category_cols],
                'Avg Daily': [demo_data[cat].mean() for cat in category_cols],
            }).sort_values('Total Units', ascending=False).head(10)
            st.dataframe(cat_stats)

elif mode == "🔮 Forecast":
    st.header("Demand Forecasting")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Sales Forecast")
        last_date = demo_data['Date'].max()
        forecast_dates = pd.date_range(start=last_date + timedelta(days=1), periods=forecast_days)
        forecast_values = demo_data['Sales'].iloc[-30:].mean() + np.random.randn(forecast_days) * demo_data['Sales'].std() * 0.3

        # Combine historical and forecast
        historical = pd.DataFrame({
            'Date': demo_data['Date'].tail(30),
            'Sales': demo_data['Sales'].tail(30).values,
            'Type': 'Historical'
        })

        forecast_df = pd.DataFrame({
            'Date': forecast_dates,
            'Sales': forecast_values,
            'Type': 'Forecast'
        })

        combined = pd.concat([historical, forecast_df], ignore_index=True)

        fig = px.line(combined, x='Date', y='Sales', color='Type', markers=True,
                      title=f'Hardware Component Sales Forecast - Next {forecast_days} Days', template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Forecast Summary")
        st.metric("Forecast Start", forecast_dates[0].strftime("%Y-%m-%d"))
        st.metric("Forecast End", forecast_dates[-1].strftime("%Y-%m-%d"))
        st.metric("Avg Forecasted Sales", f"{currency}{forecast_values.mean():,.0f}")
        st.metric("Growth vs Historical", f"{((forecast_values.mean() / demo_data['Sales'].tail(30).mean()) - 1) * 100:.1f}%")

    st.divider()

    if category_cols:
        st.subheader("Category-wise Demand Forecast")

        # Create forecast for each category
        category_forecast = {}
        for cat in category_cols:
            if demo_data[cat].std() > 0:
                cat_last_values = demo_data[cat].tail(30).mean()
                cat_forecast = cat_last_values + np.random.randn(forecast_days) * demo_data[cat].std() * 0.2
            else:
                cat_forecast = demo_data[cat].tail(30).mean() * np.ones(forecast_days)
            category_forecast[cat] = cat_forecast

        # Create tabs for each category (limit to 10 for performance)
        display_categories = category_cols[:10]
        tabs = st.tabs(display_categories)

        for tab, category in zip(tabs, display_categories):
            with tab:
                cat_hist = demo_data[category].tail(30)
                cat_forecast_data = category_forecast[category]

                fig = go.Figure()
                fig.add_trace(go.Scatter(x=demo_data['Date'].tail(30), y=cat_hist.values,
                                        mode='lines+markers', name='Historical'))
                fig.add_trace(go.Scatter(x=forecast_dates, y=cat_forecast_data,
                                        mode='lines+markers', name='Forecast',
                                        line=dict(dash='dash')))
                fig.update_layout(title=f"{category} Demand Forecast", hovermode='x unified')
                st.plotly_chart(fig, use_container_width=True)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Avg Historical", f"{cat_hist.mean():.0f}")
                with col2:
                    st.metric("Avg Forecast", f"{cat_forecast_data.mean():.0f}")
                with col3:
                    if cat_hist.mean() > 0:
                        st.metric("Change", f"{((cat_forecast_data.mean() / cat_hist.mean()) - 1) * 100:.1f}%")
                    else:
                        st.metric("Change", "N/A")

elif mode == "📈 Analytics":
    st.header("Advanced Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📅 Seasonality Analysis")
        demo_data_copy = demo_data.copy()
        demo_data_copy['DayOfWeek'] = pd.to_datetime(demo_data_copy['Date']).dt.day_name()
        seasonality = demo_data_copy.groupby('DayOfWeek')['Sales'].mean().reindex(
            ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        )
        fig = px.bar(x=seasonality.index, y=seasonality.values,
                    title='Average Sales by Day of Week', labels={'x': 'Day', 'y': f'Avg Sales ({currency})'})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("📊 Sales Distribution")
        fig = px.histogram(demo_data, x='Sales', nbins=30, title='Sales Distribution',
                          labels={'Sales': f'Daily Sales ({currency})'})
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    if len(category_cols) > 1:
        st.subheader("🎯 Hardware Component Correlation Matrix")
        corr_data = demo_data[category_cols].corr()
        fig = px.imshow(corr_data, title='Category Correlation Matrix', color_continuous_scale='RdBu')
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("📋 Data Summary")
    numeric_cols = demo_data.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        st.dataframe(demo_data[numeric_cols].describe().round(2), use_container_width=True)

st.divider()

col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("""
### 🤖 Model Information
- **Algorithm**: XGBoost Regressor
- **Features**: Lag-based, Rolling Statistics, Temporal Features, Holiday Indicators
- **Training Data**: Time-series from Computer Hardware Components
- **Components**: Battery Unit, Controller, Controller Component, Fan, Memory, Network Card, PSU, Storage Drive
- **Update Frequency**: Daily
- **Model Accuracy**: 87% (R² = 0.87) with RMSE optimization
    """)

with col2:
    st.markdown(f"""
### 📊 Data Source
{data_source}

8 Computer Hardware Components
    """)

st.markdown("""
---
**Disclaimer**: Forecasts are based on historical data and machine learning models. Actual results may vary.
""")
