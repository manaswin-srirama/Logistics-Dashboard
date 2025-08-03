# src/plot_utils.py

import plotly.express as px
import pandas as pd
import plotly.graph_objects as go

## --- Distribution and Performance Charts ---
def plot_status_distribution(df: pd.DataFrame):
    status_counts = df['Status'].value_counts().reset_index()
    status_counts.columns = ['Status', 'Count']
    fig = px.bar(status_counts, x='Status', y='Count', color='Status',
                 title="Shipment Status Distribution",
                 template='plotly_dark',
                 color_discrete_sequence=px.colors.qualitative.Vivid)
    return fig

def plot_carrier_performance(df: pd.DataFrame):
    df['ShipDate'] = pd.to_datetime(df['ShipDate'], errors='coerce')
    df['DeliveryDate'] = pd.to_datetime(df.get('DeliveryDate'), errors='coerce')
    delivered_df = df[(df['Status'] == 'Delivered') & df['DeliveryDate'].notna()].copy()
    
    if not delivered_df.empty:
        delivered_df['DeliveryDays'] = (delivered_df['DeliveryDate'] - delivered_df['ShipDate']).dt.days
        carrier_perf = delivered_df.groupby('Carrier')['DeliveryDays'].mean().reset_index()
        carrier_perf = carrier_perf.sort_values('DeliveryDays')
    else:
        carrier_perf = pd.DataFrame(columns=['Carrier', 'DeliveryDays'])

    fig = px.bar(carrier_perf, x='Carrier', y='DeliveryDays',
                 title="Average Delivery Time by Carrier",
                 template='plotly_dark',
                 color='Carrier',
                 color_discrete_sequence=px.colors.qualitative.Bold)
    return fig

def plot_shipments_over_time(df: pd.DataFrame):
    df_time = df.copy()
    df_time['ShipDate'] = pd.to_datetime(df_time['ShipDate'])
    daily_shipments = df_time.groupby(df_time['ShipDate'].dt.date).size().reset_index(name='Shipments')
    fig = px.line(daily_shipments, x='ShipDate', y='Shipments',
                  title="Daily Shipment Volume",
                  markers=True,
                  template='plotly_dark')
    return fig

## --- Geospatial Flow Map ---
def plot_geo_map(df: pd.DataFrame):
    status_colors = {
        'Delivered': '#4CAF50',
        'In Transit': '#2196F3',
        'Out for Delivery': '#FFC107',
        'Delayed': '#F44336'
    }
    
    fig = go.Figure()
    for status, color in status_colors.items():
        df_status = df[df['Status'] == status]
        if df_status.empty: continue
        
        lats, lons = [], []
        for i, row in df_status.iterrows():
            lats.extend([row['OriginLat'], row['DestLat'], None])
            lons.extend([row['OriginLon'], row['DestLon'], None])
        
        fig.add_trace(go.Scattermapbox(lat=lats, lon=lons, mode='lines', line=dict(width=1, color=color), name=status, hoverinfo='none'))

    fig.add_trace(go.Scattermapbox(lat=df['OriginLat'], lon=df['OriginLon'], mode='markers',
        marker=go.scattermapbox.Marker(size=8, color=df['Status'].map(status_colors), opacity=0.8),
        text=df.apply(lambda row: f"From: {row['Origin']}<br>To: {row['Destination']}<br>Status: {row['Status']}", axis=1),
        hoverinfo='text', showlegend=False))

    fig.update_layout(title='Global Shipment Flows', mapbox_style="carto-darkmatter", mapbox_zoom=1.5,
        mapbox_center={"lat": 25, "lon": 20}, margin={"r":0, "t":40, "l":0, "b":0},
        showlegend=True, legend_title_text='Shipment Status')
    
    return fig
