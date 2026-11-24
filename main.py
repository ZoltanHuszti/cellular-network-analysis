
import sqlite3

# Connect to the database
conn = sqlite3.connect("measurements.db")

# Create the Location table
conn.execute("""
    CREATE TABLE IF NOT EXISTS Location (
        location_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        environment TEXT CHECK (
            environment IN ('Indoor', 'Outdoor')
        )
    );
""")

locations = [
    ("Satbayev hall", "Indoor"),
    ("Republic Square", "Outdoor"),
    ("Tolebayev", "Indoor"),
    ("Terenkur", "Outdoor")
]

# conn.execute("""
#     INSERT INTO Location (name, environment)
#     VALUES (?, ?)
# """, ("Baykonur", "Indoor"))

conn.executemany("""

    INSERT INTO Location (name, environment)
    VALUES (?,?)
    ON CONFLICT(name) DO NOTHING

""", locations)


# Save changes and close the connection
conn.commit()

result = conn.execute("""
    SELECT location_id, name, environment
    FROM Location
    ORDER BY location_id;
""")

print(result.fetchall())

conn.close()