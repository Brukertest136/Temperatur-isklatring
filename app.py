"""Streamlit web-app for temperaturdataviz fra Yr API."""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta, timezone
from io import BytesIO

from src.locations import LOCATIONS
from src.yr_client import fetch_location_forecast, filter_timeseries, parse_temperature_timeseries
from src.data_processor import build_dataframe, prepare_for_excel


def _hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def _rgb_to_hex(rgb_tuple):
    return '#{:02x}{:02x}{:02x}'.format(*rgb_tuple)


def _interpolate_color(temp, min_temp, max_temp, color_start, color_end):
    temp = max(min(temp, max_temp), min_temp)
    ratio = (temp - min_temp) / (max_temp - min_temp) if max_temp != min_temp else 0
    start_rgb = _hex_to_rgb(color_start)
    end_rgb = _hex_to_rgb(color_end)
    interp_rgb = tuple(
        int(start + (end - start) * ratio)
        for start, end in zip(start_rgb, end_rgb)
    )
    return _rgb_to_hex(interp_rgb)


def _get_text_color(hex_color):
    r, g, b = _hex_to_rgb(hex_color)
    brightness = r * 0.299 + g * 0.587 + b * 0.114
    return 'black' if brightness > 186 else 'white'


def temperature_color(val):
    if pd.isna(val):
        return ''
    if val >= 0:
        color = _interpolate_color(val, 0.0, 5.0, '#FFB6C6', '#8B0000')
    else:
        color = _interpolate_color(val, -20.0, -0.1, '#00008B', '#ADD8E6')
    return color


def style_temperature_cell(val):
    if pd.isna(val):
        return ''
    bg_color = temperature_color(val)
    fg_color = _get_text_color(bg_color)
    return f'background-color: {bg_color}; color: {fg_color};'

# Sidekonfigurasjon
st.set_page_config(
    page_title="Temperatur Tromsø",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styling
st.markdown("""
    <style>
    .main-title {
        text-align: center;
        color: #1f77b4;
    }
    </style>
    """, unsafe_allow_html=True)

st.markdown("<h1 class='main-title'>🌡️ Temperaturdata Tromsø</h1>", unsafe_allow_html=True)
st.markdown("Visualiser temperaturdata fra Yr med høydeinformasjon")

# ============ SIDEBAR KONTROLLER ============
st.sidebar.header("⚙️ Innstillinger")

# Lokasjoner
location_names = [loc["name"] for loc in LOCATIONS]
selected_locations = st.sidebar.multiselect(
    "📍 Velg lokasjoner:",
    location_names,
    default=location_names,
    help="Hvilket område vil du se temperaturdata for?"
)

# Tidsperiode
col1, col2 = st.sidebar.columns(2)
with col1:
    past_days = st.number_input(
        "📅 Dager tilbake:",
        min_value=0,
        max_value=10,
        value=3
    )
with col2:
    future_days = st.number_input(
        "📅 Dager fremover:",
        min_value=0,
        max_value=10,
        value=3
    )

# Høyder
altitude_options = list(range(0, 1001, 100))
heights = st.sidebar.multiselect(
    "🏔️ Høyder (moh):",
    altitude_options,
    default=altitude_options,
    help="Hvilke høyder vil du se?"
)

# Hent data knapp
fetch_button = st.sidebar.button(
    "🔄 Hent Temperaturdata",
    type="primary",
    use_container_width=True
)

st.sidebar.markdown("---")
st.sidebar.info("""
**📊 Om appen:**
- Data fra Yr Location Forecast API
- Oppdateres hver 3. time
- Fargegradient viser temperaturintensitet
- Kan lastes ned som CSV eller Excel
""")

# ============ DATA HENTING ============
if fetch_button:
    st.session_state.data_loaded = True

if st.session_state.get("data_loaded", False):
    with st.spinner("🔄 Henter temperaturdata fra Yr..."):
        try:
            now = datetime.now(timezone.utc)
            start_time = now - timedelta(days=past_days)
            end_time = now + timedelta(days=future_days)
            
            rows = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            selected_locs = [loc for loc in LOCATIONS if loc["name"] in selected_locations]
            total_requests = len(selected_locs) * len(heights)
            completed = 0
            
            for location in selected_locs:
                for altitude in heights:
                    try:
                        raw_data = fetch_location_forecast(
                            location["latitude"],
                            location["longitude"],
                            altitude
                        )
                        timeseries = parse_temperature_timeseries(raw_data)
                        filtered = filter_timeseries(timeseries, start_time, end_time, 3)
                        
                        for entry in filtered:
                            rows.append({
                                "location_name": location["name"],
                                "latitude": location["latitude"],
                                "longitude": location["longitude"],
                                "altitude": altitude,
                                "time": entry["time"],
                                "temperature": entry["temperature"],
                            })
                    except Exception as e:
                        st.warning(f"⚠️ Feil for {location['name']} ({altitude}m)")
                    
                    completed += 1
                    progress_bar.progress(completed / total_requests)
                    status_text.text(f"Henter: {completed}/{total_requests}")
            
            progress_bar.empty()
            status_text.empty()
            
            if rows:
                df = build_dataframe(rows)
                st.session_state.df = df
                st.success(f"✅ Hentet {len(df)} datapunkter")
            else:
                st.error("❌ Ingen data hentet")
                
        except Exception as e:
            st.error(f"❌ Feil: {e}")

# ============ VIS DATA ============
if st.session_state.get("df") is not None:
    df = st.session_state.df
    
    # Statistikk
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🌡️ Min", f"{df['temperature'].min():.2f}°C")
    with col2:
        st.metric("🔥 Max", f"{df['temperature'].max():.2f}°C")
    with col3:
        st.metric("📊 Snitt", f"{df['temperature'].mean():.2f}°C")
    with col4:
        st.metric("📈 Datapunkter", f"{len(df)}")
    
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Grafer", "📋 Oversikt", "📊 Tabell", "💾 Last ned"])
    
    with tab1:
        st.subheader("Temperaturgrafer")
        
        # Graf 1: Temperatur over tid per lokasjon (aggregert)
        # Aggreger temperatur per tidspunkt per lokasjon (gjennomsnitt over høyder)
        agg_df = df.groupby(["time", "location_name"])["temperature"].mean().reset_index()
        
        fig1 = px.line(
            agg_df,
            x="time",
            y="temperature",
            color="location_name",
            title="Temperatur over tid (per lokasjon)",
            labels={"temperature": "Temperatur (°C)", "time": "Tid", "location_name": "Lokasjon"},
            height=450,
            markers=False
        )
        fig1.update_layout(hovermode="x unified")
        fig1.update_yaxes(zeroline=True, zerolinewidth=2, zerolinecolor="black")
        fig1.add_hline(
            y=0,
            line_dash="dash",
            line_color="black",
            annotation_text="0°C / Frysepunkt",
            annotation_position="bottom right",
            annotation_font_size=12,
        )
        st.plotly_chart(fig1, use_container_width=True)
        st.info("Grafen viser gjennomsnittstemperatur for valgt lokasjon og valgte høyder")
    
    with tab2:
        st.subheader("Temperaturoversikt (kompakt)")
        
        # Pivot tabell: hver høyde blir en kolonne
        pivot_df = df.copy()
        pivot_df["time_str"] = pivot_df["time"].dt.strftime("%Y-%m-%d %H:%M")
        
        # Lag pivot-tabell
        pivot_table = pivot_df.pivot_table(
            index=["time_str", "location_name"],
            columns="altitude",
            values="temperature",
            aggfunc="first"
        ).reset_index()
        
        # Rename kolonnene for klarhet
        pivot_table.columns.name = None
        rename_map = {
            "time_str": "Tid",
            "location_name": "Lokasjon"
        }
        for col in pivot_table.columns:
            if isinstance(col, int):
                rename_map[col] = f"{col}m"
        pivot_table = pivot_table.rename(columns=rename_map)
        
        # Formatér temperatur-kolonnene og finn alle høydekolonner dynamisk
        temp_cols = [col for col in pivot_table.columns if isinstance(col, str) and col.endswith("m")]
        for col in temp_cols:
            pivot_table[col] = pivot_table[col].round(2)

        styled_pivot = (
            pivot_table.style
            .format({col: "{:.2f}°C" for col in temp_cols})
            .apply(lambda col: [style_temperature_cell(v) for v in col], subset=temp_cols)
        )

        st.dataframe(
            styled_pivot,
            use_container_width=True,
            height=420
        )
        
        st.info("💡 Tip: Her ser du alle høyder for hver tid/lokasjon ved siden av hverandre")
    
    with tab3:
        st.subheader("Temperaturdata")
        
        # Formatert tabell
        display_df = df.copy()
        display_df["time"] = display_df["time"].dt.strftime("%Y-%m-%d %H:%M")
        display_df = display_df[["time", "location_name", "altitude", "temperature"]]

        styled_table = (
            display_df.style
            .format({"temperature": "{:.2f}°C"})
            .apply(lambda col: [style_temperature_cell(v) for v in col], subset=["temperature"])
        )
        
        st.dataframe(
            styled_table,
            use_container_width=True,
            height=420
        )
    
    with tab4:
        st.subheader("Last ned data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV
            csv_data = df.copy()
            csv_data["time"] = csv_data["time"].dt.strftime("%Y-%m-%d %H:%M:%S%z")
            csv_string = csv_data.to_csv(index=False)
            
            st.download_button(
                label="📥 Last ned som CSV",
                data=csv_string,
                file_name=f"temperatur_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            # Excel
            excel_df = prepare_for_excel(df)
            buffer = BytesIO()
            
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                excel_df.to_excel(writer, sheet_name='Temperaturdata', index=False)
            
            buffer.seek(0)
            
            st.download_button(
                label="📥 Last ned som Excel",
                data=buffer,
                file_name=f"temperatur_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

else:
    st.info("👈 Juster innstillinger og klikk '🔄 Hent Temperaturdata' for å starte")

st.markdown("---")
st.markdown(f"<p style='text-align: center; color: #888; font-size: 12px;'>🌦️ Data fra Yr Location Forecast 2.0 • Sist oppdatert: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>", unsafe_allow_html=True)
