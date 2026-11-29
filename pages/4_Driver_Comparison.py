
import streamlit as st
import plotly.graph_objects as go

from utils.data_loader import get_driver_standings

st.set_page_config(
    page_title="Driver Comparison | F1 NEXUS",
    page_icon="⚔️",
    layout="wide"
)

st.markdown(
    '<div style="background:linear-gradient(135deg,#101827,#07111F);'
    'border:1px solid #00E5FF;border-radius:16px;padding:25px;'
    'text-align:center;box-shadow:0 0 20px rgba(0,229,255,0.15);">'
    '<h1 style="color:#00E5FF;font-size:38px;">⚔️ DRIVER BATTLE ARENA</h1>'
    '<p style="color:#AAB8CC;letter-spacing:3px;">'
    'FORMULA 1 HEAD-TO-HEAD PERFORMANCE</p>'
    '</div>',
    unsafe_allow_html=True
)

st.divider()
st.markdown(
    '<h3 style="color:#FF3155;letter-spacing:2px;">'
    '⚙️ DRIVER SELECTION CONTROL</h3>',
    unsafe_allow_html=True
)

year = st.selectbox(
    "Select Season",
    [2024, 2025, 2026],
    index=1
)

try:
    drivers = get_driver_standings(year)

    if drivers.empty:
        st.warning("No driver standings available.")
        st.stop()

    driver_names = drivers["Driver"].tolist()

    col1, col2 = st.columns(2)

    with col1:
        driver1 = st.selectbox(
            "Select Driver 1",
            driver_names,
            index=0
        )

    with col2:
        driver2 = st.selectbox(
            "Select Driver 2",
            driver_names,
            index=min(1, len(driver_names) - 1)
        )

    d1 = drivers[drivers["Driver"] == driver1].iloc[0]
    d2 = drivers[drivers["Driver"] == driver2].iloc[0]

    st.divider()

    st.markdown(
    '<h2 style="color:#00E5FF;letter-spacing:2px;'
    'text-shadow:0 0 12px rgba(0,229,255,0.4);">'
    '⚔️ HEAD-TO-HEAD COMPARISON</h2>',
    unsafe_allow_html=True
)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            driver1,
            f"{d1['Points']} pts",
            f"{int(d1['Wins'])} wins"
        )

    with c2:
        st.metric("Championship", f"{year}")

    with c3:
        st.metric(
            driver2,
            f"{d2['Points']} pts",
            f"{int(d2['Wins'])} wins"
        )

    st.divider()

    st.markdown(
    '<h2 style="color:#FF3155;letter-spacing:2px;'
    'text-shadow:0 0 12px rgba(255,49,85,0.4);">'
    '📊 PERFORMANCE COMPARISON</h2>',
    unsafe_allow_html=True
)

    categories = ["Points", "Wins", "Position"]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name=driver1,
        x=categories,
        y=[
            d1["Points"],
            d1["Wins"],
            1 / d1["Position"]
        ]
    ))

    fig.add_trace(go.Bar(
        name=driver2,
        x=categories,
        y=[
            d2["Points"],
            d2["Wins"],
            1 / d2["Position"]
        ]
    ))

    fig.data[0].marker.color = "#00E5FF"
    fig.data[1].marker.color = "#FF3155"

    fig.update_layout(
        barmode="group",
        title=dict(
            text="DRIVER PERFORMANCE",
            font=dict(size=22, color="#00E5FF")
        ),
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#E2E8F0",
            size=13
        ),
        xaxis=dict(
            title="PERFORMANCE METRICS",
            color="#AAB8CC",
            showgrid=False
        ),
        yaxis=dict(
            title="PERFORMANCE VALUE",
            color="#AAB8CC",
            gridcolor="rgba(0,229,255,0.12)"
        ),
        legend=dict(
            title="DRIVERS",
            font=dict(color="#FFFFFF")
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown(
    '<h2 style="color:#00E5FF;letter-spacing:2px;'
    'text-shadow:0 0 12px rgba(0,229,255,0.4);">'
    '📋 DRIVER STATISTICS</h2>',
    unsafe_allow_html=True
)

    comparison = {
        "Statistic": [
            "Team",
            "Championship Position",
            "Points",
            "Race Wins"
        ],
        driver1: [
            d1["Team"],
            int(d1["Position"]),
            d1["Points"],
            int(d1["Wins"])
        ],
        driver2: [
            d2["Team"],
            int(d2["Position"]),
            d2["Points"],
            int(d2["Wins"])
        ]
    }

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    if d1["Points"] > d2["Points"]:
        winner_text = f"🏆 {driver1} LEADS THE BATTLE!"
        winner_color = "#00E5FF"

    elif d2["Points"] > d1["Points"]:
        winner_text = f"🏆 {driver2} LEADS THE BATTLE!"
        winner_color = "#FF3155"

    else:
        winner_text = "⚔️ BOTH DRIVERS ARE LEVEL!"
        winner_color = "#FFFFFF"

    st.markdown(
        f'<div style="background:#101827;border:1px solid {winner_color};'
        f'border-radius:15px;padding:22px;text-align:center;'
        f'box-shadow:0 0 20px {winner_color}33;margin-top:20px;">'
        f'<h2 style="color:{winner_color};">{winner_text}</h2>'
        '</div>',
        unsafe_allow_html=True
    )

except Exception as e:
    st.error(f"Unable to compare drivers: {e}")
