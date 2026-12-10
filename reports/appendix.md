# Appendix

## Appendix A: SQL Queries

The following SQL queries were developed in order to analyze tornado activity using the SQLite database. These queries supplement the primary analysis presented in the detailed report and also demonstrate the use of SQL operations.

### A.1 Tornado Counts by State

This query calculates the number of tornadoes in each state recorded from 2019-2023. It joins the `events` and `states` tables using the state FIPS codes and groups the results by state.

```SQL
SELECT states.state_name, COUNT(*) AS tornado_count
FROM events
JOIN states 
ON events.state_fips = states.state_fips
WHERE events.event_type = "Tornado"
GROUP BY states.state_name
ORDER BY tornado_count DESC;
```

### A.2 Tornado Distribution by EF Scale

This query calculates the number of tornadoes recorded at each Enhanced Fujita Scale classification level.

```SQL
SELECT tor_f_scale, COUNT(*) AS tornado_count
FROM events
WHERE events.event_type = "Tornado"
GROUP BY tor_f_scale
ORDER BY tor_f_scale;
```

### A.3 Tornado Intensity by State

This query examines how tornado intensity varies across states by grouping tornado records by state and EF scale.

```SQL
SELECT states.state_name, events.tor_f_scale, COUNT(*) AS tornado_count
FROM events
JOIN states
ON events.state_fips = states.state_fips
WHERE events.event_type = "Tornado"
GROUP BY states.state_name, events.tor_f_scale
ORDER BY states.state_name, events.tor_f_scale;
```

### A.4 States with Above Average Tornado Counts

This query identifies states with an above average amount of tornado events. It uses a subquery to calculate the average and a `HAVING` clause to filter the results.

```SQL 
SELECT states.state_name, COUNT(*) AS tornado_count
FROM events
JOIN states
    ON events.state_fips = states.state_fips
WHERE events.event_type = 'Tornado'
GROUP BY states.state_name
HAVING COUNT(*) > (
    SELECT AVG(state_count)
    FROM (
        SELECT COUNT(*) AS state_count
        FROM events
        WHERE event_type = 'Tornado'
        GROUP BY state_fips
    )
)
ORDER BY tornado_count DESC;
```

### A.5 Which episodes had the most intense tornado events?

This query identifies which episodes have the most intense tornado events by grouping the `episodes` and `events` databases on `episode_id` and then groups by the episode and EF-scale rating.

```SQL
SELECT episodes.episode_id, events.tor_f_scale, COUNT(*) AS tornado_count
FROM events
JOIN episodes
ON episodes.episode_id = events.episode_id
WHERE events.event_type = "Tornado"
GROUP BY episodes.episode_id, events.tor_f_scale
ORDER BY episodes.episode_id, events.tor_f_scale;
```

### A.6 Fatalities Associated with Tornadoes in Each State 
 
This query calculated the number of recorded fatality records associated with tornado events in each state bu joining `fatalities`, `events`, and `states` tables.

```SQL
SELECT states.state_name, COUNT(*) AS fatality_count
FROM fatalities
JOIN events
ON fatalities.event_id = events.event_id
JOIN states
ON events.state_fips = states.state_fips
WHERE events.event_type = 'Tornado'
GROUP BY states.state_name
ORDER BY fatality_count DESC;
```

## Appendix B: Data Cleaning and Validation

### B.1 Data Cleaning Procedures 

The NOAA Storm Events datasets from 2019 to 2023 were combined and processed using python and pandas. This was necessary to clean the data and prepare it for storage and analysis in SQLite.

The cleaning process included:

- **Standardizing Damage Estimates:** Property and Crop damage values were converted from abbreviated values with K denoting thousands, M denoting millions, and B denoting billions to raw numeric values for analysis.
- **Date and time formats:** Starting and ending date and time values were converted to datetime formats for consistent storage and analysis capabilities.
- **Timezone formats:** The format of the timestamps were standardized. Date and time values were kept in terms of their original timezones, as changing this was unnecessary for my analysis.
- **Geographic Identifiers:** The state FIPS codes had to be standardized to allow for the use of the codes to join tables.
- **Missing values:** Missing values in the dataset had to be handled according the the requirement of individual variables.
- **Duplicate Records:** A check was done to make sure that there
- **Geographic Records:** The states lookup table was filtered to only include the 50 U.S. states and the District of Columbia. Any records that did not include a corresponding state identifier were not included as I was only interested in the distribution of tornadoes across different states.

### B.2 Database Record Counts

After data cleaning and loading, the SQLite database had the following records included:

| Database Table | Number of Records |
| -------------- | ----------------: |
| `states`       |                51 |
| `episodes`     |            50,411 |
| `events`       |           336,017 |
| `fatalities`   |             5,593 |
| `event_types`  |                54 |

### B.3 Data Validation

Data validation was performed after loading the cleaned datasets into SQLite. The validation script is used to check certain properties that should hold true in the data set to check for potential data inconsistencies.

The checks performed included:

1. Checking that every fatality referenced an existing event.
2. Checking that every event referenced an existing episode.
3. Checking that there are no negative crop or property damage values.
4. Checking that the event end times were all after the event beginning times. 
5. Checking that the primary keys of all of the tables are unique.

The database was also verified using SQLite's `PRAGMA foreign_key_check` and `PRAGMA integrity_check` commands to check foreign key relationships and database intengrity.

These validation checks all passed, confirming the database was ready for analysis. 

## Appendix C: Database Indexing and Query Plans

Two indexes were created to improve the performace of the database queries. Indexes are helpful because they allow for more efficiency when SQLite is locating relevant records. Specifically, these two indexes were for filtering events by event type and searching events by state.

The `EXPLAIN QUERY PLAN` command was used to examine how SQLite performed the query before and after the creation of the indexes.

### C.1 Query Plan Before Indexing

The following queries were used to examine the effect of creating the indexes:

```SQL
EXPLAIN QUERY PLAN
SELECT *
FROM events
WHERE event_type = 'Tornado';
```

```SQL
EXPLAIN QUERY PLAN
SELECT *
FROM events
WHERE state_fips = 28;
```

**The query plans before indexing:**

Output for first query:
```SQL
QUERY PLAN
`--SCAN events
```

Output for second query:
```SQL
QUERY PLAN
`--SCAN events
```

### C.2 Query Plan After Indexing

This was used to create the indexes:

```SQL
-- Index for filtering events by event_type
CREATE INDEX idx_events_event_type ON events (event_type);

-- Index for searching events by state
CREATE INDEX idx_event_state_fips ON events (state_fips);
```

**Query plans after indexing:**

Output for first query:
```SQL
QUERY PLAN
`--SEARCH events USING INDEX idx_events_event_type (event_type=?)
```

Output for second query:
```SQL
QUERY PLAN
`--SEARCH events USING INDEX idx_event_state_fips (state_fips=?)`
```

Comparing the query plans from before the creation of the indexes to after demonstrates how indexing affects the way that SQLite retrieves records.

## Appendix D: Additional Tables

This section contains supplementary results that provide additional details beyond the primary findings that are presented in the detailed report.

### D.1: Full 50 States CSV table with tornado count

| State | Tornado Count |
|---|---:|
| Mississippi | 620 |
| Texas | 603 |
| Alabama | 486 |
| Oklahoma | 433 |
| Illinois | 391 |
| Iowa | 376 |
| Georgia | 314 |
| Louisiana | 307 |
| Minnesota | 296 |
| Kansas | 267 |
| Colorado | 257 |
| Florida | 250 |
| Tennessee | 228 |
| Nebraska | 211 |
| Arkansas | 211 |
| Ohio | 210 |
| Missouri | 202 |
| Kentucky | 196 |
| South Carolina | 174 |
| North Carolina | 169 |
| Wisconsin | 154 |
| Indiana | 151 |
| Pennsylvania | 130 |
| South Dakota | 127 |
| Virginia | 80 |
| North Dakota | 76 |
| New Mexico | 56 |
| Michigan | 54 |
| Wyoming | 51 |
| New Jersey | 48 |
| New York | 45 |
| Maryland | 45 |
| California | 41 |
| Arizona | 34 |
| Massachusetts | 20 |
| Connecticut | 20 |
| Montana | 17 |
| Oregon | 14 |
| Delaware | 13 |
| Washington | 11 |
| Idaho | 10 |
| West Virginia | 8 |
| Rhode Island | 7 |
| Vermont | 5 |
| Utah | 5 |
| New Hampshire | 5 |
| Nevada | 4 |
| Maine | 3 |
| District of Columbia | 2 |

### D.2: Tornadoes by EF-scale Ratings

| EF Scale | Tornado Count | Percentage |
|---|---:|---:|
| EF0 | 2,890 | 38.82% |
| EF1 | 2,690 | 36.14% |
| EF2 | 693 | 9.31% |
| EF3 | 163 | 2.19% |
| EF4 | 29 | 0.39% |
| EFU | 979 | 13.15% |
| **Total** | **7,444** | **100.00%** |