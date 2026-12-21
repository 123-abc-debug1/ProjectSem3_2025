"""Train a single-layer LSTM on six observed readings."""
import csv
from datetime import datetime, timedelta

import numpy as np

from linear_regression import (
    FEATURES, ROOT, TARGET, metrics, min_max_parameters, normalize_inputs, plot_predictions,
)

WINDOW = 6
HIDDEN = 16
SEED = 42
EPOCHS = 100


def forward(x, params):
    weights, bias, output, intercept = params
    h = np.zeros((len(x), HIDDEN))
    c = h.copy()
    steps = []
    for sample in x.transpose(1, 0, 2):
        z = np.column_stack((sample, h))
        gates = z @ weights + bias
        i, f, o = np.split(1 / (1 + np.exp(-np.clip(gates[:, :3 * HIDDEN], -40, 40))), 3, axis=1)
        g = np.tanh(gates[:, 3 * HIDDEN:])
        previous = c
        c = f * previous + i * g
        h = o * np.tanh(c)
        steps.append((z, previous, c, i, f, o, g))
    return h @ output + intercept, (h, steps)


def gradients(x, y, params):
    predicted, (h, steps) = forward(x, params)
    weights, bias, output, _ = params
    error = 2 * (predicted - y) / len(y)
    dw, db = np.zeros_like(weights), np.zeros_like(bias)
    dh, dc = error[:, None] * output, np.zeros_like(h)
    for z, previous, c, i, f, o, g in reversed(steps):
        state = np.tanh(c)
        dc = dc + dh * o * (1 - state ** 2)
        dgate = np.column_stack((
            dc * g * i * (1 - i),
            dc * previous * f * (1 - f),
            dh * state * o * (1 - o),
            dc * i * (1 - g ** 2),
        ))
        dw += z.T @ dgate
        db += dgate.sum(axis=0)
        dh = dgate @ weights[len(FEATURES):].T
        dc = dc * f
    return dw, db, h.T @ error, np.array(error.sum())


def fit(x, y, validation_x, validation_y):
    rng = np.random.default_rng(SEED)
    params = [
        rng.normal(0, 0.15, (len(FEATURES) + HIDDEN, 4 * HIDDEN)),
        np.zeros(4 * HIDDEN),
        rng.normal(0, 0.15, HIDDEN),
        np.zeros(()),
    ]
    params[1][HIDDEN:2 * HIDDEN] = 1
    first = [np.zeros_like(p) for p in params]
    second = [np.zeros_like(p) for p in params]
    update, best_loss = 0, float("inf")
    for epoch in range(1, EPOCHS + 1):
        for batch in np.array_split(rng.permutation(len(x)), 8):
            update += 1
            for p, m, v, grad in zip(params, first, second, gradients(x[batch], y[batch], params)):
                m *= 0.9
                m += 0.1 * grad
                v *= 0.999
                v += 0.001 * grad ** 2
                p -= 0.003 * (m / (1 - 0.9 ** update)) / (np.sqrt(v / (1 - 0.999 ** update)) + 1e-8)
        residual = forward(validation_x, params)[0] - validation_y
        loss = np.mean(residual ** 2)
        if loss < best_loss:
            best, best_epoch, best_loss = [p.copy() for p in params], epoch, loss
    return best, best_epoch


def load_csv(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    rows = load_csv("data/no-watering-clean.csv")
    baseline = load_csv("data/linear-regression-test.csv")
    timestamps = [datetime.fromisoformat(row["timestamp"]) for row in rows]
    features = np.array([[float(row[name]) for name in FEATURES] for row in rows])
    targets = np.array([float(row[TARGET]) for row in rows[WINDOW:]])
    target_times = timestamps[WINDOW:]
    day = np.array([(time - timestamps[0]).days + 1 for time in target_times])
    train, validation, test = day <= 10, (day > 10) & (day <= 12), day > 12

    # The last training target is at index 479. Its input ends at index 478.
    train_end = WINDOW + int(train.sum()) - 1
    train_features = features[:train_end]
    x = normalize_inputs(features, train_features)
    windows = np.stack([x[i - WINDOW:i] for i in range(WINDOW, len(x))])
    minimum, span = min_max_parameters(targets[train])
    y = (targets - minimum) / span
    params, best_epoch = fit(windows[train], y[train], windows[validation], y[validation])
    actual = targets[test]
    predicted = forward(windows[test], params)[0] * span + minimum
    times = [time for time, selected in zip(target_times, test) if selected]
    linear = np.array([float(row["predicted_pct"]) for row in baseline])
    persistence = np.array([float(row["persistence_pct"]) for row in baseline])
    if len(times) != 96 or len(baseline) != len(times) or not np.isfinite(predicted).all():
        raise ValueError("Unexpected test coverage or prediction values")
    for row, time, value in zip(baseline, times, actual):
        if datetime.fromisoformat(row["target_timestamp"]) != time or float(row["observed_pct"]) != value:
            raise ValueError("Test data does not match the linear regression baseline")
    if any(b - a != timedelta(minutes=30) for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("Expected 30-minute sample intervals")

    path = ROOT / "data/lstm-test.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("target_timestamp", "observed_pct", "linear_pct", "lstm_pct", "persistence_pct"))
        for time, value, linear_value, lstm_value, last_value in zip(times, actual, linear, predicted, persistence):
            writer.writerow((time.isoformat(), f"{value:.2f}", f"{linear_value:.8f}", f"{lstm_value:.8f}", f"{last_value:.2f}"))

    lines = [
        "# LSTM and linear regression comparison", "",
        "Synthetic no-watering series. Both models forecast the next raw soil moisture reading 30 minutes ahead using observations available at forecast time.",
        "The LSTM uses six consecutive readings of the same four inputs used by the linear model. Input and target min-max scaling use training data only. Temperature and relative humidity inputs are clipped to [0, 1]. Soil moisture inputs and targets retain values outside the training range.",
        f"A single LSTM layer with {HIDDEN} units was trained with Adam (learning rate 0.003, seed {SEED}). Epoch {best_epoch} of {EPOCHS} was selected by validation MSE.",
        f"Target days 1-10, 11-12, and 13-14 contain {train.sum()}, {validation.sum()}, and {test.sum()} LSTM forecasts respectively. Six initial observations supply the first input sequence.",
        "The evaluation uses the same 96 test targets for every method and updates inputs with observed readings at each step.",
        "", "| Test method | MAE (percentage points) | RMSE (percentage points) |",
        "|---|---:|---:|",
    ]
    for name, values in (("Persistence", persistence), ("Linear regression", linear), ("LSTM", predicted)):
        mae, rmse = metrics(actual, values)
        lines.append(f"| {name} | {mae:.4f} | {rmse:.4f} |")
    lines.extend(["", "[Test forecast comparison](figures/model-comparison-test.png)"])
    (ROOT / "docs/lstm-comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    plot_predictions(times, actual, linear, lstm=predicted)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
