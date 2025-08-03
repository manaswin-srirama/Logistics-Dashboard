# pages/1_📈_Performance_Analysis.py

import streamlit as st
import pandas as pd
import plotly.express as px
from src.plot_utils import plot_shipments_over_time

st.set_page_config(layout="wide")
st.title("📈 Performance Analysis")

# Use the filtered dataframe from the session state
if 'df_filtered' in st.session_state and not st.session_state.df_filtered.empty:
    df = st.session_state.df_filtered
    st.markdown("Analyzing data based on your **global filter** selections.")
else:
    st.warning("No data to display. Please select filters on the main 'app' page.")
    st.stop() # Stop execution if no data is available

# --- Time Series Analysis ---
st.header("Shipment Volume Over Time")
fig_time = plot_shipments_over_time(df)
st.plotly_chart(fig_time, use_container_width=True)

# --- Carrier Performance ---
st.header("Carrier On-Time Performance")

# Create the on-time performance chart
# Drop nulls from 'OnTime' to only calculate for relevant shipments
on_time_by_carrier = df.dropna(subset=['OnTime']).groupby('Carrier')['OnTime'].mean().mul(100).sort_values(ascending=False).reset_index()

fig_on_time = px.bar(
    on_time_by_carrier,
    x='OnTime',
    y='Carrier',
    orientation='h',
    title="On-Time Delivery Rate by Carrier",
    labels={'OnTime': 'On-Time Delivery Rate (%)', 'Carrier': 'Carrier'},
    text_auto='.2f',
    template='plotly_dark'
)
fig_on_time.update_yaxes(categoryorder='total ascending') # Keep the sorted order
st.plotly_chart(fig_on_time, use_container_width=True)
