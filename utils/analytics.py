
import pandas as pd


def get_fastest_laps(session):
    """Return the fastest lap for each driver."""

    laps = session.laps.copy()

    fastest_laps = (
        laps.dropna(subset=["LapTime"])
        .sort_values("LapTime")
        .groupby("Driver", as_index=False)
        .first()
    )

    fastest_laps["LapTime"] = (
        fastest_laps["LapTime"].dt.total_seconds()
    )

    return fastest_laps[
        ["Driver", "Team", "LapNumber", "LapTime"]
    ]


def get_driver_lap_times(session, driver):
    """Return lap times for a selected driver."""

    laps = session.laps.pick_drivers(driver).copy()
    laps = laps.dropna(subset=["LapTime"])

    laps["LapTimeSeconds"] = (
        laps["LapTime"].dt.total_seconds()
    )

    return laps[["LapNumber", "LapTimeSeconds"]]
