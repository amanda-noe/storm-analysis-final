-- Question 1: Which states have the most tornadoes?
SELECT states.state_name, COUNT(*) AS tornado_count
FROM events
JOIN states 
ON events.state_fips = states.state_fips
WHERE events.event_type = "Tornado"
GROUP BY states.state_name
ORDER BY tornado_count DESC;

-- Question 2: How are tornadoes distributes across the EF scale?
SELECT tor_f_scale, COUNT(*) AS tornado_count
FROM events
WHERE events.event_type = "Tornado"
GROUP BY tor_f_scale
ORDER BY tor_f_scale;

-- Question 3: How does tornado intensity vary by state?
SELECT states.state_name, events.tor_f_scale, COUNT(*) AS tornado_count
FROM events
JOIN states
ON events.state_fips = states.state_fips
WHERE events.event_type = "Tornado"
GROUP BY states.state_name, events.tor_f_scale
ORDER BY states.state_name, events.tor_f_scale;

-- Question 4: Which states had more tornadoes than average in this period?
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

-- Question 5: Which episodes had the most intense tornado events?
SELECT episodes.episode_id, events.tor_f_scale, COUNT(*) AS tornado_count
FROM events
JOIN episodes
ON episodes.episode_id = events.episode_id
WHERE events.event_type = "Tornado"
GROUP BY episodes.episode_id, events.tor_f_scale
ORDER BY episodes.episode_id, events.tor_f_scale;

-- Question 6: How many fatalities were associated with tornadoes in each state?
SELECT states.state_name, COUNT(*) AS fatality_count
FROM fatalities
JOIN events
ON fatalities.event_id = events.event_id
JOIN states
ON events.state_fips = states.state_fips
WHERE events.event_type = 'Tornado'
GROUP BY states.state_name
ORDER BY fatality_count DESC;