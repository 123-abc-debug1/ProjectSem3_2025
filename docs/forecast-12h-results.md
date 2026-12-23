# 12-hour air temperature and relative-humidity forecasts

This is a separate forecast task from the existing 30-minute soil-moisture comparison. It uses the same 672-row synthetic no-watering series.
The target is the air temperature or relative humidity 24 half-hour samples (12 hours) after the forecast origin. At each test origin, only readings available at that origin are used. The linear model uses the latest four-feature observation; the LSTM uses the six latest observations sampled every 30 minutes.
Target timestamps are split chronologically: days 1-10 for training, 11-12 for validation, and 13-14 for testing. Input scaling and LSTM target scaling are fitted on training data only. Each method is evaluated on the same 96 test targets for each variable.
All readings are synthetic. The results do not establish performance with a physical sensor.

LSTM configuration: one layer with 16 units, Adam learning rate 0.003, seed 42; validation MSE selected the epoch separately for each target (temperature: 96; relative humidity: 98) from 100 epochs.

## Test errors

| Target | Unit | Persistence MAE | Persistence RMSE | Linear MAE | Linear RMSE | LSTM MAE | LSTM RMSE |
|---|---|---:|---:|---:|---:|---:|---:|
| Air temperature | °C | 5.1041 | 5.6978 | 0.3830 | 0.4794 | 0.3291 | 0.4110 |
| Air relative humidity | % | 12.9803 | 14.4385 | 1.0301 | 1.3105 | 1.0460 | 1.3122 |

![12-hour forecast comparison](figures/forecast-12h-temperature-humidity.png)
