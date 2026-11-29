
import streamlit as st
import plotly.express as px

from utils.data_loader import (
    get_driver_standings,
    get_constructor_standings
)

st.set_page_config(
    page_title="Championship | F1 NEXUS",
    page_icon="🏆",
    layout="wide"
)

st.markdown(
    '<div style="background:linear-gradient(135deg,#101827,#07111F);'
    'border:1px solid #FF3155;border-radius:16px;padding:25px;'
    'text-align:center;box-shadow:0 0 20px rgba(255,49,85,0.15);">'
    '<h1 style="color:#FF3155;font-size:38px;">🏆 CHAMPIONSHIP CENTER</h1>'
    '<p style="color:#AAB8CC;letter-spacing:3px;">'
    'DRIVER & CONSTRUCTOR STANDINGS</p>'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

year = st.selectbox(
    "Select Season",
    [2024, 2025, 2026],
    index=1
)

if st.button("🔄 Load Championship"):
    try:
        with st.spinner("Loading championship data..."):

            drivers = get_driver_standings(year)
            teams = get_constructor_standings(year)

            if drivers.empty and teams.empty:
                st.warning("No championship data available.")
                st.stop()

            st.success(f"{year} Championship loaded!")

            if not drivers.empty:
                st.markdown(
    '<h2 style="color:#00E5FF;letter-spacing:2px;'
    'text-shadow:0 0 12px rgba(0,229,255,0.4);">'
    '🏎️ DRIVER CHAMPIONSHIP</h2>',
    unsafe_allow_html=True
)

                col1, col2, col3 = st.columns(3)

                leader = drivers.iloc[0]

                col1.metric(
                    "Championship Leader",
                    leader["Driver"]
                )

                col2.metric(
                    "Leader's Points",
                    leader["Points"]
                )

                col3.metric(
                    "Race Wins",
                    leader["Wins"]
                )

                st.dataframe(
                    drivers,
                    use_container_width=True,
                    hide_index=True
                )

                fig = px.bar(
                    drivers,
                    x="Driver",
                    y="Points",
                    color="Team",
                    title=f"{year} Driver Championship",
                    hover_data=["Wins", "Position"]
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            st.divider()

            if not teams.empty:
                st.markdown(
                    '<h2 style="color:#FF3155;letter-spacing:2px;'
                    'text-shadow:0 0 12px rgba(255,49,85,0.4);">'
                    '🏁 CONSTRUCTOR CHAMPIONSHIP</h2>',
                    unsafe_allow_html=True
                )

                st.dataframe(
                    teams,
                    use_container_width=True,
                    hide_index=True
                )

                fig2 = px.bar(
                    teams,
                    x="Team",
                    y="Points",
                    color="Team",
                    title=f"{year} Constructor Championship",
                    hover_data=["Wins", "Position"]
                )

                fig2.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E2E8F0"),
                    title=dict(font=dict(color="#FF3155", size=20)),
                    xaxis=dict(title="TEAM", showgrid=False),
                    yaxis=dict(
                        title="CHAMPIONSHIP POINTS",
                        gridcolor="rgba(255,49,85,0.12)"
                    )
                )

                fig2.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E2E8F0"),
                    title=dict(font=dict(color="#FF3155", size=20)),
                    xaxis=dict(title="FORMULA 1 TEAMS", showgrid=False),
                    yaxis=dict(
                        title="CHAMPIONSHIP POINTS",
                        gridcolor="rgba(255,49,85,0.15)"
                    )
                )

                st.plotly_chart(fig2, use_container_width=True)

    except Exception as e:
        st.error(f"Unable to load championship: {e}")
