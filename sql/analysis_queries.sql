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