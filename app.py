
import streamlit as st
import plotly.express as px

from utils.data_loader import (
    get_event_schedule,
    get_driver_standings,
    get_constructor_standings
)

from utils.style import apply_f1_style

st.set_page_config(
    page_title="F1 NEXUS | Command Center",
    page_icon="🏎️",
    layout="wide"
)

# Apply futuristic theme
apply_f1_style()



# ---------- FUTURISTIC F1 NEXUS HEADER ----------


st.markdown(
    '<div style="background:linear-gradient(135deg,#101827,#07111F);border:1px solid #00E5FF;border-radius:18px;padding:35px 20px;text-align:center;box-shadow:0 0 25px rgba(0,229,255,0.2);">'
    '<p style="color:#00E5FF;font-size:12px;letter-spacing:6px;font-weight:bold;">MOTORSPORT ANALYTICS SYSTEM</p>'
    '<h1 style="color:white;font-size:58px;font-weight:900;text-shadow:0 0 15px #00E5FF;">🏎️ F1 NEXUS</h1>'
    '<p style="color:#AAB8CC;font-size:15px;letter-spacing:3px;">THE ULTIMATE FORMULA 1 COMMAND CENTER</p>'
    '<p style="color:#FF3155;font-size:11px;letter-spacing:4px;font-weight:bold;">RACE DATA • PERFORMANCE • STRATEGY</p>'
    '</div>',
    unsafe_allow_html=True
)




# ---------- CLICKABLE SIDEBAR NAVIGATION ----------

st.sidebar.markdown("""
<h2 style="color:#00E5FF;">🏁 F1 NEXUS</h2>
<p style="color:#8293A9;">COMMAND CENTER v1.0</p>
""", unsafe_allow_html=True)

st.sidebar.divider()

st.sidebar.subheader("SYSTEM MODULES")

page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Home Dashboard",
        "🏎️ Race Explorer",
        "🏆 Championship",
        "🔧 Pit Stop Analyzer",
        "⚔️ Driver Comparison"
    ],
    label_visibility="collapsed"
)

if page == "🏎️ Race Explorer":
    st.switch_page("pages/1_Race_Explorer.py")

elif page == "🏆 Championship":
    st.switch_page("pages/2_Championship.py")

elif page == "🔧 Pit Stop Analyzer":
    st.switch_page("pages/3_Pit_Stop_Analyzer.py")

elif page == "⚔️ Driver Comparison":
    st.switch_page("pages/4_Driver_Comparison.py")
# ---------- SEASON ----------
st.title("📡 Season Overview")

year = st.selectbox(
    "SELECT RACING SEASON",
    [2024, 2025, 2026],
    index=2
)
st.markdown(
    f'<p style="color:#00E5FF;font-size:13px;letter-spacing:3px;font-weight:bold;">● {year} SEASON DATA ACTIVE</p>',
    unsafe_allow_html=True
)

try:
    with st.spinner("Connecting to F1 data systems..."):
        schedule = get_event_schedule(year)
        drivers = get_driver_standings(year)
        teams = get_constructor_standings(year)

    total_races = len(schedule)

    st.markdown(
        f"""
        <div style="background:#101827;border:1px solid #00E5FF55;
        border-radius:12px;padding:15px;margin:10px 0;">
            <span style="color:#AAB8CC;font-size:12px;letter-spacing:2px;">
                TOTAL SCHEDULED RACES
            </span>
            <h2 style="color:#00E5FF;margin:5px 0;">{total_races}</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.success(f"{year} season data connected")

    # ---------- METRICS ----------
    st.subheader("⚡ Championship Intelligence")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "RACING SEASON",
        str(year)
    )

    col2.metric(
        "SCHEDULED RACES",
        len(schedule)
    )

    if not drivers.empty:
        leader = drivers.iloc[0]

        col3.metric(
            "DRIVER LEADER",
            leader["Code"]
        )

        col4.metric(
            "CHAMPIONSHIP POINTS",
            leader["Points"]
        )
    else:
        col3.metric("DRIVER LEADER", "N/A")
        col4.metric("CHAMPIONSHIP POINTS", "N/A")

    st.divider()

    # ---------- DRIVER PERFORMANCE ----------
    if not drivers.empty:

        st.subheader("🏎️ Driver Performance Matrix")

        fig1 = px.bar(
            drivers.head(10),
            x="Driver",
            y="Points",
            color="Team",
            hover_data=["Wins", "Position"],
            template="plotly_dark",
            title=f"TOP 10 DRIVER PERFORMANCE — {year}",
            text="Points"
        )

        fig1.update_traces(
            marker_line_color="#00E5FF",
            marker_line_width=1,
            textposition="outside",
            textfont=dict(
                color="#FFFFFF",
                size=12
            )
        )

        fig1.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                family="Arial",
                size=13,
                color="#E2E8F0"
            ),
            title=dict(
                font=dict(
                    size=20,
                    color="#00E5FF"
                )
            ),
            xaxis=dict(
                title="DRIVER",
                showgrid=False,
                color="#AAB8CC"
            ),
            yaxis=dict(
                title="CHAMPIONSHIP POINTS",
                gridcolor="rgba(0,229,255,0.12)",
                color="#AAB8CC"
            ),
            margin=dict(l=20, r=20, t=60, b=40)
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

        with st.expander("VIEW COMPLETE DRIVER STANDINGS"):
            st.dataframe(
                drivers,
                use_container_width=True,
                hide_index=True
            )

    st.divider()

    # ---------- TEAM PERFORMANCE ----------
    if not teams.empty:

        st.subheader("🏁 Constructor Performance")

        fig2 = px.bar(
            teams,
            x="Team",
            y="Points",
            color="Team",
            hover_data=["Wins", "Position"],
            template="plotly_dark",
            title=f"CONSTRUCTOR CHAMPIONSHIP — {year}",
            text="Points"
        )

        fig2.update_traces(
            marker_line_color="#FF3155",
            marker_line_width=1,
            textposition="outside",
            textfont=dict(
                color="#FFFFFF",
                size=12
            )
        )

        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                family="Arial",
                size=13,
                color="#E2E8F0"
            ),
            title=dict(
                font=dict(
                    size=20,
                    color="#FF3155"
                )
            ),
            xaxis=dict(
                title="FORMULA 1 TEAMS",
                showgrid=False,
                color="#AAB8CC"
            ),
            yaxis=dict(
                title="CHAMPIONSHIP POINTS",
                gridcolor="rgba(255,49,85,0.15)",
                color="#AAB8CC"
            ),
            margin=dict(l=20, r=20, t=60, b=40)
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    # ---------- RACE CALENDAR ----------
    st.markdown(
    '<h2 style="color:#00E5FF;text-shadow:0 0 12px rgba(0,229,255,0.5);letter-spacing:2px;">🏁 RACE CALENDAR</h2>',
    unsafe_allow_html=True
    )

    st.dataframe(
    schedule,
    use_container_width=True,
    hide_index=True,
    column_config={
        "RoundNumber": st.column_config.NumberColumn(
            "ROUND",
            format="%d"
        ),
        "Country": st.column_config.TextColumn("COUNTRY"),
        "Location": st.column_config.TextColumn("CIRCUIT LOCATION"),
        "EventName": st.column_config.TextColumn("GRAND PRIX"),
        "EventDate": st.column_config.DateColumn(
            "RACE DATE",
            format="DD MMM YYYY"
        )
    }
)
    st.markdown(
        '<div style="background:linear-gradient(90deg,#101827,#0A1422);'
        'border:1px solid #00E5FF55;border-radius:12px;'
        'padding:15px 20px;margin-top:25px;">'
        '<span style="color:#00E5FF;font-weight:bold;letter-spacing:2px;">'
        '● SYSTEM ONLINE</span>'
        '<span style="color:#AAB8CC;float:right;">F1 NEXUS COMMAND CENTER</span>'
        '</div>',
        unsafe_allow_html=True
    )
    st.caption(
        "F1 NEXUS | Data powered by the Jolpica F1 API"
    )

except Exception as e:
    st.error(f"Dashboard connection error: {e}")
    st.info("Check your internet connection and try again.")
