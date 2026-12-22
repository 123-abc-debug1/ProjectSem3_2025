# Day 2 | Data source review

The forecast models use [day1-simulated.csv](../data/day1-simulated.csv). It was generated with a fixed seed of 42 by [day1_data.py](../scripts/day1_data.py). The simulation uses daily variation for air temperature and relative humidity and a drying trend for soil moisture, with random noise. It represents a no-watering scenario with synthetic timestamps. The dates describe the simulated drying period. Git history records the project timeline separately.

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

## How the data were used

[Data preparation](../scripts/prepare_no_watering.py) preserves the original CSV and writes [all 672 rows](../data/no-watering-clean.csv) with the source label and a trailing soil moisture mean. The [forecast comparison](lstm-comparison.md) covers the last two days of this series.

The [Wokwi demonstration](../simulation/) uses a separate, interactive sensor model. Changing its soil moisture slider tests the Pico sampling code. The demonstration supplies no training or test rows. No physical soil moisture measurements were collected.
