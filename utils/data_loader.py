
import requests
import pandas as pd
import streamlit as st

BASE_URL = "https://api.jolpi.ca/ergast/f1"


@st.cache_data(ttl=3600)
def get_event_schedule(year):
    url = f"{BASE_URL}/{year}/races/"
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    races = response.json()["MRData"]["RaceTable"]["Races"]

    data = []

    for race in races:
        data.append({
            "RoundNumber": int(race["round"]),
            "Country": race["Circuit"]["Location"]["country"],
            "Location": race["Circuit"]["Location"]["locality"],
            "EventName": race["raceName"],
            "EventDate": race["date"]
        })

    return pd.DataFrame(data)


@st.cache_data(ttl=3600)
def get_race_results(year, round_number):
    url = f"{BASE_URL}/{year}/{round_number}/results/"
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    races = response.json()["MRData"]["RaceTable"]["Races"]

    if not races:
        return pd.DataFrame()

    results = races[0]["Results"]
    data = []

    for result in results:
        data.append({
            "Position": result["position"],
            "Driver": result["Driver"]["code"],
            "FullName": (
                result["Driver"]["givenName"]
                + " "
                + result["Driver"]["familyName"]
            ),
            "Team": result["Constructor"]["name"],
            "Points": float(result["points"]),
            "Grid": result["grid"],
            "Status": result["status"]
        })

    return pd.DataFrame(data)


@st.cache_data(ttl=3600)
def get_driver_standings(year):
    url = f"{BASE_URL}/{year}/driverStandings/"
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    standings = response.json()["MRData"]["StandingsTable"]["StandingsLists"]

    if not standings:
        return pd.DataFrame()

    drivers = standings[0]["DriverStandings"]
    data = []

    for item in drivers:
        driver = item["Driver"]
        constructors = item.get("Constructors", [])

        team = constructors[0]["name"] if constructors else "Unknown"

        data.append({
            "Position": int(item["position"]),
            "Driver": driver["givenName"] + " " + driver["familyName"],
            "Code": driver["code"],
            "Team": team,
            "Points": float(item["points"]),
            "Wins": int(item["wins"])
        })

    return pd.DataFrame(data)


@st.cache_data(ttl=3600)
def get_constructor_standings(year):
    url = f"{BASE_URL}/{year}/constructorStandings/"
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    standings = response.json()["MRData"]["StandingsTable"]["StandingsLists"]

    if not standings:
        return pd.DataFrame()

    constructors = standings[0]["ConstructorStandings"]
    data = []

    for item in constructors:
        data.append({
            "Position": int(item["position"]),
            "Team": item["Constructor"]["name"],
            "Points": float(item["points"]),
            "Wins": int(item["wins"])
        })

    return pd.DataFrame(data)


@st.cache_data(ttl=3600)
def get_pit_stops(year, round_number):
    url = f"{BASE_URL}/{year}/{round_number}/pitstops/"
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    races = response.json()["MRData"]["RaceTable"]["Races"]

    if not races:
        return pd.DataFrame()

    pit_stops = races[0].get("PitStops", [])
    data = []

    for stop in pit_stops:
        data.append({
            "Driver": stop["driverId"],
            "Stop": int(stop["stop"]),
            "Lap": int(stop["lap"]),
            "Duration": float(stop["duration"])
        })

    return pd.DataFrame(data)

