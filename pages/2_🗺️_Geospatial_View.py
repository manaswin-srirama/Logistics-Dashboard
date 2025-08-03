# pages/2_🗺️_Geospatial_View.py

import streamlit as st
import pandas as pd
from src.plot_utils import plot_geo_map

st.set_page_config(layout="wide")
st.title("🗺️ Geospatial Shipment View")

# Use the filtered dataframe from the session state
if 'df_filtered' in st.session_state and not st.session_state.df_filtered.empty:
    df = st.session_state.df_filtered
    st.markdown("Visualizing shipments based on your **global filter** selections.")
else:
    st.warning("No data to display. Please select filters on the main 'app' page.")
    st.stop() # Stop execution if no data is available

# --- Geospatial Map ---
st.header("Interactive Shipment Origin Map")
status_options = ['All'] + list(df['Status'].unique())
status_filter = st.selectbox("Filter further by Shipment Status", options=status_options)

df_map_filtered = df if status_filter == 'All' else df[df['Status'] == status_filter]

if not df_map_filtered.empty:
    fig_map = plot_geo_map(df_map_filtered)
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.warning("No data available for the selected status.")
    