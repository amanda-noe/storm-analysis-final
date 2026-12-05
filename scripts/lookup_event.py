# Function that allow looking up an event using its ID

import sqlite3
def lookup_event(event_id):
    # Connect to the database
    connection = sqlite3.connect("data/storm_events.db")

    cursor = connection.cursor()

    # Lookup event using its ID
    cursor.execute("""
        SELECT *
        FROM events
        WHERE event_id = ?
    """, (event_id,))

    result = cursor.fetchone()
    
    connection.close()

    return result

event = lookup_event(791304)

print(event)