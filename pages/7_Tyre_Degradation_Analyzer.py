import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(
    page_title="Tyre Degradation Analyzer | F1 NEXUS",
    page_icon="🏎️",
    layout="wide"
)

st.title("🏎️ Tyre Degradation Analyzer")
st.caption("Analyze tyre performance and degradation across race laps")

st.divider()
st.subheader("Tyre Configuration")

col1, col2, col3 = st.columns(3)

with col1:
    tyre = st.selectbox(
        "Select Tyre Compound",
        ["SOFT", "MEDIUM", "HARD"]
    )

with col2:
    total_laps = st.slider(
        "Number of Laps",
        min_value=10,
        max_value=70,
        value=30
    )

with col3:
    starting_pace = st.number_input(
        "Starting Lap Time (seconds)",
        min_value=60.0,
        max_value=150.0,
        value=90.0,
        step=0.1
    )
    st.divider()
st.subheader("Tyre Degradation Model")

degradation_rates = {
    "SOFT": 0.085,
    "MEDIUM": 0.055,
    "HARD": 0.035
}

degradation = degradation_rates[tyre]

laps = np.arange(1, total_laps + 1)

lap_times = (
    starting_pace
    + degradation * (laps - 1)
    + 0.08 * np.sin(laps / 3)
)

df = pd.DataFrame({
    "Lap": laps,
    "Lap Time": lap_times,
    "Tyre": tyre
})

st.success(f"Simulation generated for {tyre} tyres.")
st.divider()
st.subheader("Lap Time Degradation")

fig = px.line(
    df,
    x="Lap",
    y="Lap Time",
    title=f"{tyre} Tyre Performance Across Laps",
    markers=True,
    template="plotly_dark"
)

fig.update_traces(
    line=dict(color="#00E5FF", width=3)
)

fig.update_layout(
    height=500,
    xaxis_title="Lap Number",
    yaxis_title="Lap Time (seconds)"
)

st.plotly_chart(fig, use_container_width=True)
st.divider()
st.subheader("Performance Metrics")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Starting Lap Time",
        f"{lap_times[0]:.2f} sec"
    )

with col2:
    st.metric(
        "Final Lap Time",
        f"{lap_times[-1]:.2f} sec",
        f"+{lap_times[-1] - lap_times[0]:.2f} sec"
    )

with col3:
    st.metric(
        "Average Lap Time",
        f"{np.mean(lap_times):.2f} sec"
    )
    st.divider()
st.subheader("Tyre Compound Comparison")

comparison = []

for compound, rate in degradation_rates.items():
    times = (
        starting_pace
        + rate * (laps - 1)
        + 0.08 * np.sin(laps / 3)
    )

    comparison.append({
        "Lap": laps,
        "Lap Time": times,
        "Compound": compound
    })

comparison_df = pd.concat([
    pd.DataFrame(item)
    for item in comparison
], ignore_index=True)

comparison_fig = px.line(
    comparison_df,
    x="Lap",
    y="Lap Time",
    color="Compound",
    title="Soft vs Medium vs Hard",
    markers=True,
    template="plotly_dark"
)

comparison_fig.update_layout(height=500)

st.plotly_chart(
    comparison_fig,
    use_container_width=True
)