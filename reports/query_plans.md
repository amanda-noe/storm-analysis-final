# Query plans comparison before and after indexing

## Looking up event by Event Type
Before indexing:
- SQLite scanned the events table
    output: `QUERY PLAN`
        ``--SCAN events`

After indexing: 
- SQLite searched using idx_events_event_type
    output: `QUERY PLAN`
        ``--SEARCH events USING INDEX idx_events_event_type (event_type=?)`

## Looking up event by State FIPS
Before indexing:
- SQLite scanned the events table
    output: `QUERY PLAN`
        ``--SCAN events`

After indexing:
- SQLite searched using idx_events_state_fips
    output: `QUERY PLAN`
        ``--SEARCH events USING INDEX idx_event_state_fips (state_fips=?)`