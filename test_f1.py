import fastf1

fastf1.Cache.enable_cache("data/cache")

print("Connecting to F1 data...")

session = fastf1.get_session(2024, 1, "R")

print("Downloading Bahrain GP session...")

session.load(
    telemetry=False,
    weather=False,
    messages=False
)

print("SUCCESS! F1 DATA LOADED!")

print(session.results[
    ["Abbreviation", "FullName", "Position"]
])