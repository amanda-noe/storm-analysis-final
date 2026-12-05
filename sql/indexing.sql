-- Index for filtering events by event_type
CREATE INDEX idx_events_event_type ON events (event_type);

-- Index for searching events by state
CREATE INDEX idx_event_state_fips ON events (state_fips);