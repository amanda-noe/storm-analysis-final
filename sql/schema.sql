PRAGMA foreign_keys = ON;

CREATE TABLE states (
    state_fips TEXT PRIMARY KEY,
    state_name TEXT NOT NULL UNIQUE
);

CREATE TABLE episodes (
    episode_id INTEGER PRIMARY KEY,
    episode_narrative TEXT NOT NULL
);

CREATE TABLE event_types (
    event_type TEXT PRIMARY KEY
);

CREATE TABLE events (
    event_id INTEGER PRIMARY KEY,
    episode_id INTEGER REFERENCES episodes(episode_id),
    state_fips TEXT REFERENCES states(state_fips),
    event_type TEXT REFERENCES event_types(event_type),
    event_year INTEGER NOT NULL,
    tor_f_scale TEXT,
    begin_date_time TEXT,
    end_date_time TEXT,
    timezone TEXT,
    damage_property REAL,
    damage_crops REAL
);

CREATE TABLE fatalities (
    fatality_id INTEGER PRIMARY KEY,
    event_id INTEGER REFERENCES events(event_id)
)