import time

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from utils.data_loader import get_event_schedule


# -----------------------------------------------------------------------------
# Page configuration and styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Advanced Lap Time Analysis | F1 NEXUS",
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

    hr {
        border-color: #26364D;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🏎️ Advanced Lap Time Analysis")
st.caption("Explore fastest laps, driver consistency and race performance")
st.divider()

st.info(
    "This page uses publicly available race lap timings from the Jolpica-F1 API. "
    "It does not use FastF1 or request an F1TV login. This version analyses "
    "**Race (R) lap times only**; qualifying and practice lap-by-lap data are "
    "not included in this endpoint."
)


# -----------------------------------------------------------------------------
# Jolpica API helpers
# -----------------------------------------------------------------------------
JOLPICA_BASE_URL = "https://api.jolpi.ca/ergast/f1"
JOLPICA_HEADERS = {
    "User-Agent": "F1-NEXUS/1.0 Python requests",
    "Accept": "application/json",
}


def parse_lap_time_to_seconds(value):
    """Convert a Jolpica lap time such as '1:24.350' to seconds."""
    if value is None:
        return None

    value = str(value).strip()
    if not value:
        return None

    try:
        if ":" in value:
            minutes, seconds = value.split(":", 1)
            return int(minutes) * 60 + float(seconds)
        return float(value)
    except (TypeError, ValueError):
        return None


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def fetch_jolpica_race_laps(year, round_number):
    """Fetch all lap timings for one race, using Jolpica pagination.

    Jolpica returns a maximum of 100 records per page. The response's MRData
    fields provide the total record count and page size. Successful results are
    cached for six hours to avoid downloading the same race on every rerun.
    """
    url = (
        f"{JOLPICA_BASE_URL}/"
        f"{int(year)}/{int(round_number)}/laps.json"
    )
    page_size = 100
    offset = 0
    total_records = None
    records = []

    with requests.Session() as session:
        session.headers.update(JOLPICA_HEADERS)

        while total_records is None or offset < total_records:
            try:
                response = session.get(
                    url,
                    params={"limit": page_size, "offset": offset},
                    timeout=(5, 20),
                )
            except requests.RequestException as exc:
                raise RuntimeError(
                    "Could not connect to the Jolpica-F1 API. "
                    "Check your internet connection and try again."
                ) from exc

            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After", "a short while")
                raise RuntimeError(
                    "The Jolpica API rate limit has been reached. "
                    f"Please wait {retry_after} seconds (or a few minutes) "
                    "before trying again."
                )

            try:
                response.raise_for_status()
                payload = response.json()
            except (requests.RequestException, ValueError) as exc:
                raise RuntimeError(
                    f"The Jolpica API returned an invalid response: {exc}"
                ) from exc

            mr_data = payload.get("MRData", {})
            if total_records is None:
                try:
                    total_records = int(mr_data.get("total", 0))
                except (TypeError, ValueError):
                    total_records = 0

            race_table = mr_data.get("RaceTable", {})
            races = race_table.get("Races", [])
            if not races:
                break

            page_rows_found = 0
            for race in races:
                lap_entries = race.get("Laps", race.get("laps", []))

                for lap_entry in lap_entries:
                    lap_number = lap_entry.get("number")
                    timings = lap_entry.get("Timings", lap_entry.get("timings", []))

                    for timing in timings:
                        lap_seconds = parse_lap_time_to_seconds(
                            timing.get("time")
                        )
                        if lap_seconds is None:
                            continue

                        records.append(
                            {
                                "LapNumber": pd.to_numeric(
                                    lap_number, errors="coerce"
                                ),
                                "DriverId": timing.get("driverId", ""),
                                "PositionOnLap": pd.to_numeric(
                                    timing.get("position"), errors="coerce"
                                ),
                                "LapTime": timing.get("time", ""),
                                "LapTimeSeconds": lap_seconds,
                            }
                        )
                        page_rows_found += 1

            if total_records <= 0:
                break

            response_page_size = mr_data.get("limit", page_size)
            try:
                response_page_size = int(response_page_size)
            except (TypeError, ValueError):
                response_page_size = page_size

            if response_page_size <= 0:
                break

            offset += response_page_size

            # Avoid sending requests faster than Jolpica's published burst limit.
            if offset < total_records:
                time.sleep(0.27)

            # A defensive stop in case the API returns an empty page unexpectedly.
            if page_rows_found == 0:
                break

    return pd.DataFrame(records)


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def fetch_race_driver_details(year, round_number):
    """Fetch driver/team labels for the selected race."""
    url = (
        f"{JOLPICA_BASE_URL}/"
        f"{int(year)}/{int(round_number)}/results.json"
    )

    try:
        response = requests.get(
            url,
            params={"limit": 100, "offset": 0},
            headers=JOLPICA_HEADERS,
            timeout=(5, 20),
        )
        if response.status_code == 429:
            return {}
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError):
        # Lap analysis can still work using driver IDs if result labels fail.
        return {}

    race_table = payload.get("MRData", {}).get("RaceTable", {})
    races = race_table.get("Races", [])
    if not races:
        return {}

    driver_details = {}
    for result in races[0].get("Results", []):
        driver = result.get("Driver", {})
        constructor = result.get("Constructor", {})
        driver_id = driver.get("driverId")
        if not driver_id:
            continue

        given_name = driver.get("givenName", "")
        family_name = driver.get("familyName", "")
        full_name = f"{given_name} {family_name}".strip()
        code = driver.get("code") or driver_id.upper()

        driver_details[driver_id] = {
            "Driver": f"{code} — {full_name}" if full_name else code,
            "Team": constructor.get("name", "Not available"),
        }

    return driver_details


def prepare_lap_dataframe(raw_laps, driver_details):
    """Clean raw API records and add readable driver/team labels."""
    if raw_laps.empty:
        return pd.DataFrame()

    laps = raw_laps.copy()
    laps["LapNumber"] = pd.to_numeric(laps["LapNumber"], errors="coerce")
    laps["LapTimeSeconds"] = pd.to_numeric(
        laps["LapTimeSeconds"], errors="coerce"
    )
    laps["PositionOnLap"] = pd.to_numeric(
        laps["PositionOnLap"], errors="coerce"
    )
    laps = laps.dropna(subset=["LapNumber", "LapTimeSeconds"])
    laps = laps[laps["LapTimeSeconds"] > 0]

    if laps.empty:
        return pd.DataFrame()

    def display_driver(driver_id):
        details = driver_details.get(driver_id, {})
        return details.get("Driver", str(driver_id).replace("_", " ").title())

    def display_team(driver_id):
        details = driver_details.get(driver_id, {})
        return details.get("Team", "Not available")

    laps["Driver"] = laps["DriverId"].apply(display_driver)
    laps["Team"] = laps["DriverId"].apply(display_team)

    # Protect the table and metrics from duplicate API rows.
    laps = laps.drop_duplicates(subset=["DriverId", "LapNumber"])
    laps = laps.sort_values(["Driver", "LapNumber"]).reset_index(drop=True)

    return laps


# -----------------------------------------------------------------------------
# Race calendar selection
# -----------------------------------------------------------------------------
st.subheader("📅 Race Selection")

selected_year = st.selectbox(
    "Select F1 Season",
    [2026, 2025, 2024],
    index=0,
    key="advanced_lap_season",
)

if st.button("Load Race Calendar", key="advanced_lap_load_calendar"):
    try:
        with st.spinner(f"Loading the {selected_year} race calendar..."):
            schedule = get_event_schedule(selected_year)

        if schedule is None or schedule.empty:
            st.session_state.pop("advanced_lap_races", None)
            st.warning("No races were found for this season.")
        else:
            required_columns = {"EventName", "RoundNumber"}
            missing_columns = required_columns.difference(schedule.columns)
            if missing_columns:
                st.error(
                    "The race calendar is missing required columns: "
                    + ", ".join(sorted(missing_columns))
                )
            else:
                st.session_state["advanced_lap_races"] = schedule.copy()
                st.session_state["advanced_lap_year"] = selected_year
                st.session_state.pop("advanced_lap_data", None)
                st.session_state.pop("advanced_lap_race_key", None)
                st.session_state.pop("advanced_lap_selected_driver", None)
                st.success("Race calendar loaded successfully!")

    except Exception as exc:
        st.error(f"Could not load the race calendar: {exc}")


schedule_is_ready = (
    "advanced_lap_races" in st.session_state
    and st.session_state.get("advanced_lap_year") == selected_year
    and not st.session_state["advanced_lap_races"].empty
)

if schedule_is_ready:
    schedule = st.session_state["advanced_lap_races"]

    race_names = schedule["EventName"].dropna().astype(str).tolist()
    if race_names:
        selected_race = st.selectbox(
            "Select Grand Prix",
            race_names,
            key="advanced_lap_selected_race",
        )

        selected_event = schedule[
            schedule["EventName"].astype(str) == selected_race
        ].iloc[0]

        round_number = int(selected_event["RoundNumber"])
        location = selected_event.get("Location", "Not available")

        info_col1, info_col2 = st.columns(2)
        info_col1.metric("Round", str(round_number))
        info_col2.metric("Location", str(location))

        st.caption("Session: Race (R)")
        st.divider()

        if st.button(
            "📊 Analyze Race Lap Times",
            key="advanced_lap_analyze_button",
            type="primary",
        ):
            try:
                with st.spinner(
                    "Fetching race lap timings from Jolpica-F1... "
                    "The first download is cached for future visits."
                ):
                    raw_laps = fetch_jolpica_race_laps(
                        selected_year, round_number
                    )

                    if raw_laps.empty:
                        st.session_state.pop("advanced_lap_data", None)
                        st.session_state.pop("advanced_lap_race_key", None)
                    else:
                        driver_details = fetch_race_driver_details(
                            selected_year, round_number
                        )
                        lap_data = prepare_lap_dataframe(
                            raw_laps, driver_details
                        )
                        st.session_state["advanced_lap_data"] = lap_data
                        st.session_state["advanced_lap_race_key"] = (
                            selected_year,
                            round_number,
                        )
                        st.session_state.pop(
                            "advanced_lap_selected_driver", None
                        )

                if raw_laps.empty:
                    st.warning(
                        "No lap timing data is available for this race. "
                        "The event may not have taken place yet, or the "
                        "timing data may not be available in the archive."
                    )
                elif lap_data.empty:
                    st.warning(
                        "The API returned data, but no usable lap times "
                        "could be prepared for analysis."
                    )
                else:
                    st.success(
                        f"Loaded {len(lap_data):,} driver lap records "
                        "successfully!"
                    )

            except Exception as exc:
                st.error(f"Could not load race lap times: {exc}")

    else:
        st.warning("The selected season has no race names in its calendar.")

else:
    st.caption("Load a race calendar to choose a Grand Prix and analyse its laps.")


# -----------------------------------------------------------------------------
# Lap-time analysis display
# -----------------------------------------------------------------------------
analysis_matches_selection = False
if "advanced_lap_race_key" in st.session_state:
    current_race_name = st.session_state.get("advanced_lap_selected_race")
    if schedule_is_ready and current_race_name:
        current_event = schedule[
            schedule["EventName"].astype(str) == str(current_race_name)
        ]
        if not current_event.empty:
            current_round = int(current_event.iloc[0]["RoundNumber"])
            analysis_matches_selection = (
                st.session_state["advanced_lap_race_key"]
                == (selected_year, current_round)
            )

if analysis_matches_selection and "advanced_lap_data" in st.session_state:
    lap_data = st.session_state["advanced_lap_data"]

    if not lap_data.empty:
        st.divider()
        st.subheader("🏆 Fastest Lap by Driver")

        fastest_laps = (
            lap_data.sort_values("LapTimeSeconds")
            .drop_duplicates(subset=["DriverId"], keep="first")
            .copy()
        )
        fastest_laps = fastest_laps[
            [
                "Driver",
                "Team",
                "LapNumber",
                "LapTime",
                "LapTimeSeconds",
            ]
        ].rename(
            columns={
                "LapNumber": "Lap",
                "LapTime": "Lap Time",
                "LapTimeSeconds": "Lap Time (seconds)",
            }
        )
        fastest_laps["Lap"] = fastest_laps["Lap"].astype(int)
        fastest_laps["Lap Time (seconds)"] = fastest_laps[
            "Lap Time (seconds)"
        ].round(3)

        st.dataframe(
            fastest_laps,
            use_container_width=True,
            hide_index=True,
        )

        st.divider()
        st.subheader("📊 Driver Lap Time Analysis")

        driver_options = sorted(lap_data["Driver"].dropna().unique().tolist())
        if driver_options:
            previous_driver = st.session_state.get(
                "advanced_lap_selected_driver"
            )
            if previous_driver not in driver_options:
                st.session_state["advanced_lap_selected_driver"] = driver_options[0]

            selected_driver = st.selectbox(
                "Select Driver",
                driver_options,
                key="advanced_lap_selected_driver",
            )

            driver_laps = (
                lap_data[lap_data["Driver"] == selected_driver]
                .sort_values("LapNumber")
                .copy()
            )

            if not driver_laps.empty:
                fig = px.line(
                    driver_laps,
                    x="LapNumber",
                    y="LapTimeSeconds",
                    markers=True,
                    template="plotly_dark",
                    title=f"{selected_driver} — Lap Time Progression",
                    hover_data={
                        "LapTime": True,
                        "PositionOnLap": True,
                        "LapTimeSeconds": ":.3f",
                    },
                )
                fig.update_traces(
                    line=dict(color="#00E5FF", width=3),
                    marker=dict(size=6),
                )
                fig.update_layout(
                    height=450,
                    xaxis_title="Lap Number",
                    yaxis_title="Lap Time (seconds)",
                    hovermode="x unified",
                )
                st.plotly_chart(fig, use_container_width=True)

                st.divider()
                st.subheader("📈 Driver Consistency Metrics")

                average_time = driver_laps["LapTimeSeconds"].mean()
                fastest_time = driver_laps["LapTimeSeconds"].min()
                median_time = driver_laps["LapTimeSeconds"].median()
                consistency = driver_laps["LapTimeSeconds"].std()

                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Average Lap", f"{average_time:.3f} sec")
                col2.metric("Fastest Lap", f"{fastest_time:.3f} sec")
                col3.metric("Median Lap", f"{median_time:.3f} sec")
                col4.metric(
                    "Lap Time Std Dev",
                    f"{consistency:.3f} sec" if pd.notna(consistency) else "N/A",
                )

                st.caption(
                    "Consistency statistics use all lap timings returned by the API. "
                    "Pit-in, pit-out, safety-car and other unusual laps can affect "
                    "the average and standard deviation."
                )

                with st.expander("View selected driver's lap-time data"):
                    display_laps = driver_laps[
                        [
                            "LapNumber",
                            "LapTime",
                            "LapTimeSeconds",
                            "PositionOnLap",
                        ]
                    ].rename(
                        columns={
                            "LapNumber": "Lap",
                            "LapTime": "Lap Time",
                            "LapTimeSeconds": "Lap Time (seconds)",
                            "PositionOnLap": "Position on Lap",
                        }
                    )
                    display_laps["Lap"] = display_laps["Lap"].astype(int)
                    display_laps["Lap Time (seconds)"] = display_laps[
                        "Lap Time (seconds)"
                    ].round(3)
                    st.dataframe(
                        display_laps,
                        use_container_width=True,
                        hide_index=True,
                    )
        else:
            st.warning("No drivers were found in the available lap data.")
    else:
        st.warning("No usable lap-time data is stored for this race.")


st.divider()
st.caption(
    "Data source: Jolpica-F1 API (Ergast-compatible lap-timing endpoint). "
    "Lap-time statistics are descriptive and do not include full telemetry."
)
