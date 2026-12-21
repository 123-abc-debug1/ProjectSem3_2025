# LSTM and linear regression comparison

Synthetic no-watering series. Both models forecast the next raw soil moisture reading 30 minutes ahead using observations available at forecast time.
The LSTM uses six consecutive readings of the same four inputs used by the linear model. Input and target scaling are fitted on training data only.
A single LSTM layer with 16 units was trained with Adam (learning rate 0.003, seed 42). Epoch 88 of 100 was selected by validation MSE.
Target days 1-10, 11-12, and 13-14 contain 474, 96, and 96 LSTM forecasts respectively. Six initial observations supply the first input sequence.
The evaluation uses the same 96 test targets for every method and updates inputs with observed readings at each step.

| Test method | MAE (percentage points) | RMSE (percentage points) |
|---|---:|---:|
| Persistence | 0.3621 | 0.4690 |
| Linear regression | 0.3113 | 0.3816 |
| LSTM | 1.4258 | 1.5096 |

[Test forecast comparison](figures/model-comparison-test.png)
