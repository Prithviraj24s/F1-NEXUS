
import streamlit as st
import plotly.express as px

from utils.data_loader import get_event_schedule, get_pit_stops

st.set_page_config(
    page_title="Pit Stop Analyzer | F1 NEXUS",
    page_icon="🔧",
    layout="wide"
)

st.markdown(
    '<div style="background:linear-gradient(135deg,#101827,#07111F);'
    'border:1px solid #FF3155;border-radius:16px;padding:25px;'
    'text-align:center;box-shadow:0 0 20px rgba(255,49,85,0.15);">'
    '<h1 style="color:#FF3155;font-size:38px;">🔧 PIT STOP COMMAND CENTER</h1>'
    '<p style="color:#AAB8CC;letter-spacing:3px;">'
    'PIT CREW PERFORMANCE & RACE STRATEGY</p>'
    '</div>',
    unsafe_allow_html=True
)

st.divider()
st.markdown(
    '<h3 style="color:#00E5FF;letter-spacing:2px;">'
    '⚙️ PIT STOP CONTROL PANEL</h3>',
    unsafe_allow_html=True
)

year = st.selectbox(
    "Select Season",
    [2024, 2025, 2026],
    index=1
)

try:
    schedule = get_event_schedule(year)

    if schedule.empty:
        st.warning("No race calendar available.")
        st.stop()

    race_name = st.selectbox(
        "Select Grand Prix",
        schedule["EventName"].tolist()
    )

    selected_race = schedule[
        schedule["EventName"] == race_name
    ]

    round_number = int(
        selected_race.iloc[0]["RoundNumber"]
    )

    if st.button(
        "🔧 ANALYZE PIT STOPS",
        use_container_width=True
    ):

        with st.spinner("Loading pit stop data..."):
            pit_stops = get_pit_stops(year, round_number)

        if pit_stops.empty:
            st.warning(
                "No pit stop data available for this race."
            )
            st.stop()

        st.success(f"{race_name} pit stop data loaded!")

        st.markdown(
            '<h2 style="color:#00E5FF;letter-spacing:2px;'
            'text-shadow:0 0 12px rgba(0,229,255,0.4);">'
            '📊 PIT STOP OVERVIEW</h2>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Pit Stops", len(pit_stops))

        col2.metric(
            "Drivers",
            pit_stops["Driver"].nunique()
        )

        col3.metric(
            "Fastest Stop",
            f"{pit_stops['Duration'].min():.3f} sec"
        )

        st.divider()

        st.subheader("⏱️ Pit Stop Duration by Driver")

        fig = px.bar(
            pit_stops,
            x="Driver",
            y="Duration",
            color="Driver",
            hover_data=["Lap", "Stop"],
            title="Pit Stop Duration (Seconds)",
            labels={
                "Duration": "Duration (seconds)",
                "Driver": "Driver"
            }
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E2E8F0", family="Arial"),
            title=dict(font=dict(color="#00E5FF", size=20)),
            xaxis=dict(
                title="DRIVER",
                showgrid=False,
                color="#AAB8CC"
            ),
            yaxis=dict(
                title="PIT STOP DURATION (SECONDS)",
                gridcolor="rgba(0,229,255,0.12)",
                color="#AAB8CC"
            )
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📈 Pit Stops During the Race")

        fig2 = px.scatter(
            pit_stops,
            x="Lap",
            y="Duration",
            color="Driver",
            size="Duration",
            hover_data=["Stop"],
            title="Pit Stop Timing by Lap",
            labels={
                "Lap": "Race Lap",
                "Duration": "Duration (seconds)"
            }
        )

        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E2E8F0", family="Arial"),
            title=dict(font=dict(color="#FF3155", size=20)),
            xaxis=dict(
                title="RACE LAP",
                showgrid=False,
                color="#AAB8CC"
            ),
            yaxis=dict(
                title="PIT STOP DURATION (SECONDS)",
                gridcolor="rgba(255,49,85,0.15)",
                color="#AAB8CC"
            )
        )

        st.plotly_chart(fig2, use_container_width=True)

        st.markdown(
    '<h2 style="color:#00E5FF;letter-spacing:2px;'
    'text-shadow:0 0 12px rgba(0,229,255,0.4);">'
    '📋 COMPLETE PIT STOP DATA</h2>',
    unsafe_allow_html=True
)

        st.dataframe(
            pit_stops.sort_values(
                ["Driver", "Stop"]
            ),
            use_container_width=True,
            hide_index=True
        )

        csv = pit_stops.to_csv(index=False).encode("utf-8")

        st.download_button(
    "⬇️ DOWNLOAD PIT STOP REPORT",
            data=csv,
            file_name=f"{year}_{round_number}_pit_stops.csv",
            mime="text/csv"
        )

except Exception as e:
    st.error(f"Unable to load pit stop data: {e}")
