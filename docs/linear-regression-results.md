# Linear regression baseline

Synthetic no-watering scenario. Forecast horizon: 30 minutes. The target is the next raw soil moisture reading.
Inputs are the current air temperature, relative humidity, raw soil moisture, and its trailing mean.
Min-max parameters are fitted on training inputs only. Air temperature and relative humidity are clipped to [0, 1]. Soil moisture inputs retain values outside the training range.
Partitions are assigned by target timestamp. A boundary forecast can use the preceding observed reading.
Testing uses one-step-ahead forecasts with the latest actual observation available at each step.
Persistence predicts the next reading will equal the latest raw reading.

## Descriptive statistics over all 672 observations

| Variable | Mean | Minimum | Maximum | Population SD |
|---|---:|---:|---:|---:|
| Air temperature (C) | 21.99 | 17.13 | 27.09 | 2.85 |
| Air relative humidity (%) | 62.01 | 48.29 | 75.74 | 7.25 |
| Soil moisture (%) | 42.66 | 31.96 | 58.57 | 7.28 |

## Forecast error (percentage points)

| Split | Target days | Count | Linear MAE | Linear RMSE | Persistence MAE | Persistence RMSE |
|---|---|---:|---:|---:|---:|---:|
| Train | 1-10 | 479 | 0.2618 | 0.3258 | 0.3123 | 0.3895 |
| Validation | 11-12 | 96 | 0.2540 | 0.3178 | 0.2816 | 0.3529 |
| Test | 13-14 | 96 | 0.3113 | 0.3816 | 0.3621 | 0.4690 |

These errors characterize the synthetic series and one-step evaluation.

[Test forecast figure](figures/linear-regression-test.png)
