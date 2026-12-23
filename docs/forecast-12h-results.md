# 12-hour air temperature and relative-humidity forecasts

This is a separate forecast task from the existing 30-minute soil-moisture comparison. It uses the same 672-row synthetic no-watering series.
The target is the air temperature or relative humidity 24 half-hour samples (12 hours) after the forecast origin. At each test origin, only readings available at that origin are used. The linear model uses the latest four-feature observation; the LSTM uses the latest six observations (three hours).
Target timestamps are split chronologically: days 1-10 for training, 11-12 for validation, and 13-14 for testing. Input scaling and LSTM target scaling are fitted on training data only. Each method is evaluated on the same 96 test targets for each variable.
All readings are synthetic. The results do not establish performance with a physical sensor.

LSTM configuration: one layer with 16 units, Adam learning rate 0.003, seed 42; validation MSE selected the epoch separately for each target (temperature: 99; relative humidity: 98) from 100 epochs.

## Test errors

| Target | Unit | Persistence MAE | Persistence RMSE | Linear MAE | Linear RMSE | LSTM MAE | LSTM RMSE |
|---|---|---:|---:|---:|---:|---:|---:|
| Air temperature | °C | 5.1041 | 5.6978 | 0.3840 | 0.4803 | 0.3260 | 0.4083 |
| Air relative humidity | % | 12.9803 | 14.4385 | 1.0326 | 1.3146 | 1.0651 | 1.3396 |

![12-hour forecast comparison](docs/figures/forecast-12h-temperature-humidity.png)

