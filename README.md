# ProjectSem3_2025

This project predicts the next soil moisture reading 30 minutes ahead during a simulated drying period without watering. **Linear regression had the lowest error** on the 96 test readings. The result applies to one synthetic series and one chronological split.

## Forecast results

All three methods use the same test timestamps and the latest available observations. Persistence repeats the most recent raw soil moisture reading. Both error measures are in percentage points.

| Method | Mean absolute error | Root mean squared error |
| --- | ---: | ---: |
| Linear regression | 0.3113 | 0.3816 |
| Persistence | 0.3621 | 0.4690 |
| LSTM | 0.8035 | 0.9013 |

![Observed and predicted soil moisture on the final two simulated days](docs/figures/model-comparison-test.png)

See the [test predictions](data/lstm-test.csv), [descriptive statistics and linear baseline](docs/linear-regression-results.md) and [LSTM evaluation](docs/lstm-comparison.md).

## Twelve-hour air forecasts

To address the temperature and humidity trend requirement, a separate experiment predicts air temperature and relative humidity 12 hours ahead. Linear regression and LSTM use the same 96 held-out target timestamps for each variable. Input scaling is fitted on training data only. The readings remain synthetic; this analysis does not validate physical sensors.

![Observed and predicted air temperature and relative humidity 12 hours ahead](docs/figures/forecast-12h-temperature-humidity.png)

See the [12-hour results and errors](docs/forecast-12h-results.md) and [test predictions](data/forecast-12h-test.csv). Run `python scripts/forecast_12h.py` to regenerate these outputs.

## Data and preprocessing

The [original CSV](data/day1-simulated.csv) contains 672 synthetic observations at 30-minute intervals over 14 simulated days. A Python generator produced this series independently of the Wokwi circuit. The [data review](docs/day02-data-review.md) documents the source and validation checks.

The [cleaned CSV](data/no-watering-clean.csv) retains every row and adds a trailing mean of up to six soil moisture readings. Each forecast uses temperature, relative humidity, raw soil moisture and the trailing mean. The LSTM uses six consecutive observations of those four features.

Target days 1–10 form the training set, days 11–12 the validation set and days 13–14 the test set. Min–max scaling uses training data only. Air temperature and relative humidity are clipped to [0, 1]. Soil moisture can fall outside the training range. Each prediction is evaluated against the next raw reading.

[Air temperature and relative humidity](docs/figures/air-temperature-humidity.png)

[Soil moisture before and after smoothing](docs/figures/no-watering-denoising.png)

## Reproduce the analysis

Run these commands from the repository root in a Python environment with NumPy and Pillow. The results above were reproduced with Python 3.12, NumPy 2.3.5 and Pillow 13.0.0. The scripts regenerate the processed data, figures and model summaries while preserving the original CSV.

```powershell
python scripts/day1_data.py validate data/day1-simulated.csv
python scripts/prepare_no_watering.py
python scripts/plot_air_conditions.py
python scripts/linear_regression.py
python scripts/lstm.py
python scripts/forecast_12h.py
```

Run the linear model first because the LSTM script checks its test timestamps and observed values against the linear model's output. To regenerate the raw series separately, run `python scripts/day1_data.py generate data/recreated.csv` with an unused output path.

The [validation log](docs/evidence/day01.txt) and [validation image](docs/evidence/01-data-validation.png) include an intentional missing-file check. That check exits with code 1.

## Wokwi sensor demonstration

The [simulation](simulation/) uses a Raspberry Pi Pico, a simulated I²C soil probe at address `0x36` and a DHT22. It tests how the sampling code responds to a controlled change. The physical Raspberry Pi and soil probe have not been assembled or tested.

1. Open a Pico MicroPython project in Wokwi and add [soil.chip.c](simulation/soil.chip.c) and [soil.chip.json](simulation/soil.chip.json).
2. Replace the project files with [main.py](simulation/main.py) and [diagram.json](simulation/diagram.json). Start the simulation and watch the serial output.
3. After four readings, move the soil probe slider from 65% to 30%. The raw reading should change from 690 to 480 while the DHT22 stays at 24 °C and 55% relative humidity.

## Sprint and submission status

The [Sprint backlog](docs/sprint-backlog.md) tracks one two-week Sprint. The [Excel workbook](docs/sprint-burndown.xlsx) compares the original 28-hour plan with a **simulated 18-hour schedule**. The green line shows the unused time budget. The separate **Actual Effort** sheet records retrospective estimates. No daily timesheet was kept.

The English report is in draft. The video, final PDF and submission review remain open.

