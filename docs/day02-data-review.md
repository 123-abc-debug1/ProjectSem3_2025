# Day 2 | Data source review

The provisional dataset is [day1-simulated.csv](../data/day1-simulated.csv). It was generated with a fixed seed of 42 by [day1_data.py](../scripts/day1_data.py). The simulation uses daily variation for air temperature and relative humidity and a drying trend for soil moisture, with random noise. It represents a no-watering scenario with synthetic timestamps. Its patterns and any later model results describe this simulation.

## Input checks

| Check | Observed result |
|---|---|
| Source | 672 rows marked synthetic |
| Time range (UTC) | 2025-01-01 00:00 through 2025-01-14 23:30 |
| Sampling | 30 minutes between observations, with 0 irregular intervals |
| Duplicate timestamps | 0 |
| Rows with blank fields | 0 |
| Air temperature | 17.13 to 27.09 °C |
| Air relative humidity | 48.29 to 75.74% |
| Soil moisture | 31.96 to 58.57% |

## Physical collection option

Hardware availability is pending. If a Raspberry Pi and suitable sensors are available, first confirm the sensor models and verify a timestamped reading for soil moisture, air temperature, and air relative humidity. An analog soil probe needs a compatible ADC. Then record readings every 30 minutes for at least 48 hours without watering and keep the raw file separate from the synthetic CSV. Save a setup photo and an initial terminal reading as report evidence if physical collection is performed.

The synthetic CSV is ready for the next data preparation step if physical collection is unavailable. Keep the source label and raw file when creating any processed output.
