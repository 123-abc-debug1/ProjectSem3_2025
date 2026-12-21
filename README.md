# ProjectSem3_2025

Individual sprint project investigating soil moisture over time without watering, alongside air temperature and relative humidity. Day 1 establishes the repository, sprint plan, working dataset, and validation evidence.

Run from the repository root with Python 3:

```powershell
py scripts/day1_data.py generate data/day1-simulated.csv
py scripts/day1_data.py validate data/day1-simulated.csv
py scripts/day1_data.py validate data/missing.csv
```

The last command intentionally checks missing-file handling and should exit with code 1. The CSV contains 672 half-hourly synthetic observations across 14 calendar dates. The timestamps are fixed simulation inputs. Soil moisture is a simulated percentage, temperature is in degrees Celsius, and air relative humidity is a percentage. The series represents a no-watering scenario. It is suitable for testing the analysis workflow. Raspberry Pi observations and hardware setup are pending.

See [Sprint backlog](docs/sprint-backlog.md), [Sprint workbook](docs/sprint-burndown.xlsx), and [Day 1 evidence](docs/evidence/day01.txt).

The [validation evidence image](docs/evidence/01-data-validation.png) is rendered from the recorded command output.

See the [Day 2 data source review](docs/day02-data-review.md) for the input checks and physical collection option.
