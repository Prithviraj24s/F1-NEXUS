import requests
import pandas as pd
import plotly.express as px
import streamlit as st


BASE_URL = "https://api.jolpi.ca/ergast/f1"

st.set_page_config(
    page_title="Driver Performance Analytics | F1 NEXUS",
    page_icon="🏎️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #05070D, #101827);
        color: #FFFFFF;
    }
    h1, h2, h3 {
        color: #FFFFFF !important;
        font-weight: 800;
    }
    div[data-testid="stMetric"] {
        background: #151E2E;
        border: 1px solid #26364D;
        padding: 16px;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=3600, show_spinner=False)
def load_season_race_results(season: int) -> pd.DataFrame:
    """Fetch all available Grand Prix race-result rows for one season."""
    url = f"{BASE_URL}/{season}/results/"
    response = requests.get(url, params={"limit": 1000}, timeout=(5, 25))
    response.raise_for_status()

    payload = response.json()
    races = (
        payload.get("MRData", {})
        .get("RaceTable", {})
        .get("Races", [])
    )

    rows = []
    for race in races:
        for result in race.get("Results", []):
            driver = result.get("Driver", {})
            constructor = result.get("Constructor", {})

            rows.append(
                {
                    "Round": int(race.get("round", 0)),
                    "Race": race.get("raceName", "Unknown"),
                    "Date": race.get("date", ""),
                    "Driver ID": driver.get("driverId", ""),
                    "Driver": (
                        f"{driver.get('givenName', '')} "
                        f"{driver.get('familyName', '')}"
                    ).strip(),
                    "Code": driver.get("code", ""),
                    "Team": constructor.get("name", "Unknown"),
                    "Grid": result.get("grid"),
                    "Position": result.get("position"),
                    "Points": result.get("points", 0),
                    "Status": result.get("status", "Unknown"),
                    "Laps": result.get("laps"),
                }
            )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    for column in ["Round", "Grid", "Position", "Points", "Laps"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Points"] = df["Points"].fillna(0.0)

    # "Finished" and statuses such as "+1 Lap" indicate a classified finish.
    # Other statuses are grouped as non-finishes for this dashboard.
    status = df["Status"].fillna("").astype(str)
    df["Finished"] = status.eq("Finished") | status.str.match(
        r"^\+\d+\s+Lap", case=False
    )
    df["Positions Gained"] = df["Grid"] - df["Position"]

    return df.sort_values(
        ["Round", "Position"], na_position="last"
    ).reset_index(drop=True)


@st.cache_data(show_spinner=False)
def build_driver_summary(results: pd.DataFrame) -> pd.DataFrame:
    """Aggregate race results into season-level driver metrics."""
    summary = (
        results.groupby(["Driver ID", "Driver", "Code"], dropna=False)
        .agg(
            Team=("Team", "last"),
            Starts=("Race", "count"),
            Points=("Points", "sum"),
            Wins=("Position", lambda values: int(values.eq(1).sum())),
            Podiums=("Position", lambda values: int(values.le(3).sum())),
            Top_10=("Position", lambda values: int(values.le(10).sum())),
            Average_Finish=("Position", "mean"),
            Average_Grid=("Grid", "mean"),
            Average_Positions_Gained=("Positions Gained", "mean"),
            Finishes=("Finished", "sum"),
        )
        .reset_index()
    )

    summary["Non-finishes"] = summary["Starts"] - summary["Finishes"]
    summary["Finish Rate (%)"] = (
        summary["Finishes"] / summary["Starts"] * 100
    )
    summary["Points per Start"] = summary["Points"] / summary["Starts"]

    return summary.sort_values(
        ["Points", "Wins", "Podiums"],
        ascending=[False, False, False],
    ).reset_index(drop=True)


# -----------------------------------------------------------------------------
# PAGE HEADER
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div style="background:linear-gradient(90deg,#101827,#170914);
                border-left:5px solid #00E5FF;padding:20px;
                border-radius:12px;margin-bottom:18px;">
        <div style="color:#00E5FF;letter-spacing:3px;font-size:12px;">
            MOTORSPORT DATA INTELLIGENCE
        </div>
        <h1 style="margin:5px 0;color:#FFFFFF;">
            🏎️ DRIVER PERFORMANCE ANALYTICS
        </h1>
        <div style="color:#AAB8CC;">
            Season performance • Race consistency • Championship metrics
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption(
    "Season-level analysis built from published Grand Prix race results. "
    "This page uses the public Jolpica F1 API and does not require FastF1 login."
)
st.divider()


# -----------------------------------------------------------------------------
# SEASON SELECTION AND DATA LOAD
# -----------------------------------------------------------------------------
st.subheader("📡 Season Data")
season_col, button_col = st.columns([1, 2])

with season_col:
    selected_season = st.selectbox(
        "Select F1 Season",
        [2026, 2025, 2024, 2023, 2022],
        index=0,
        key="driver_analytics_season",
    )

with button_col:
    st.write("")
    st.write("")
    load_clicked = st.button(
        "Load Driver Performance Data",
        type="primary",
        key="load_driver_performance_data",
    )

if load_clicked:
    try:
        with st.spinner(
            f"Retrieving {selected_season} race results from Jolpica..."
        ):
            season_results = load_season_race_results(selected_season)

        if season_results.empty:
            st.session_state.pop("driver_analytics_results", None)
            st.session_state.pop("driver_analytics_season_loaded", None)
            st.warning(
                f"No race-result data is currently available for {selected_season}."
            )
        else:
            st.session_state["driver_analytics_results"] = season_results
            st.session_state["driver_analytics_season_loaded"] = selected_season
            st.success(
                f"Loaded {len(season_results)} driver race-result records "
                f"from {season_results['Race'].nunique()} Grands Prix."
            )
    except requests.exceptions.Timeout:
        st.error("The Jolpica API request timed out. Please try again shortly.")
    except requests.exceptions.RequestException as error:
        st.error(f"Could not connect to the Jolpica API: {error}")
    except (KeyError, TypeError, ValueError) as error:
        st.error(f"The API returned data in an unexpected format: {error}")


loaded_season = st.session_state.get("driver_analytics_season_loaded")
if loaded_season != selected_season:
    st.info("Select a season and click **Load Driver Performance Data** to begin.")
    st.stop()

results = st.session_state.get("driver_analytics_results", pd.DataFrame())
if results.empty:
    st.warning("No race-result data is loaded yet.")
    st.stop()

summary = build_driver_summary(results)
if summary.empty:
    st.warning("No driver statistics could be calculated for this season.")
    st.stop()


# -----------------------------------------------------------------------------
# SEASON OVERVIEW
# -----------------------------------------------------------------------------
st.divider()
st.subheader("🏆 Season Performance Leaderboard")

leader_col1, leader_col2, leader_col3 = st.columns(3)
leader = summary.iloc[0]
leader_col1.metric("Championship Leader", leader["Driver"])
leader_col2.metric("Leader's Points", f"{leader['Points']:.0f}")
leader_col3.metric("Grands Prix with Results", f"{results['Race'].nunique()}")

leaderboard = summary[
    [
        "Driver", "Team", "Starts", "Points", "Wins", "Podiums",
        "Top_10", "Average_Finish", "Average_Positions_Gained",
        "Non-finishes", "Finish Rate (%)",
    ]
].rename(
    columns={
        "Top_10": "Top 10",
        "Average_Finish": "Avg Finish",
        "Average_Positions_Gained": "Avg Positions Gained",
    }
)

for column in ["Avg Finish", "Avg Positions Gained", "Finish Rate (%)"]:
    leaderboard[column] = leaderboard[column].round(2)

st.dataframe(
    leaderboard,
    use_container_width=True,
    hide_index=True,
)

points_chart = px.bar(
    summary.head(10).sort_values("Points"),
    x="Points",
    y="Driver",
    color="Team",
    orientation="h",
    title="Top 10 Drivers — Championship Points",
    template="plotly_dark",
)
points_chart.update_layout(
    height=480,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis_title="Championship Points",
    yaxis_title="Driver",
)
st.plotly_chart(points_chart, use_container_width=True)


# -----------------------------------------------------------------------------
# SELECTED DRIVER DEEP DIVE
# -----------------------------------------------------------------------------
st.divider()
st.subheader("🔎 Individual Driver Analysis")

id_to_name = dict(zip(summary["Driver ID"], summary["Driver"]))
driver_ids = summary["Driver ID"].tolist()
selected_driver_id = st.selectbox(
    "Select Driver",
    driver_ids,
    format_func=lambda driver_id: id_to_name.get(driver_id, driver_id),
    key="driver_analytics_selected_driver",
)

selected_stats = summary.loc[
    summary["Driver ID"] == selected_driver_id
].iloc[0]
driver_results = (
    results[results["Driver ID"] == selected_driver_id]
    .sort_values("Round")
    .copy()
)

st.markdown(f"### 📊 {selected_stats['Driver']} — {selected_season} Season")
metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric("Championship Points", f"{selected_stats['Points']:.0f}")
metric2.metric("Race Wins", f"{int(selected_stats['Wins'])}")
metric3.metric("Podiums", f"{int(selected_stats['Podiums'])}")
metric4.metric(
    "Average Finish",
    "N/A" if pd.isna(selected_stats["Average_Finish"])
    else f"P{selected_stats['Average_Finish']:.2f}",
)

metric5, metric6, metric7 = st.columns(3)
metric5.metric("Race Starts", f"{int(selected_stats['Starts'])}")
metric6.metric("Non-finishes", f"{int(selected_stats['Non-finishes'])}")
metric7.metric("Finish Rate", f"{selected_stats['Finish Rate (%)']:.1f}%")

chart_left, chart_right = st.columns(2)

with chart_left:
    driver_points_chart = px.bar(
        driver_results,
        x="Round",
        y="Points",
        hover_data=["Race", "Team", "Position", "Status"],
        title="Points Scored at Each Grand Prix",
        template="plotly_dark",
    )
    driver_points_chart.update_traces(marker_color="#00E5FF")
    driver_points_chart.update_layout(
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Championship Round",
        yaxis_title="Points",
    )
    st.plotly_chart(driver_points_chart, use_container_width=True)

with chart_right:
    finish_chart = px.line(
        driver_results,
        x="Round",
        y="Position",
        markers=True,
        hover_data=["Race", "Grid", "Status"],
        title="Race Finishing Position Progression",
        template="plotly_dark",
    )
    finish_chart.update_traces(
        line=dict(color="#FF3155", width=3),
        marker=dict(size=8),
    )
    finish_chart.update_yaxes(autorange="reversed", title="Finishing Position")
    finish_chart.update_layout(
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Championship Round",
    )
    st.plotly_chart(finish_chart, use_container_width=True)

st.markdown("### 🧾 Race-by-Race Record")
race_record = driver_results[
    ["Round", "Date", "Race", "Team", "Grid", "Position", "Points", "Status"]
].copy()
race_record["Date"] = race_record["Date"].dt.strftime("%d %b %Y")
race_record["Position"] = race_record["Position"].apply(
    lambda value: "—" if pd.isna(value) else f"P{int(value)}"
)
race_record["Grid"] = race_record["Grid"].apply(
    lambda value: "—" if pd.isna(value) else int(value)
)
st.dataframe(
    race_record,
    use_container_width=True,
    hide_index=True,
)

st.caption(
    "Data source: Jolpica F1 API (Ergast-compatible). Metrics are calculated "
    "from published Grand Prix race classifications. Sprint results and live "
    "telemetry are not included. A non-finish is inferred from the API status "
    "field; it is not a separate official classification."
)
