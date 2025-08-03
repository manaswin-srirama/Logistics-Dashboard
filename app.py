# app.py

import streamlit as st
import pandas as pd
from src.plot_utils import plot_status_distribution, plot_carrier_performance

# --- Page Configuration ---
st.set_page_config(
    page_title="Logistics Operations Dashboard",
    page_icon="🚚",
    layout="wide"
)

# --- Data Loading ---
@st.cache_data
def load_data(file_path):
    """Loads and preprocesses data, making date conversion robust."""
    try:
        df = pd.read_csv(file_path)
        # Convert date columns safely, if they exist
        for col in ['ShipDate', 'DeliveryDate']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        return df
    except FileNotFoundError:
        st.error(f"Error: The data file was not found at {file_path}")
        return pd.DataFrame()

# Load data and store it in session state to share across pages
if 'df' not in st.session_state:
    st.session_state.df = load_data('data/logistics_data.csv')

df = st.session_state.df

# --- Sidebar for Global Filters ---
st.sidebar.header("Global Filters")

if not df.empty:
    selected_carriers = st.sidebar.multiselect(
        'Filter by Carrier',
        options=df['Carrier'].unique(),
        default=df['Carrier'].unique()
    )
    # Filter data and store it in session state for other pages to use
    st.session_state.df_filtered = df[df['Carrier'].isin(selected_carriers)]
else:
    st.sidebar.warning("No data loaded.")
    st.session_state.df_filtered = pd.DataFrame()

df_filtered = st.session_state.df_filtered

# --- Main Page Content ---
st.title("🚚 Logistics Operations Dashboard")
st.markdown("Welcome to the main overview. Use the sidebar to filter data globally and the navigation to view different analyses.")


if not df_filtered.empty:
    # --- Key Metrics ---
    st.header("High-Level KPIs")
    total_shipments = df_filtered.shape[0]
    on_time_rate = df_filtered['OnTime'].mean() if 'OnTime' in df_filtered.columns else 0
    total_cost = df_filtered['TotalCost'].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Shipments", f"{total_shipments:,}")
    col2.metric("On-Time Rate", f"{on_time_rate:.2%}")
    col3.metric("Total Cost", f"${total_cost:,.2f}")

    # --- Charts ---
    st.header("Shipment Overview")
    fig_col1, fig_col2 = st.columns(2)
    with fig_col1:
        fig1 = plot_status_distribution(df_filtered)
        st.plotly_chart(fig1, use_container_width=True)
    with fig_col2:
        fig2 = plot_carrier_performance(df_filtered)
        st.plotly_chart(fig2, use_container_width=True)

    # --- Data Table ---
    st.header("Recent Shipments")
    st.dataframe(df_filtered.tail(10))
else:
    st.warning("No data to display. Please check your data file or filters.")
    