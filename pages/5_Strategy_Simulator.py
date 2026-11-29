
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Strategy Simulator | F1 NEXUS",
    page_icon="🏁",
    layout="wide"
)
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080b12, #111827);
    color: #ffffff;
}

h1, h2, h3 {
    color: #ffffff !important;
    font-weight: 800;
}

div[data-testid="stMetric"] {
    background: #151e2e;
    border: 1px solid #26364d;
    padding: 18px;
    border-radius: 12px;
}

.stSelectbox, .stNumberInput {
    background: transparent;
}

hr {
    border-color: #26364d;
}
</style>
""", unsafe_allow_html=True)

st.title("🏁 F1 Strategy Simulator")
st.caption("Simulate tyre strategies and compare race performance")
st.markdown("""
<div style="
    background: linear-gradient(90deg, #151e2e, #202b40);
    border-left: 5px solid #e10600;
    padding: 18px;
    border-radius: 10px;
    margin-bottom: 20px;
">
    <h3 style="margin:0; color:#ffffff;">
        🏁 RACE ENGINEERING COMMAND CENTER
    </h3>
    <p style="margin:6px 0 0 0; color:#9ca3af;">
        Tyre strategy • Pit-stop analysis • Race simulation
    </p>
</div>
""", unsafe_allow_html=True)
st.markdown("### 📡 RACE OVERVIEW")

overview1, overview2, overview3 = st.columns(3)

with overview1:
    st.markdown("**🏁 SIMULATION MODE**")
    st.success("ACTIVE")

with overview2:
    st.markdown("**📊 DATA MODEL**")
    st.info("TYRE DEGRADATION")

with overview3:
    st.markdown("**⚙️ STRATEGY ENGINE**")
    st.success("READY")
st.divider()

st.subheader("⚙️ Race Configuration")

col1, col2, col3 = st.columns(3)

with col1:
    total_laps = st.number_input(
        "Total Race Laps",
        min_value=10,
        max_value=100,
        value=50
    )

with col2:
    pit_loss = st.number_input(
        "Pit Stop Time Loss (seconds)",
        min_value=10,
        max_value=40,
        value=22
    )

with col3:
    base_lap_time = st.number_input(
        "Base Lap Time (seconds)",
        min_value=60.0,
        max_value=150.0,
        value=90.0
    )

st.divider()

st.info("Race configuration is ready. Next, we will add tyre selection and strategy calculations.")

st.subheader("🛞 Tyre Configuration")

col1, col2 = st.columns(2)

with col1:
    first_tyre = st.selectbox(
        "Starting Tyre",
        ["Soft", "Medium", "Hard"]
    )

with col2:
    second_tyre = st.selectbox(
        "Second Stint Tyre",
        ["Soft", "Medium", "Hard"]
    )

st.write("### Selected Strategy")
st.write(f"Starting compound: **{first_tyre}**")
st.write(f"Second stint compound: **{second_tyre}**")

st.divider()
st.subheader("📊 Tyre Degradation Model")

# Simplified illustrative degradation rates (seconds per lap)
degradation = {
    "Soft": 0.12,
    "Medium": 0.08,
    "Hard": 0.05
}

# Simplified starting pace differences
pace_offset = {
    "Soft": 0.0,
    "Medium": 0.4,
    "Hard": 0.8
}
# Illustrative maximum tyre stint lengths
max_stint_laps = {
    "Soft": 18,
    "Medium": 28,
    "Hard": 38
}

def is_valid_strategy(tyres, stint_laps):
    """Check whether every tyre stint respects its estimated life limit."""

    if len(tyres) != len(stint_laps):
        return False

    for tyre, laps in zip(tyres, stint_laps):
        if laps <= 0 or laps > max_stint_laps[tyre]:
            return False

    return True

st.write("**Tyre degradation rates (illustrative):**")

for tyre, rate in degradation.items():
    st.write(f"{tyre}: +{rate:.2f} seconds per lap")

st.caption(
    "These are simplified example values, not measured data "
    "from an actual F1 race."
)

st.divider()
st.subheader("⏱️ Race Time Calculation")

pit_lap = st.slider(
    "Choose Pit Stop Lap",
    min_value=1,
    max_value=int(total_laps) - 1,
    value=int(total_laps) // 2
)

def calculate_stint_time(tyre, laps):
    total_time = 0

    for lap in range(laps):
        lap_time = (
            base_lap_time
            + pace_offset[tyre]
            + degradation[tyre] * lap
        )
        total_time += lap_time

    return total_time


first_stint_laps = pit_lap
second_stint_laps = int(total_laps) - pit_lap

first_stint_time = calculate_stint_time(
    first_tyre, first_stint_laps
)

second_stint_time = calculate_stint_time(
    second_tyre, second_stint_laps
)

total_race_time = (
    first_stint_time
    + second_stint_time
    + pit_loss
)

st.metric(
    "Estimated Total Race Time",
    f"{total_race_time / 60:.2f} minutes"
)

col1, col2, col3 = st.columns(3)

col1.metric("First Stint", f"{first_stint_laps} laps")
col2.metric("Second Stint", f"{second_stint_laps} laps")
col3.metric("Pit Stop Loss", f"{pit_loss} seconds")

st.divider()
st.subheader("⚔️ One-Stop vs Two-Stop Comparison")

third_tyre = st.selectbox(
    "Third Stint Tyre (Two-Stop Strategy)",
    ["Soft", "Medium", "Hard"]
)

pit1 = st.number_input(
    "First Pit Stop Lap (Two-Stop)",
    min_value=1,
    max_value=int(total_laps) - 2,
    value=int(total_laps) // 3
)

pit2 = st.number_input(
    "Second Pit Stop Lap (Two-Stop)",
    min_value=int(pit1) + 1,
    max_value=int(total_laps) - 1,
    value=max(int(pit1) + 1, (int(total_laps) * 2) // 3)
)

# Calculate two-stop race time
stint1 = int(pit1)
stint2 = int(pit2) - int(pit1)
stint3 = int(total_laps) - int(pit2)

two_stop_time = (
    calculate_stint_time(first_tyre, stint1)
    + calculate_stint_time(second_tyre, stint2)
    + calculate_stint_time(third_tyre, stint3)
    + (2 * pit_loss)
)

comparison = pd.DataFrame({
    "Strategy": ["One-Stop", "Two-Stop"],
    "Race Time (seconds)": [
        total_race_time,
        two_stop_time
    ]
})

st.write("### 🏁 Strategy Results")

col1, col2 = st.columns(2)

col1.metric(
    "One-Stop Time",
    f"{total_race_time / 60:.2f} min"
)

col2.metric(
    "Two-Stop Time",
    f"{two_stop_time / 60:.2f} min",
    delta=f"{(two_stop_time - total_race_time):+.1f} sec"
)

fig = px.bar(
    comparison,
    x="Strategy",
    y="Race Time (seconds)",
    color="Strategy",
    title="One-Stop vs Two-Stop Race Time"
)

st.plotly_chart(fig, use_container_width=True)


st.markdown("### 🏆 STRATEGY ENGINE VERDICT")

time_difference = abs(total_race_time - two_stop_time)

if total_race_time < two_stop_time:
    best_strategy = "ONE-STOP"
    st.success("🏆 ONE-STOP STRATEGY IS FASTER")
elif two_stop_time < total_race_time:
    best_strategy = "TWO-STOP"
    st.success("🏆 TWO-STOP STRATEGY IS FASTER")
else:
    best_strategy = "EQUAL"
    st.info("Both strategies have the same estimated race time.")

col1, col2 = st.columns(2)

col1.metric("Recommended Strategy", best_strategy)
col2.metric("Time Advantage", f"{time_difference:.2f} seconds")

st.caption(
    "Recommendation is based on the simplified tyre degradation model, "
    "not real-time F1 race data."
)


st.divider()
st.subheader("📉 Tyre Performance Over Race Laps")

lap_data = []

for tyre in ["Soft", "Medium", "Hard"]:
    for lap in range(1, int(total_laps) + 1):
        lap_time = (
            base_lap_time
            + pace_offset[tyre]
            + degradation[tyre] * (lap - 1)
        )

        lap_data.append({
            "Lap": lap,
            "Tyre": tyre,
            "Lap Time (seconds)": lap_time
        })

tyre_df = pd.DataFrame(lap_data)

fig = px.line(
    tyre_df,
    x="Lap",
    y="Lap Time (seconds)",
    color="Tyre",
    title="Tyre Degradation Comparison",
    markers=False
)

fig.update_layout(
    template="plotly_dark",
    xaxis_title="Race Lap",
    yaxis_title="Estimated Lap Time (seconds)"
)

st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Illustrative tyre degradation model. Actual F1 tyre performance "
    "depends on circuit, temperature, setup and driving conditions."
)

st.divider()
st.subheader("🤖 AUTOMATIC PIT-STOP OPTIMIZER")

if st.button("🚀 Find Best One-Stop Strategy"):
    optimization_results = []

    for lap in range(1, int(total_laps)):
        if (
            lap > max_stint_laps[first_tyre]
            or (int(total_laps) - lap) > max_stint_laps[second_tyre]
        ):
            continue
        first_time = calculate_stint_time(first_tyre, lap)
        second_time = calculate_stint_time(
            second_tyre,
            int(total_laps) - lap
        )

        race_time = first_time + second_time + pit_loss

        optimization_results.append({
            "Pit Stop Lap": lap,
            "Race Time (seconds)": race_time
        })

    results_df = pd.DataFrame(optimization_results)

    best_result = results_df.loc[
        results_df["Race Time (seconds)"].idxmin()
    ]

    st.success(
        f"🏆 Best pit stop: Lap {int(best_result['Pit Stop Lap'])}"
    )

    st.metric(
        "Optimized Race Time",
        f"{best_result['Race Time (seconds)'] / 60:.2f} minutes"
    )

    st.dataframe(
        results_df,
        use_container_width=True,
        hide_index=True
    )

st.divider()
st.subheader("🧠 TWO-STOP STRATEGY OPTIMIZER")

if st.button("🏁 Find Best Two-Stop Strategy"):

    best_time = float("inf")
    best_pits = None

    for lap1 in range(1, int(total_laps) - 1):
        for lap2 in range(lap1 + 1, int(total_laps)):
            if (
                lap1 > max_stint_laps[first_tyre]
                or (lap2 - lap1) > max_stint_laps[second_tyre]
                or (int(total_laps) - lap2) > max_stint_laps[third_tyre]
            ):
                continue

            time = (
                calculate_stint_time(first_tyre, lap1)
                + calculate_stint_time(
                    second_tyre, lap2 - lap1
                )
                + calculate_stint_time(
                    third_tyre, int(total_laps) - lap2
                )
                + (2 * pit_loss)
            )

            if time < best_time:
                best_time = time
                best_pits = (lap1, lap2)

    st.success("🏆 Best Two-Stop Strategy Found!")

    col1, col2, col3 = st.columns(3)

    col1.metric("First Pit Stop", f"Lap {best_pits[0]}")
    col2.metric("Second Pit Stop", f"Lap {best_pits[1]}")
    col3.metric("Estimated Race Time", f"{best_time / 60:.2f} min")

st.divider()
st.subheader("🏆 OVERALL STRATEGY RECOMMENDATION")

if st.button("🚀 Compare Optimized Strategies"):

    # Find best one-stop strategy
    one_stop_times = []

    for lap in range(1, int(total_laps)):
        stints = [
            lap,
            int(total_laps) - lap
        ]

        tyres = [first_tyre, second_tyre]

        if not is_valid_strategy(tyres, stints):
            continue

        race_time = (
            calculate_stint_time(first_tyre, lap)
            + calculate_stint_time(
                second_tyre,
                int(total_laps) - lap
            )
            + pit_loss
        )

        one_stop_times.append((race_time, lap))

    # Find best two-stop strategy
    two_stop_times = []

    for lap1 in range(1, int(total_laps) - 1):
        for lap2 in range(lap1 + 1, int(total_laps)):

            stints = [
                lap1,
                lap2 - lap1,
                int(total_laps) - lap2
            ]

            tyres = [
                first_tyre,
                second_tyre,
                third_tyre
            ]

            if not is_valid_strategy(tyres, stints):
                continue

            race_time = (
                calculate_stint_time(first_tyre, lap1)
                + calculate_stint_time(
                    second_tyre, lap2 - lap1
                )
                + calculate_stint_time(
                    third_tyre,
                    int(total_laps) - lap2
                )
                + (2 * pit_loss)
            )

            two_stop_times.append((race_time, lap1, lap2))

    # Get the best valid results
    best_one_stop = min(one_stop_times, default=None)
    best_two_stop = min(two_stop_times, default=None)

    if best_one_stop is None and best_two_stop is None:
        st.error(
            "No valid strategy found. Try different tyre compounds "
            "or increase the estimated tyre-life limits."
        )

    else:
        if best_one_stop is None:
            st.success("🏆 OPTIMAL STRATEGY: TWO-STOP")

        elif best_two_stop is None:
            st.success("🏆 OPTIMAL STRATEGY: ONE-STOP")

        elif best_one_stop[0] < best_two_stop[0]:
            st.success("🏆 OPTIMAL STRATEGY: ONE-STOP")

        else:
            st.success("🏆 OPTIMAL STRATEGY: TWO-STOP")

        col1, col2 = st.columns(2)

        if best_one_stop is not None:
            col1.metric(
                "Best One-Stop",
                f"{best_one_stop[0] / 60:.2f} min",
                f"Pit at Lap {best_one_stop[1]}"
            )
        else:
            col1.metric("Best One-Stop", "Not feasible")

        if best_two_stop is not None:
            col2.metric(
                "Best Two-Stop",
                f"{best_two_stop[0] / 60:.2f} min",
                f"Laps {best_two_stop[1]}, {best_two_stop[2]}"
            )
        else:
            col2.metric("Best Two-Stop", "Not feasible")

        # Build comparison chart using available strategies
        chart_data = []

        if best_one_stop is not None:
            chart_data.append({
                "Strategy": "One-Stop",
                "Race Time (minutes)": best_one_stop[0] / 60
            })

        if best_two_stop is not None:
            chart_data.append({
                "Strategy": "Two-Stop",
                "Race Time (minutes)": best_two_stop[0] / 60
            })

        comparison_df = pd.DataFrame(chart_data)

        fig = px.bar(
            comparison_df,
            x="Strategy",
            y="Race Time (minutes)",
            color="Strategy",
            title="Optimized Race Strategy Comparison",
            text_auto=".2f"
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(fig, use_container_width=True)
