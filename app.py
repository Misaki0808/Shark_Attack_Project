import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="ISAF Shark Attack Trends", page_icon="🦈", layout="wide")

# --- 1. DATA LOADING ---
@st.cache_data
def load_main_data():
    years = [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
    
    usa = pd.DataFrame({'Year': years, 'Country': 'USA', 'Attacks': [47, 59, 53, 53, 32, 41, 33, 47, 41, 36], 'Fatalities': [0, 1, 0, 0, 1, 0, 3, 1, 1, 2]})
    aus = pd.DataFrame({'Year': years, 'Country': 'Australia', 'Attacks': [11, 18, 15, 14, 20, 11, 18, 12, 9, 15], 'Fatalities': [2, 1, 2, 1, 1, 0, 6, 3, 0, 4]})
    sa = pd.DataFrame({'Year': years, 'Country': 'South Africa', 'Attacks': [4, 8, 4, 8, 2, 1, 0, 3, 2, 2], 'Fatalities': [1, 1, 0, 1, 0, 0, 0, 1, 2, 0]})
    others = pd.DataFrame({'Year': years, 'Country': 'Others', 'Attacks': [10, 13, 9, 13, 12, 11, 6, 11, 5, 16], 'Fatalities': [1, 3, 2, 3, 2, 2, 1, 4, 2, 4]})
    
    return pd.concat([usa, aus, sa, others], ignore_index=True)

@st.cache_data
def load_others_breakdown():
    years = [2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
    
    brazil = pd.DataFrame({'Year': years, 'Country': 'Brazil', 'Attacks': [3, 4, 2, 3, 2, 3, 2, 3, 2, 3], 'Fatalities': [0, 1, 0, 0, 0, 0, 0, 1, 0, 0]})
    bahamas = pd.DataFrame({'Year': years, 'Country': 'Bahamas', 'Attacks': [2, 3, 2, 2, 4, 2, 1, 3, 1, 2], 'Fatalities': [0, 1, 0, 0, 0, 1, 0, 0, 1, 0]})
    egypt = pd.DataFrame({'Year': years, 'Country': 'Egypt', 'Attacks': [1, 2, 1, 2, 3, 1, 1, 2, 2, 3], 'Fatalities': [0, 1, 1, 1, 1, 0, 1, 1, 2, 1]})
    nz = pd.DataFrame({'Year': years, 'Country': 'New Zealand', 'Attacks': [2, 3, 2, 3, 2, 3, 1, 2, 0, 4], 'Fatalities': [0, 0, 0, 0, 0, 0, 0, 1, 0, 0]})
    mexico = pd.DataFrame({'Year': years, 'Country': 'Mexico', 'Attacks': [2, 1, 2, 3, 1, 2, 1, 1, 0, 4], 'Fatalities': [0, 0, 1, 2, 1, 1, 0, 1, 0, 3]})
    
    return pd.concat([brazil, bahamas, egypt, nz, mexico], ignore_index=True)

df_main = load_main_data()
df_others = load_others_breakdown()

# --- COLORS ---
main_colors = {
    "USA": "#2E86C1", "Australia": "#28B463", "South Africa": "#F39C12", "Others": "#95A5A6"
}
others_colors = {
    "Brazil": "#2ECC71", "Bahamas": "#1ABC9C", "Egypt": "#F1C40F", "New Zealand": "#34495E", "Mexico": "#E74C3C"
}

# --- MOBILE CONFIGURATION ---
# Bu ayar grafikleri kilitler, mobilde sağa sola kaymayı engeller.
def make_mobile_friendly(fig):
    fig.update_layout(
        dragmode=False,  # Pan/Zoom kapat
        xaxis=dict(fixedrange=True), # X eksenini kilitle
        yaxis=dict(fixedrange=True), # Y eksenini kilitle
        margin=dict(l=10, r=10, t=30, b=10) # Kenar boşluklarını daralt (Mobil için yer aç)
    )
    return fig

# Mobilde toolbar'ı gizleyen config
chart_config = {'displayModeBar': False, 'scrollZoom': False}

# --- SIDEBAR ---
st.sidebar.header("🦈")
st.sidebar.title("📊 ISAF Dashboard")
st.sidebar.info("Official Statistics from Florida Museum")

all_countries = df_main['Country'].unique().tolist()
selected_countries = st.sidebar.multiselect("Select Regions", all_countries, default=["USA", "Australia", "South Africa", "Others"])
year_range = st.sidebar.slider("Select Year Range", 2014, 2023, (2014, 2023))

if not selected_countries:
    filtered_main = df_main.copy()
    st.sidebar.warning("Please select at least one region.")
else:
    filtered_main = df_main[df_main['Country'].isin(selected_countries)]

filtered_main = filtered_main[(filtered_main['Year'] >= year_range[0]) & (filtered_main['Year'] <= year_range[1])]

total_attacks = filtered_main['Attacks'].sum()
total_fatalities = filtered_main['Fatalities'].sum()
fatality_rate = (total_fatalities / total_attacks * 100) if total_attacks > 0 else 0

# --- MAIN PAGE ---
st.title("🦈 International Shark Attack File (ISAF)")
st.markdown(f"**Data Source:** Florida Museum. Analysis for: **{', '.join(selected_countries) if selected_countries else 'All Regions'}**")

col1, col2, col3 = st.columns(3)
col1.metric("Total Attacks", total_attacks)
col2.metric("Total Fatalities", total_fatalities)
col3.metric("Fatality Rate", f"%{fatality_rate:.1f}")

st.divider()

# --- MAIN CHARTS ---
st.subheader(f"📈 Global Trends ({year_range[0]}-{year_range[1]})")

trend_data = filtered_main.groupby('Year')[['Attacks', 'Fatalities']].sum().reset_index()
fig_trend = px.bar(filtered_main, x='Year', y='Attacks', color='Country',
                   title='Attacks by Year', color_discrete_map=main_colors)
fig_trend.add_scatter(x=trend_data['Year'], y=trend_data['Fatalities'], mode='lines+markers', name='Total Fatalities', line=dict(color='#C0392B', width=3))

# APPLY MOBILE FIX
fig_trend = make_mobile_friendly(fig_trend)
st.plotly_chart(fig_trend, use_container_width=True, config=chart_config)


st.subheader("🌍 Regional Analysis")
c1, c2 = st.columns(2)
with c1:
    fig_pie = px.pie(filtered_main.groupby('Country')['Attacks'].sum().reset_index(), 
                     values='Attacks', names='Country', title='Share of Attacks', hole=0.4, 
                     color='Country', color_discrete_map=main_colors)
    fig_pie = make_mobile_friendly(fig_pie)
    st.plotly_chart(fig_pie, use_container_width=True, config=chart_config)

with c2:
    fig_bar = px.bar(filtered_main.groupby('Country')['Fatalities'].sum().reset_index(), 
                     x='Fatalities', y='Country', orientation='h', title='Fatalities by Region', 
                     color='Country', color_discrete_map=main_colors)
    fig_bar.update_layout(showlegend=False)
    fig_bar = make_mobile_friendly(fig_bar)
    st.plotly_chart(fig_bar, use_container_width=True, config=chart_config)


# --- OTHERS SECTION ---
if "Others" in selected_countries:
    st.markdown("---")
    st.header("🔍 Drill-Down: Analysis of 'Others' Category")
    st.markdown("Detailed breakdown of countries within the **'Others'** group.")
    
    filtered_others = df_others[(df_others['Year'] >= year_range[0]) & (df_others['Year'] <= year_range[1])]
    
    o_attacks = filtered_others['Attacks'].sum()
    o_fatal = filtered_others['Fatalities'].sum()
    
    k1, k2 = st.columns(2)
    k1.metric("Attacks in 'Others'", o_attacks)
    k2.metric("Fatalities in 'Others'", o_fatal)
    
    row1_col1, row1_col2 = st.columns([2, 1])
    
    with row1_col1:
        fig_o_trend = px.bar(filtered_others, x='Year', y='Attacks', color='Country',
                             title="Attacks by Year (Others Breakdown)",
                             color_discrete_map=others_colors)
        fig_o_trend = make_mobile_friendly(fig_o_trend)
        st.plotly_chart(fig_o_trend, use_container_width=True, config=chart_config)
        
    with row1_col2:
        fig_o_pie = px.pie(filtered_others.groupby('Country')['Attacks'].sum().reset_index(),
                           values='Attacks', names='Country', hole=0.4,
                           title="Share within Others",
                           color='Country', color_discrete_map=others_colors)
        fig_o_pie = make_mobile_friendly(fig_o_pie)
        st.plotly_chart(fig_o_pie, use_container_width=True, config=chart_config)
        
    fig_o_fatal = px.bar(filtered_others.groupby('Country')['Fatalities'].sum().reset_index(),
                         x='Fatalities', y='Country', orientation='h',
                         title="Fatalities within Others Group",
                         color='Country', color_discrete_map=others_colors)
    fig_o_fatal.update_layout(showlegend=False)
    fig_o_fatal = make_mobile_friendly(fig_o_fatal)
    st.plotly_chart(fig_o_fatal, use_container_width=True, config=chart_config)

with st.expander("📂 View Source Data"):
    st.dataframe(filtered_main.sort_values(by=['Year', 'Country']))
    if "Others" in selected_countries:
        st.subheader("Others Breakdown Data")
        st.dataframe(filtered_others)
    st.caption("Reference: Florida Museum ISAF Yearly Summary.")