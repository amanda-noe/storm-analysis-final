import os
import re
import pandas as pd
import sqlite3

# Set up folders and database
RAW_DIR = "data/raw"
DB_PATH = "data/storm_events.db"
SCHEMA_PATH = "sql/schema.sql"

YEARS = [2019, 2020, 2021, 2022, 2023]
FILE_TYPES = ["details", "fatalities"]

def find_latest_file(file_type, year):
    prefix = f"StormEvents_{file_type}-ftp_v1.0_d{year}_c"

    matching_files = [
        filename
        for filename in os.listdir(RAW_DIR)
        if filename.startswith(prefix) and filename.endswith(".csv.gz")
    ]

    if len(matching_files) == 0:
        raise FileNotFoundError(
            f"No {file_type} file found for {year}"
        )

    # The creation date is part of the filename.
    # Sorting alphabetically puts the newest date last.
    matching_files.sort()

    return os.path.join(RAW_DIR, matching_files[-1])

# Read the files and combine all five years of data into on file

details_list = []
fatalities_list = []

for year in YEARS:
    details_file = find_latest_file("details", year)

    fatalities_file = find_latest_file("fatalities", year)

    print(f"Reading data for {year}")

    details_year = pd.read_csv(details_file, low_memory = False)
    fatalities_year = pd.read_csv(fatalities_file, low_memory=False)

    details_list.append(details_year)
    fatalities_list.append(fatalities_year)

# Combine the five yearly dataframes
details = pd.concat(details_list, ignore_index=True)
fatalities = pd.concat(fatalities_list, ignore_index=True)

print("\nOriginal data counts:")
print("Events:", len(details))
print("Fatalities:", len(fatalities))


# Clean property and crop damage estimates 

def convert_damages(value):

    # Keep missing values as missing
    if pd.isna(value):
        return None
    
    value = str(value).strip().upper()

    if value == "":
        return None
    
    # Convert the numeric part and suffix
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*([KMB]?)", value)

    if match is None:
        return None

    amount = float(match.group(1))
    suffix = match.group(2)

    multipliers = {
        "": 1,
        "K": 1_000,
        "M": 1_000_000,
        "B": 1_000_000_000
    }

    return amount * multipliers[suffix]

details["DAMAGE_PROPERTY"] = details["DAMAGE_PROPERTY"].apply(
    convert_damages
)

details["DAMAGE_CROPS"] = details["DAMAGE_CROPS"].apply(
    convert_damages
)

# Standardize beginning and ending dates
details["BEGIN_DATE_TIME"] = pd.to_datetime(
    details["BEGIN_DATE_TIME"],
    errors="coerce"
)

details["END_DATE_TIME"] = pd.to_datetime(
    details["END_DATE_TIME"],
    errors="coerce"
)

# Store dates in a consistent and sortable format
details["BEGIN_DATE_TIME"] = (details["BEGIN_DATE_TIME"].dt.strftime('%Y-%m-%d %H:%M:%S'))

details["END_DATE_TIME"] = (details["END_DATE_TIME"].dt.strftime('%Y-%m-%d %H:%M:%S'))

# Standardize timezone labels
details["CZ_TIMEZONE"] = (
    details["CZ_TIMEZONE"]
    .astype("string")
    .str.strip()
    .str.upper()
    .str.replace(r"\s+", " ", regex=True)
)

details["CZ_TIMEZONE"] = details["CZ_TIMEZONE"].replace(
    "", pd.NA
)

# Handle state values

# Make a list of all valid state values (50 states + DC)
valid_states = [
    "ALABAMA", "ALASKA", "ARIZONA", "ARKANSAS",
    "CALIFORNIA", "COLORADO", "CONNECTICUT", "DELAWARE",
    "FLORIDA", "GEORGIA", "HAWAII", "IDAHO",
    "ILLINOIS", "INDIANA", "IOWA", "KANSAS",
    "KENTUCKY", "LOUISIANA", "MAINE", "MARYLAND",
    "MASSACHUSETTS", "MICHIGAN", "MINNESOTA", "MISSISSIPPI",
    "MISSOURI", "MONTANA", "NEBRASKA", "NEVADA",
    "NEW HAMPSHIRE", "NEW JERSEY", "NEW MEXICO", "NEW YORK",
    "NORTH CAROLINA", "NORTH DAKOTA", "OHIO", "OKLAHOMA",
    "OREGON", "PENNSYLVANIA", "RHODE ISLAND", "SOUTH CAROLINA",
    "SOUTH DAKOTA", "TENNESSEE", "TEXAS", "UTAH",
    "VERMONT", "VIRGINIA", "WASHINGTON", "WEST VIRGINIA",
    "WISCONSIN", "WYOMING", "DISTRICT OF COLUMBIA"
]

# Standardize state FIPS codes to two characters
def format_fips(value):

    if pd.isna(value):
        return None

    try:
        return str(int(float(value))).zfill(2)
    except (ValueError, TypeError):
        return None

details["STATE"] = (
    details["STATE"].astype("string").str.strip().str.upper()
)

details["STATE_FIPS"] = details["STATE_FIPS"].apply(format_fips)

# Only assign a state FIPS code to actual states and D.C.
details.loc[
    ~details["STATE"].isin(valid_states),
    "STATE_FIPS"
] = None

# Handle missing values and events that are duplicates

# Convert event and episode IDs to numeric values
details["EVENT_ID"] = pd.to_numeric(
    details["EVENT_ID"], errors="coerce"
)

details["EPISODE_ID"] = pd.to_numeric(
    details["EPISODE_ID"], errors="coerce"
)

details["YEAR"] = pd.to_numeric(
    details["YEAR"], errors="coerce"
)

# Remove events that don't have a usable ID or year
details = details.dropna(subset = ["EVENT_ID", "YEAR"])

# Remove duplicate event IDs
details = details.drop_duplicates(
    subset=["EVENT_ID"], keep="first"
)

# Turn IDs into integers (so they are usable for SQLite)
details["EVENT_ID"] = details["EVENT_ID"].astype("int64")
details["YEAR"] = details["YEAR"].astype("int64")

# Fill missing event types
details["EVENT_TYPE"] = (
    details["EVENT_TYPE"].fillna("Unknown")
)

# Create the states lookup DataFrame
states = details.loc[
    details["STATE"].isin(valid_states),
    ["STATE_FIPS", "STATE"]
].dropna(subset=["STATE_FIPS"])

states = states.drop_duplicates(
    subset=["STATE_FIPS"]
)

states = states.rename(
    columns={
        "STATE_FIPS": "state_fips",
        "STATE": "state_name"
    }
)

states["state_name"] = states["state_name"].str.title()

# Create episodes DataFrame
episodes = (
    details[["EPISODE_ID", "EPISODE_NARRATIVE"]]
    .dropna(subset=["EPISODE_ID"])
    .groupby("EPISODE_ID", as_index=False)
    .agg({"EPISODE_NARRATIVE": "first"})
)

episodes = episodes.rename(
    columns={
        "EPISODE_ID": "episode_id",
        "EPISODE_NARRATIVE": "episode_narrative"
    }
)

episodes["episode_id"] = episodes["episode_id"].astype("int64")

# Create the events DataFrame
events = details[
    [
        "EVENT_ID",
        "EPISODE_ID",
        "STATE_FIPS",
        "EVENT_TYPE",
        "YEAR",
        "TOR_F_SCALE",
        "BEGIN_DATE_TIME",
        "END_DATE_TIME",
        "CZ_TIMEZONE",
        "DAMAGE_PROPERTY",
        "DAMAGE_CROPS"
    ]
].copy()

events = events.rename(
    columns={
        "EVENT_ID": "event_id",
        "EPISODE_ID": "episode_id",
        "STATE_FIPS": "state_fips",
        "EVENT_TYPE": "event_type",
        "YEAR": "event_year",
        "TOR_F_SCALE": "tor_f_scale",
        "BEGIN_DATE_TIME": "begin_date_time",
        "END_DATE_TIME": "end_date_time",
        "CZ_TIMEZONE": "timezone",
        "DAMAGE_PROPERTY": "damage_property",
        "DAMAGE_CROPS": "damage_crops"
    }
)

events["episode_id"] = events["episode_id"].astype("Int64")

events["tor_f_scale"] = (
    events["tor_f_scale"].astype("string").str.strip()
)

events["event_type"] = (
    events["event_type"].astype("string").str.strip()
)

# Create the event types lookup DataFrame
event_types = (
    details[["EVENT_TYPE"]]
    .drop_duplicates()
    .rename(columns={"EVENT_TYPE": "event_type"})
)

# Clean the fatalities DataFrame
fatalities["FATALITY_ID"] = pd.to_numeric(
    fatalities["FATALITY_ID"], errors="coerce"
)

fatalities["EVENT_ID"] = pd.to_numeric(
    fatalities["EVENT_ID"], errors="coerce"
)

# Remove records without fatality or event IDs
fatalities = fatalities.dropna(
    subset=["FATALITY_ID", "EVENT_ID"]
)

# Remove duplicate fatality IDs
fatalities = fatalities.drop_duplicates(
    subset=["FATALITY_ID"], keep="first"
)

fatalities["FATALITY_ID"] = fatalities["FATALITY_ID"].astype("int64")
fatalities["EVENT_ID"] = fatalities["EVENT_ID"].astype("int64")

# Keep fatalities that connect to an event in our database
valid_event_ids = set(events["event_id"])

fatalities = fatalities[
    fatalities["EVENT_ID"].isin(valid_event_ids)
].copy()

fatalities = fatalities[
    [
        "FATALITY_ID",
        "EVENT_ID",
    ]
].rename(
    columns={
        "FATALITY_ID": "fatality_id",
        "EVENT_ID": "event_id",
    }
)

# Print cleaned data counts
print("\nCleaned data counts:")
print("States:", len(states))
print("Episodes:", len(episodes))
print("Event types:", len(event_types))
print("Events:", len(events))
print("Fatalities:", len(fatalities))

# Create a fresh SQLite database
# Create the data folder if it does not exist
os.makedirs("data", exist_ok=True)

# Rebuild the database each time this script runs
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

connection = sqlite3.connect(DB_PATH)

# Enable foreign key constraints for this connection
connection.execute("PRAGMA foreign_keys = ON")

# Create the database tables
with open(SCHEMA_PATH, "r") as file:
    schema = file.read()

connection.executescript(schema)

# Load cleaned DataFrames into SQLite

# Convert pandas missing values to None for SQLite
states = states.astype(object).where(states.notna(), None)
episodes = episodes.astype(object).where(episodes.notna(), None)
events = events.astype(object).where(events.notna(), None)
event_types = event_types.astype(object).where(event_types.notna(), None)
fatalities = fatalities.astype(object).where(fatalities.notna(), None)

# Insert states
connection.executemany(
    """
    INSERT INTO states (state_fips, state_name)
    VALUES (?, ?)
    """,
    states.itertuples(index=False, name=None)
)

# Insert episodes
connection.executemany(
    """
    INSERT INTO episodes (episode_id, episode_narrative)
    VALUES (?, ?)
    """,
    episodes.itertuples(index=False, name=None)
)

# Insert event types
connection.executemany(
    """
    INSERT INTO event_types (event_type)
    VALUES (?)
    """,
    event_types.itertuples(index=False, name=None)
)

# Insert events
connection.executemany(
    """
    INSERT INTO events (
        event_id,
        episode_id,
        state_fips,
        event_type,
        event_year,
        tor_f_scale,
        begin_date_time,
        end_date_time,
        timezone,
        damage_property,
        damage_crops
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    events.itertuples(index=False, name=None)
)

# Insert fatalities
connection.executemany(
    """
    INSERT INTO fatalities (
        fatality_id,
        event_id
    )
    VALUES (?, ?)
    """,
    fatalities.itertuples(index=False, name=None)
)

# Save the inserted records
connection.commit()

# Check database tables and foreign keys
print("\nDatabase table counts:")

for table in ["states", "episodes", "events", "fatalities"]:

    result = connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()

    print(f"{table}: {result[0]}")


# Check for foreign key problems
foreign_key_errors = connection.execute(
    "PRAGMA foreign_key_check"
).fetchall()

if len(foreign_key_errors) == 0:
    print("\nForeign key check passed!")
else:
    print("\nForeign key problems found:")
    print(foreign_key_errors)


connection.close()

print("\nDatabase successfully created:", DB_PATH)
