
import streamlit as st
import plotly.express as px

from utils.data_loader import (
    get_event_schedule,
    get_race_results
)

st.set_page_config(
    page_title="Race Explorer | F1 NEXUS",
    page_icon="🏎️",
    layout="wide"
)

st.markdown(
    '<div style="background:linear-gradient(135deg,#101827,#07111F);'
    'border:1px solid #00E5FF;border-radius:16px;padding:25px;'
    'text-align:center;box-shadow:0 0 20px rgba(0,229,255,0.15);">'
    '<h1 style="color:#00E5FF;font-size:38px;">🏁 RACE EXPLORER</h1>'
    '<p style="color:#AAB8CC;letter-spacing:3px;">'
    'FORMULA 1 RACE DATA CENTER</p>'
    '</div>',
    unsafe_allow_html=True
)

st.divider()
st.markdown(
    '<h3 style="color:#00E5FF;letter-spacing:2px;">'
    '⚙️ RACE CONTROL PANEL</h3>',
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
        st.warning("No race calendar available for this season.")
        st.stop()

    race_options = schedule["EventName"].tolist()

    race_name = st.selectbox(
        "Select Grand Prix",
        race_options
    )

    selected_race = schedule[
        schedule["EventName"] == race_name
    ]

    round_number = int(
        selected_race.iloc[0]["RoundNumber"]
    )

    st.write(
        f"**Location:** {selected_race.iloc[0]['Location']}, "
        f"{selected_race.iloc[0]['Country']}"
    )

    if st.button(
    "🏎️ LOAD RACE RESULTS",
    use_container_width=True
):
        with st.spinner("Fetching race results..."):

            results = get_race_results(
                year,
                round_number
            )

            if results.empty:
                st.warning(
                    "Results are not available yet for this race."
                )
                st.stop()

            st.success(f"{race_name} results loaded!")

            st.markdown(
    '<h2 style="color:#00E5FF;letter-spacing:2px;'
    'text-shadow:0 0 12px rgba(0,229,255,0.4);">'
    '🏆 RACE RESULTS</h2>',
    unsafe_allow_html=True
)

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )

            st.markdown(
    '<h2 style="color:#FF3155;letter-spacing:2px;'
    'text-shadow:0 0 12px rgba(255,49,85,0.4);">'
    '📊 CHAMPIONSHIP POINTS</h2>',
    unsafe_allow_html=True
)

            chart_data = results.copy()
            chart_data["Points"] = chart_data["Points"].astype(float)

            fig = px.bar(
                chart_data,
                x="Driver",
                y="Points",
                color="Team",
                hover_data=["FullName", "Position"],
                title=f"{race_name} - Points by Driver",
                labels={
                    "Driver": "Driver",
                    "Points": "Points"
                }
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(
                    family="Arial",
                    size=13,
                    color="#E2E8F0"
                ),
                title=dict(
                    font=dict(size=20, color="#00E5FF")
                ),
                xaxis=dict(
                    title="DRIVER",
                    showgrid=False,
                    color="#AAB8CC"
                ),
                yaxis=dict(
                    title="RACE POINTS",
                    gridcolor="rgba(0,229,255,0.12)",
                    color="#AAB8CC"
                ),
                margin=dict(l=20, r=20, t=60, b=40)
            )

            st.plotly_chart(fig, use_container_width=True)

            csv = results.to_csv(index=False).encode("utf-8")

            st.download_button(
                "⬇️ Download Race Results",
                data=csv,
                file_name=f"{year}_{round_number}_results.csv",
                mime="text/csv"
            )

except Exception as e:
    st.error(f"Unable to load data: {e}")

