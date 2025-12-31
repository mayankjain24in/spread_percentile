import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# Set page config
st.set_page_config(page_title="Spread Analysis Dashboard", layout="wide")

# Cache the data loading
@st.cache_data
def load_data():
    """Load and cache the Parquet data"""
    # file_path = r"G:\My Drive\Octanom\anup_raj\spread_with_percentile_app\weekly_rolling_fixed_straddle_spread_with_percentile.parquet"
    file_path = "weekly_rolling_fixed_straddle_spread_with_percentile.parquet"
    df = pd.read_parquet(file_path)
    df['date'] = pd.to_datetime(df['date'])
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

# Load data
try:
    df = load_data()
    st.success(f"✅ Data loaded successfully: {len(df):,} rows")
except Exception as e:
    st.error(f"❌ Error loading data: {e}")
    st.stop()

# Title
st.title("📊 Spread Analysis Dashboard")
st.markdown("---")

# Sidebar filters
st.sidebar.header("🔍 Filters")

# Get unique DTE and Time values
unique_dte = sorted(df['dte'].unique())
unique_time = sorted(df['time'].unique())

# DTE selector
selected_dte = st.sidebar.selectbox(
    "Select DTE",
    options=unique_dte,
    index=0
)

# Time selector
selected_time = st.sidebar.selectbox(
    "Select Time",
    options=unique_time,
    index=0
)

# Filter data based on selection
filtered_df = df[(df['dte'] == selected_dte) & (df['time'] == selected_time)].copy()

if len(filtered_df) == 0:
    st.warning("⚠️ No data available for selected DTE and Time combination")
    st.stop()

# Display statistics
st.subheader(f"📈 Statistics for DTE={selected_dte}, Time={selected_time}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Data Points", len(filtered_df))
    st.metric("Avg Spread", f"{filtered_df['spread'].mean():.2f}")

with col2:
    st.metric("Spread Min (w/o outliers)", f"{filtered_df['spread_wo_min'].mean():.2f}")
    st.metric("Spread Max (w/o outliers)", f"{filtered_df['spread_wo_max'].mean():.2f}")

with col3:
    st.metric("Avg Spread %", f"{filtered_df['spread_Pct'].mean():.2f}")
    st.metric("Spread % Min (w/o outliers)", f"{filtered_df['spread_pct_wo_min'].mean():.2f}")

with col4:
    st.metric("Current Spread Percentile", f"{filtered_df['spread_percentile'].iloc[-1]:.1f}%")
    st.metric("Spread % Max (w/o outliers)", f"{filtered_df['spread_pct_wo_max'].mean():.2f}")

st.markdown("---")

# Create interactive plot
st.subheader("📉 Interactive Straddle Price Chart")

fig = go.Figure()

# Add fixed straddle price
fig.add_trace(go.Scatter(
    x=filtered_df['timestamp'],
    y=filtered_df['fixed_straddle_price'],
    mode='lines',
    name='Fixed Straddle Price',
    line=dict(color='red', width=2),
    hovertemplate='<b>Fixed Straddle</b><br>' +
                  'Date: %{x}<br>' +
                  'Price: %{y:.2f}<br>' +
                  '<extra></extra>'
))

# Add rolling straddle price
fig.add_trace(go.Scatter(
    x=filtered_df['timestamp'],
    y=filtered_df['rolling_straddle_price'],
    mode='lines',
    name='Rolling Straddle Price',
    line=dict(color='green', width=2),
    hovertemplate='<b>Rolling Straddle</b><br>' +
                  'Date: %{x}<br>' +
                  'Price: %{y:.2f}<br>' +
                  '<extra></extra>'
))

# Add invisible trace with spread data for hover
hover_text = []
for idx, row in filtered_df.iterrows():
    text = (f"<b>Spread Data</b><br>"
            f"Date: {row['date'].strftime('%Y-%m-%d')}<br>"
            f"Time: {row['time']}<br>"
            f"Spread: {row['spread']:.2f}<br>"
            f"Spread %: {row['spread_Pct']:.2f}<br>"
            f"Spread Percentile: {row['spread_percentile']:.1f}%<br>"
            f"Spread Actual Min: {row['spread_actual_min']:.2f}<br>"
            f"Spread Actual Max: {row['spread_actual_max']:.2f}<br>"
            f"Spread WO Min: {row['spread_wo_min']:.2f}<br>"
            f"Spread WO Max: {row['spread_wo_max']:.2f}")
    hover_text.append(text)

fig.add_trace(go.Scatter(
    x=filtered_df['timestamp'],
    y=filtered_df['fixed_straddle_price'],
    mode='markers',
    name='Detailed Info',
    marker=dict(size=8, color='rgba(0,0,0,0)'),
    hovertext=hover_text,
    hoverinfo='text',
    showlegend=False
))

# Update layout
fig.update_layout(
    height=600,
    hovermode='x unified',
    xaxis_title="Date",
    yaxis_title="Price",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),
    template="plotly_white"
)

st.plotly_chart(fig, use_container_width=True)

# Show raw data table
st.markdown("---")
st.subheader("📋 Raw Data")

# Display options
show_all = st.checkbox("Show all columns", value=False)

if show_all:
    st.dataframe(filtered_df, use_container_width=True, height=400)
else:
    display_cols = ['timestamp', 'date', 'time', 'spot_close', 'dte', 
                    'fixed_straddle_price', 'rolling_straddle_price', 
                    'spread', 'spread_Pct', 'spread_percentile']
    st.dataframe(filtered_df[display_cols], use_container_width=True, height=400)

# Download button
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=filtered_df.to_csv(index=False).encode('utf-8'),
    file_name=f'spread_data_dte{selected_dte}_time{selected_time}.csv',
    mime='text/csv'

)
