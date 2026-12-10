import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Connect to the SQLite database
connection = sqlite3.connect("data/storm_events.db")

# Query 1: Tornadoes by state
# Get tornado counts by state
state_query = """
SELECT states.state_name, COUNT(*) AS tornado_count
FROM events
JOIN states 
ON events.state_fips = states.state_fips
WHERE events.event_type = "Tornado"
GROUP BY states.state_name
ORDER BY tornado_count DESC;
"""

state_data = pd.read_sql_query(state_query, connection)

# Keep the top 10 states
top_states = state_data.head(10)

print("\nTop 10 states by tornado count:")
print(top_states)

# Query 2: Tornadoes by EF scale
# Get tornado counts by EF scale 
scale_query = """
SELECT tor_f_scale, COUNT(*) AS tornado_count
FROM events
WHERE events.event_type = "Tornado"
GROUP BY tor_f_scale
ORDER BY tor_f_scale;
"""

scale_data = pd.read_sql_query(scale_query, connection)

# Replacing missing values with unknown
# Replacing with unkown instead of EFU to distinguish between those with an
# officially unknown value and those with a missing value.
scale_data["tor_f_scale"] = scale_data["tor_f_scale"].fillna("Unknown")

# Put EF catagories in order
ef_order = ["EF0", "EF1", "EF2", "EF3", "EF4", "EF5", "EFU", "Unknown"]

scale_data["tor_f_scale"] = pd.Categorical(
    scale_data["tor_f_scale"],
    categories=ef_order,
    ordered=True
)

scale_data = scale_data.sort_values("tor_f_scale")

# Calculate percentages
scale_data["percentage"] = (
    scale_data["tornado_count"] / scale_data["tornado_count"].sum() * 100
)

print("\nTornado distribution by EF scale:")
print(scale_data)

# Query 3: EF scale distribution by state
# Get tornado counts by state and EF scale
state_scale_query = """
SELECT states.state_name, events.tor_f_scale, COUNT(*) AS tornado_count
FROM events
JOIN states
ON events.state_fips = states.state_fips
WHERE events.event_type = "Tornado"
GROUP BY states.state_name, events.tor_f_scale;
"""

state_scale_data = pd.read_sql_query(
    state_scale_query, connection
)

# Keep the top 10 states
state_scale_data = state_scale_data[
    state_scale_data["state_name"].isin(top_states["state_name"])
]

# Arrange data for bar chard
state_scale_pivot = state_scale_data.pivot(
    index="state_name",
    columns="tor_f_scale",
    values="tornado_count"
).fillna(0)

# Order EF catagories as columns
ef_columns = ["EF0", "EF1", "EF2", "EF3", "EF4", "EF5", "EFU"]

state_scale_pivot = state_scale_pivot.reindex(
    columns=ef_columns, fill_value=0
)

# Order states by total tornado count
state_scale_pivot = state_scale_pivot.loc[
    top_states["state_name"].iloc[::-1]
]

print("\nTornado intensity by state:")
print(state_scale_pivot)

# FIGURES
# Figure 1: Top 10 states by tornado count
plt.figure(figsize=(10, 6))

bars = plt.barh(
    top_states["state_name"].iloc[::-1],
    top_states["tornado_count"].iloc[::-1]
)

plt.bar_label(bars, padding=3)

plt.title("Top 10 States by Tornado Count (2019–2023)")
plt.xlabel("Number of Tornadoes")
plt.ylabel("State")

plt.tight_layout()

plt.savefig(
    "reports/figures/top_10_states.png"
)

plt.show()

# Figure 2: Tornado distribution by EF scale
plt.figure(figsize=(9, 6))

bars = plt.bar(
    scale_data["tor_f_scale"].astype(str),
    scale_data["tornado_count"]
)

# Add percentages above bars
labels = [
    f"{percentage:.1f}%"
    for percentage in scale_data["percentage"]
]

plt.bar_label(bars, labels=labels, padding=3)

plt.title("Tornado Distribution by EF Scale (2019–2023)")
plt.xlabel("Enhanced Fujita Scale")
plt.ylabel("Number of Tornadoes")

plt.tight_layout()

plt.savefig(
    "reports/figures/tornadoes_by_ef_scale.png"
)

plt.show()

# Figure 3: EF scale distribution across the top 10 states
ax = state_scale_pivot.plot(
    kind="barh",
    stacked=True,
    figsize=(11, 7)
)

for container in ax.containers:
    labels = [
        int(value) if value >= 30 else ""
        for value in container.datavalues
    ]

    ax.bar_label(
        container,
        labels=labels,
        label_type="center",
        fontsize=8
    )

plt.title("Tornado Intensity Distribution Across the Top 10 States")
plt.xlabel("Number of Tornadoes")
plt.ylabel("State")
plt.legend(title="EF Scale", bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout()

plt.savefig(
    "reports/figures/ef_scale_by_state.png"
)

plt.show()

# TABLES
# Table 1: Top 10 states by tornado count
# Save table
top_states.to_csv(
    "reports/tables/top_10_states.csv",
    index=False
)

# Table 2: All 50 states by tornado count
# Save all states as a CSV
state_data.to_csv(
    "reports/tables/all_states_tornado_counts.csv",
    index=False
)

# Table 3: Tornado distribution by EF scale
# Save table
scale_data.to_csv(
    "reports/tables/tornadoes_by_ef_scale.csv",
    index=False
)

# Close the database connection
connection.close()

print("\nAnalysis complete!")
