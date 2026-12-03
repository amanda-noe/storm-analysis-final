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
3. Do states with more tornadoes also experience more intense tornadoes

## Data Source

NOAA Storm Events Database Downloads:
https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/

## Study Period

2019-2023

## Variables

- EVENT_ID
- YEAR
- MONTH_NAME
- STATE
- EVENT_TYPE
- TOR_F_SCALE
- BEGIN_DATE_TIME
- END_DATE_TIME
- BEGIN_LAT
- BEGIN_LON
- END_LAT
- END_LON

## Project Structure

- data/raw/: Original NOAA datasets
- data/processed/: Cleaned datasets
- notebooks/: Exploratory analysis
- scripts/: Data processing scripts
- sql/: SQL queries
- reports/: Analysis outputs and visualizations

## Tools 

- Python
- SQLite
- SQL
- Git and GitHub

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