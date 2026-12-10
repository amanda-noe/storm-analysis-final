---
title: "Tornado Frequency and Intensity Across the United States from 2019-2023"
author: "Amanda Noe"
format:
  pdf:
    documentclass: article
    fontsize: 10pt
    geometry:
      - margin=0.75in
    linestretch: 1.0
    colorlinks: true
---

# Part I: Executive Summary


## Abstract 


This project investigates both the distribution of tonadoes across states, specifically focusing on the top 10 states with the most tornado events, and the distribution of classification of tornadoes on the EF-scale from 2019-2023. The data for this analysis is the National Oceanic and Atmospheric Administration (NOAA) Storm Events Database. Specifically, the event details and fatalities CSV files for each of these 5 years. From this downloaded data, I developed a SQLite database to organize the tornado events and the associated information. Python and SQL were used to clean, inspect, validate, query, and analyze the data as a part of this analysis. Ultimately, Mississippi recorded the highest number of tornadoes during the study period with 620 tornadoes, followed closely by Texas with 603 recorded. EF-0 tornadoes represented the largest proportion of the data at 38.82% of the total tornadoes, with EF-1 having the second highest proportion at 36.13% of the total tornadoes.


## Main Results


- Mississippi recorded the most tornadoes (620) followed closely by Texas (603).
- EF-0 tornadoes were the most common category at 38.82%. EF-1 were the second most common at 36.13%.


## AI Declaration


I declare that no generative AI tools were used in any part of this project, including the code, the analysis, and the report.

Signature: *Amanda Noe*


# Part II: Detailed Report


## 1. Introduction: 


### 1.1 Background

Tornadoes are a very common form of severe weather in the United States. In fact, the United States has a notably higher number of tornadoes than any other country, with an average of over 1,000 tornadoes per year, while all other countries have 100 per year or fewer. It is commonly understood that there are a few areas in the United States where tornadoes are most common. The best-known of these is Tornado Alley in the southern central United States. However, states along the Gulf of Mexico and nearby, such as Georgia, also have high rates of tornadoes, with these states often earning the name Dixie Alley. 

Tornadoes are measured on the Enhanced Fujita Tornado Damage Intensity Scale, or EF scale for short. The EF Scale ranges from 0 to 5, with the most intense tornadoes rated 5. EF3 and higher are considered strong/violent tornadoes and are relatively rare, with most tornadoes classified as EF-0 or EF-1.  EF-5 tornadoes are very rare and don't happen commonly, as the impact and magnitude must be immense to reach this classification.

By looking at this data from 2019 to 2023, we can understand the real-life geographic distribution and intensity of tornadoes. This is important because understanding where tornadoes are most likely to occur can help improve disaster preparedness by helping emergency response agencies and policymakers know where to direct resources and plan for preparedness. Additionally, examining the distribution of tornado intensity in the United States, especially whether it varies by state, can provide more context about the severity of these events rather than just their frequency. Together, this information can help communities understand their exposure to tornadoes better and make more informed decisions about emergency planning, public safety, and disaster response, potentially saving lives. 


### 1.2 Research Questions and Objectives


This project will investigate two main questions: (1) which states recorded the greatest number of tornadoes between 2019 and 2023 and (2) how tornadoes were distributed across the Enhanced Fujita (EF) scale during this period. I will also create a graphic showing the distribution of tornado intensity in the states with the most tornadoes to see if there is any correlation.

Following these questions, my project aims to examine the geographic distribution of recorded tornadoes, analyze the frequency of tornadoes across EF ratings, and determine whether there are any patterns between tornado occurrence and intensity. 


## 2. Data and Sources 


### 2.1 Data Source


The data for this project is the NOAA Storm Events Database. NOAA is the National Oceanic and Atmospheric Administration, a federal agency. The Storm Events Database is compiled from data provided and collected by the National Weather Service. The National Weather Service collects this data from state and county officials, federal officials, news reports, damage surveys, SKYWARN spotters, and more.


### 2.2 Study Period and Data Selection


The period of study for this project is from 2019-2023. For each of these years, I downloaded the most recently updated file for `details` and `fatalities`. I did not ultimately download the `locations` files for these years, as I did not need any of the information in the `loctions` datasets for my final analysis, and thus downloading these would be inefficient and unnecessary. I downloaded these using the `download_data.sh` file. I also filtered the data to only include those records classified as "Tornado" as these were the only events I was considering in my analysis.


### 2.3 Relevent Variables


For this analysis, the relative variables that I used are: Event ID, Episode ID, State (Name and FIPS code), Year, Event Type, Tornado EF scale, Beginning date and time, Ending date and time, Fatality Information, and property and crop damage estimates. 


## 3. Database Design and Methodology


### 3.1 Database Design


The database design for this project is exemplified in the Entity Relationship Diagram below. I used SQLite to design this database. The database includes four tables: states, episodes, events, event types, and fatalities. The states table stores state FIPS code and state names, and the primary key is `state_fips`. The episodes table's primary key is `episode_id` which tells which weather episode a specific event was in. The fatalities table includes `fatality_id`, which is the primary key, and `event_id`, which is a foreign key from the events table. The event types table inclued `event_type`, which is the primary key and tells the classification of the weather event, and `event_id`, which is a foreign key from the event table. The final table in the database is the event table, which is the central table as it contains information for individual weather events that are used in the analysis. For this table, the primary key is `event_id` and `episode_id`, `state_fips`, and `event_type` are all foreign keys in this table. 


![Figure 1: Entity Relationship Diagram for Database](figures/storm_ERD.png)


### 3.2 Data Cleaning and Preperation


Several steps were taken to improve data consistency and readability and ensure the data was ready for analysis. All data cleaning and preparation steps were performed in Python using pandas before loading the data into the SQLite database. This data cleaning project was all done in the `clean_load_data.py` file.

As previously stated, I collected NOAA Storm Events data for each year from 2019 to 2023. Thus, my first step in data cleaning was to combine these 5 annual files into one dataset to analyze tornado activity across the five years. 

The next step was to convert property and crop damage estimates. NOAA initially represents some damage estimates using abbreviations like K (thousands), M (millions), and B (billions). Therefore, I converted these values into simple numeric amounts so property and crop values would be consistent for calculations.

Third, I standardized date formats by converting the beginning and ending date and time values to datetime format for consistency. This made sorting, comparison, and querying easier.

Next, I standardized the timezone labels, as this information was presented inconsistently across the files. However, it was not necessary to convert all timestamps to the same timezone, as this is not required for my analysis.

To handle missing values and duplicates, I first checked for missing values and handled them according to the type of information. For example, missing damage estimates were treated as zero, while other missing information, such as dates, was left as missing to avoid introducing misleading values. Additionally, I categorized missing event types as "Unknown". As for duplicates, I checked only the event and fatality fields, and for these I checked whether there were duplicate identifiers in the `event_id` and `fatality_id` fields to ensure that an event or fatality was not incorrectly counted twice. 

Finally, I standardized state FIPS codes. This was especially important as the `state_fips` field is used prominently in my analysis. I cleaned these and put them in a consistent format so event records could be accurately connected to the states lookup table. This allowed me to compare tornado counts by state. Additionally, to address entries in the `STATES` column that were not states but rather bodies of water or territories, I started by defining the 50 valid U.S. states, as well as DC. Records whose geography did not align with one of the 50 states or DC were retained in the dataset but assigned a `NULL` state FIPS code. This approach best supports my project, as it retained original event information while ensuring state-level comparisons are possible and include only valid state geographic units.

After cleaning, I organized the data into related tables and loaded it into the SQLite database. The final database included 336,017 weather events and 5,593 fatalities over the five-year study period. Within the weather events, 7444 records were identified as tornadoes.


### 3.3 SQL Queries and Analysis


SQL was used to query the SQLite database and summarize tornado activity over the five years. Specifically, it was used to answer my two research questions about the geographic distribution and intensity of tornadoes during this period, and to analyze whether there was a relationship between the states with many tornadoes and the intensity of tornadoes in those states. 

Several SQL operations were used to answer the research questions:

1. Counting tornado events by state: A `JOIN` was used to connect the `events` table with the `states` lookup table through their shared standardized state FIPS codes. The query then filtered records to those with `event_type` = "Tornado", grouped them by state, and ordered the results in descending order by the number of tornadoes in each state. 

2. Counting tornadoes by EF rating: The `events` table was filtered to include only tornadoes. The tornado events were then grouped by EF scale rating and ordered by that rating.

3. Comparing tornado intensity by state: Similar to the first query, a `JOIN` was used to connect the `events` table with the `states` lookup table through their shared standardized state FIPS codes. The query then grouped tornado events by state and EF rating, counted the number of tornadoes in each combination, and ordered the results by state and EF rating.

After writing these database queries, pandas retrieved the results and organized them into DataFrames. Then, Matplotlib generated visualizations of these results, including a bar graph of the ten states with the most tornadoes, a bar graph of tornado distribution across EF ratings, and a stacked bar graph showing EF scale distributions across the states with the most tornadoes.


## 4. Results and Discussion


### 4.1 Geographic Distribution of Tornadoes


As a reminder, the first research question is which states recorded the most tornadoes from 2019 to 2023. Figure 2 below shows the top ten states with the most tornadoes recorded during this period. All but one of these states (Minnesota) fall within the definitions of Tornado Alley and Dixie Alley outlined by the National Centers for Environmental Information. Indeed, Minnesota is just north of Iowa, where the cutoff is defined. This may indicate that the definition of Tornado Alley could be more comprehensive if expanded north to include Minnesota.

Mississippi has the most tornadoes, followed closely by Texas, but, importantly, Mississippi is much smaller than Texas, so tornadoes per land area are much higher in Mississippi. Texas is notable because parts of it fall within the definitions of both Tornado Alley and Dixie Alley. Thus, the top 3 states with the most tornado events in these five years all fall in Dixie Alley, as the third state is Alabama. This supports recent conversations about Tornado Alley shifting away from the Great Plains states and toward the southeastern states. 


![Figure 2: States with the Most Tornadoes (2019-2023)](figures/top_10_states.png)


These states have the most tornadoes in the country because contrasting air masses frequently collide in this region, with cold, dry air from the north and west meeting warm, moist air from the Gulf of Mexico. These collisions produce strong, violent thunderstorms that set the stage for tornado development.


### 4.2 Distribution Across the EF Scale


My second research question is: How were tornadoes distributed across the EF scale for this period? Looking at Figure 3, most tornadoes fall in the lowest two EF-scale classifications, with 74.9% in the bottom two levels, EF-0 and EF-1. The number of tornadoes in the higher classification levels is dramatically lower, with 9.3% EF-2, 2.2% EF-3, 0.4% EF-4, and no tornadoes classified EF-5 in this period. Additionally, 13.2% of the tornadoes are classified as EF-U, meaning their ratings have not been verified. 

These real-world results reflect common understanding that strong and violent tornadoes are very rare. This dataset also supports the National Centers for Environmental Information's finding that about 95% of all United States tornadoes are classified below EF-3, indicating that most events classified as EF-U likely fall in these lower-intensity categories. Additionally, only about 0.1% of all tornadoes are EF-5, so it is not uncommon to have no EF-5 tornadoes in a year, as seen in this five-year 2019-2023 stretch.


![Figure 3: Tornadoes Across the EF Scale (2019-2023)](figures/tornadoes_by_ef_scale.png)


For the final part of the analysis, Figure 4 below was generated to show the distribution of tornado intensity in the ten states with the most tornadoes. This was generated to see whether the states with the most tornadoes also tend to have more intense tornadoes. This stacked bar chart indicates no consistent trend, with all the states in the top ten having similar distributions of tornado intensity. One notable point is that Mississippi, the state with the most tornadoes overall, has the most EF-4 tornadoes, suggesting a possible connection. Still, there is not enough evidence to conclude this with certainty.


![Figure 4: EF Scale Distribution Across the Top 10 States (2019-2023)](figures/ef_scale_by_state.png)


### 4.3 Limitations


This analysis has several limitations. First, the five-year study period (2019-2023) may not capture long-term patterns of tornado events, especially since certain weather phenomena/patterns can last for many years. Second, a centralized agency does not collect this data; rather, it aggregates data from smaller local or statewide sources. This matters because differences in reporting and documentation may affect recorded tornado counts across states. Additionally, it is important to note that the EF scale relies on observed damage rather than direct wind levels, so this rating system can be limited in capturing the full scope of tornadoes. Finally, this analysis considers raw tornado counts rather than a metric adjusted for land area or population, and thus does not fully capture individual risk of facing a tornado. Despite these limitations, the analysis still provides a useful overview of recorded tornado frequency by state and EF-scale distribution across states during the study period.


## 5. Conclusion


This project examined which states experienced the most tornadoes and how tornadoes were distributed across the EF scale from 2019 to 2023. Mississippi had the most tornadoes in this period, followed closely by Texas and Alabama. As for intensity, EF-0 tornadoes were the most common, followed closely by EF-1 tornadoes.

Overall, the findings show that tornado frequency varies across states, while most tornadoes are less intense, being rated EF-0 or EF-1. Future research could examine a longer time period, adjust tornado counts by state geographic area, and explore the relationships between tornado intensity and fatalities or property damage.


## References


Brennan, R., & Snider, S. (2026, May 4). *The ‘new tornado alley’: Increased risks and what homeowners should know in 2026.* U.S. News & World Report. https://www.usnews.com/insurance/homeowners-insurance/new-tornado-alley-2026-shifting-risks

Kuhne, M. (n.d.). *What is Tornado Alley?* AccuWeather. https://www.accuweather.com/en/weather-news/what-is-tornado-alley-2/432271

National Centers for Environmental Information. (n.d.). *Storm events database: Frequently asked questions.* National Oceanic and Atmospheric Administration. https://www.ncei.noaa.gov/access/storm-events-database/faq/

National Centers for Environmental Information. (n.d.). *United States tornado alley.* National Oceanic and Atmospheric Administration. https://www.ncei.noaa.gov/access/monitoring/tornadoes/tornado-alley


# Part III: Appendix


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
