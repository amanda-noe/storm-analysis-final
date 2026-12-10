# Tornado Frequency and Intensity Across the United States from 2019-2023

## Project Overview

This project is an analysis of tornado frequency and intensity across the 
United States from 2019 to 2023 using data from the NOAA Database. 

The goal is to identify which states experience the most tornados and examine
how tornados are distibuted across the Enhanced Fujita (EF) scale. I will also 
look to see whether states with more tornados also experience more intense
tornados, but I will do less extensive research on this topic. 

## Research Questions

1. Which states experience the most tornados?
2. What is the distribution of tornadoes across the EF scale?

## Data Source

Data were obtained from the National Oceanic and Atmospheric Administration (NOAA) Storm Events Database.

NOAA bulk CSV files for 2019-2023 were used, including event details and fatalities data.

## Study Period

2019-2023

## Project Structure

- `data/raw/:` Original NOAA datasets and download manifest
- `data/:` generated SQLite database
- `scripts/:` Python and shell scripts for downloading, inspecting, cleaning, validating, and analyzing the data.
- `sql/:` Database schema, SQL queries, and indexes
- `reports/figures/:` Generated figures and database entity relationship diagram
- `reports/tables/:` Generated tables

## Tools 

- Python
- SQLite
- SQL
- Git and GitHub

## Requirements

Python 3 and the packages listed in `reqirements.txt` are required

## Data Acquisition

NOAA Storm Events data were downloaded using a Bash script. The downloaded data 
include five years of data (2019-2023) and includes three file types (details, fatalities, locations)

A download manifest was made that records the year, file type, creation date, and
and filename for each downloaded file.

## Database Design

This project utilized SQLite to organize the NOAA Storm Events data into four 
relational tables: states, episodes, events, and fatalities.

The states table serves as a lookup table. Primary and foreign keys as well as 
arrows connect the storm events with their corresponding state, episode, and
fatalities.

This analysis focuses on events where the `EVENT_TYPE` is Tornado.

### Entity-Relationship Diagram

The database structure and relationships are shown in the following ERD.

![Storm Data ERD](reports/figures/storm_ERD.png)!

## Reproducing the Project

Clone the repository and navigate into the project directory.

Create and activate a virtual environment:

`python3 -m venv .venv`
`source .venv/bin/activate`

Install the required packages:

`python -m pip install -r requirements.txt`

Download the NOAA data:

`bash scripts/download_data.sh`

Inspect the downloaded data: 

`python scripts/inspect_data.py`

Clean the data and create the SQLite database:

`python scripts/clean_load_data.py`

Validate the database: 

`python scripts/validate_data.py`

Look up individual storm events in the SQLite database (optional):

`python scripts/lookup_event.py`

Run the analysis and generate the figures and tables:

`python scripts/analyze_data.py`

## Outputs

The analysis generates three figures and two tables summarizing the distribution by state and EF scale.

The detailed project report provides the research background, database design, methodology, findings, limitations, and conclusions.