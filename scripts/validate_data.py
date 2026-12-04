import sqlite3

# Connect to the SQLite database
connection = sqlite3.connect("data/storm_events.db")

# Enable foreign key checking
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()

# Check that every fatality references an existing event
cursor.execute("""
    SELECT COUNT(*)
    FROM fatalities
    LEFT JOIN events
    ON fatalities.event_id = events.event_id
    WHERE events.event_id IS NULL
""")

assert cursor.fetchone()[0] == 0

# Check that every event references an existing episode
cursor.execute("""
    SELECT COUNT(*)
    FROM events
    LEFT JOIN episodes
    ON events.episode_id = episodes.episode_id
    WHERE episodes.episode_id IS NULL
""")

assert cursor.fetchone()[0] == 0

# Check for negative property damage 
cursor.execute("""
    SELECT COUNT(*)
    FROM events
    WHERE damage_property < 0
""")

assert cursor.fetchone()[0] == 0

# Check for negative crop damage 
cursor.execute("""
    SELECT COUNT(*)
    FROM events
    WHERE damage_crops < 0
""")

assert cursor.fetchone()[0] == 0

# Check to events end after they begin
cursor.execute("""
    SELECT COUNT(*)
    FROM events
    WHERE begin_date_time IS NOT NULL
        AND end_date_time IS NOT NULL
        AND end_date_time < begin_date_time
""")

assert cursor.fetchone()[0] == 0

# Check that the primary keys are unique
primary_keys = [
    ("states", "state_fips"),
    ("episodes", "episode_id"),
    ("event_types", "event_type"),
    ("events", "event_id"),
    ("fatalities", "fatality_id")
]

for table, column in primary_keys:
    cursor.execute(f"""
        SELECT COUNT(*) - COUNT(DISTINCT {column})
        FROM {table}
    """)

    assert cursor.fetchone()[0] == 0

print("All data validation checks passed!")

connection.close()