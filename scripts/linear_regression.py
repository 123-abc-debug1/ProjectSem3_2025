"""Fit and evaluate a 30-minute-ahead linear regression baseline."""
import csv
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ("temperature_c", "relative_humidity_pct", "soil_moisture_pct",
            "soil_moisture_smoothed_pct")
TARGET = "soil_moisture_pct"


def plot_predictions(times, actual, predicted, lstm=None):
    image = Image.new("RGB", (1500, 780), "white")
    draw = ImageDraw.Draw(image)
    title = ImageFont.load_default(size=43)
    font = ImageFont.load_default(size=25)
    ink, muted = "#172C43", "#53667A"
    heading = "Model comparison" if lstm is not None else "Linear regression"
    draw.text((110, 45), f"{heading} | 30-minute soil moisture forecast", font=title, fill=ink)
    draw.text((110, 107), "Simulation days 13-14 | Held-out no-watering observations", font=font, fill=muted)
    left, top, right, bottom = 110, 240, 1420, 640
    curves = [actual, predicted] if lstm is None else [actual, predicted, lstm]
    low = np.floor(min(curve.min() for curve in curves))
    high = np.ceil(max(curve.max() for curve in curves))

    def x_pos(index):
        return left + (right - left) * index / (len(times) - 1)

    def y_pos(value):
        return bottom - (bottom - top) * (value - low) / (high - low)

    for tick in range(int(low), int(high) + 1):
        y = y_pos(tick)
        draw.line((left, y, right, y), fill="#DBE4EC", width=2)
        draw.text((left - 12, y), str(tick), font=font, fill=muted, anchor="rm")
    draw.line((left, top, left, bottom, right, bottom), fill=muted, width=2)
    draw.text((left, 200), "Soil moisture (%)", font=font, fill=ink)
    for index in range(0, len(times), 24):
        draw.text((x_pos(index), 660), times[index].strftime("%b %d %H:%M"),
                  font=font, fill=muted, anchor="mt")
    draw.text((765, 730), "Simulation time (UTC)", font=font, fill=ink, anchor="mm")
    series = [
        (actual, "#A75321", "Observed simulation", 110),
        (predicted, "#00668A", "Linear regression", 440),
    ]
    if lstm is not None:
        series.append((lstm, "#71388C", "LSTM", 740))
    for values, color, label, legend_x in series:
        draw.line((legend_x, 165, legend_x + 44, 165), fill=color, width=5)
        draw.text((legend_x + 55, 165), label, font=font, fill=ink, anchor="lm")
        draw.line([(x_pos(i), y_pos(v)) for i, v in enumerate(values)], fill=color, width=4)
    filename = "model-comparison-test.png" if lstm is not None else "linear-regression-test.png"
    image.save(ROOT / "docs/figures" / filename, dpi=(160, 160))


def metrics(actual, predicted):
    residual = predicted - actual
    return np.mean(np.abs(residual)), np.sqrt(np.mean(residual ** 2))


def min_max_parameters(training):
    minimum = training.min(axis=0)
    span = training.max(axis=0) - minimum
    if np.any(span == 0):
        raise ValueError("Cannot scale a constant training variable")
    return minimum, span


def normalize_inputs(features, training):
    minimum, span = min_max_parameters(training)
    scaled = (features - minimum) / span
    # Bound air temperature and humidity without flattening late soil drying.
    scaled[:, :2] = np.clip(scaled[:, :2], 0, 1)
    return scaled


def main():
    with (ROOT / "data/no-watering-clean.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    timestamps = [datetime.fromisoformat(row["timestamp"]) for row in rows]
    if len(rows) != 672 or any(row["source"] != "synthetic" for row in rows):
        raise ValueError("Expected 672 synthetic observations")
    if any(b - a != timedelta(minutes=30) for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("Expected one reading every 30 minutes")

    features = np.array([[float(row[name]) for name in FEATURES] for row in rows])
    if not np.isfinite(features).all():
        raise ValueError("Non-finite model inputs")
    inputs, targets = features[:-1], features[1:, 2]
    target_times = timestamps[1:]
    day = np.array([(time - timestamps[0]).days + 1 for time in target_times])
    splits = {"Train": day <= 10, "Validation": (day > 10) & (day <= 12), "Test": day > 12}

    train = splits["Train"]
    normalized = normalize_inputs(inputs, inputs[train])
    design = np.column_stack((np.ones(len(inputs)), normalized))
    coefficients, _, rank, _ = np.linalg.lstsq(design[train], targets[train], rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Training design is rank deficient")
    predicted = design @ coefficients

    report = [
        "# Linear regression baseline",
        "",
        "Synthetic no-watering scenario. Forecast horizon: 30 minutes. The target is the next raw soil moisture reading.",
        "Inputs are the current air temperature, relative humidity, raw soil moisture, and its trailing mean.",
        "Min-max parameters are fitted on training inputs only. Air temperature and relative humidity are clipped to [0, 1]. Soil moisture inputs retain values outside the training range.",
        "Partitions are assigned by target timestamp. A boundary forecast can use the preceding observed reading.",
        "Testing uses one-step-ahead forecasts with the latest actual observation available at each step.",
        "Persistence predicts the next reading will equal the latest raw reading.",
        "",
        "## Descriptive statistics over all 672 observations",
        "",
        "| Variable | Mean | Minimum | Maximum | Population SD |",
        "|---|---:|---:|---:|---:|",
    ]
    for index, label in enumerate(("Air temperature (C)", "Air relative humidity (%)", "Soil moisture (%)")):
        column = features[:, index]
        report.append(f"| {label} | {column.mean():.2f} | {column.min():.2f} | {column.max():.2f} | {column.std():.2f} |")
    report.extend([
        "", "## Forecast error (percentage points)", "",
        "| Split | Target days | Count | Linear MAE | Linear RMSE | Persistence MAE | Persistence RMSE |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    for (label, selection), dates in zip(splits.items(), ("1-10", "11-12", "13-14")):
        linear = metrics(targets[selection], predicted[selection])
        persistence = metrics(targets[selection], inputs[selection, 2])
        report.append(f"| {label} | {dates} | {selection.sum()} | {linear[0]:.4f} | {linear[1]:.4f} | {persistence[0]:.4f} | {persistence[1]:.4f} |")
    report.extend(["", "These errors characterize the synthetic series and one-step evaluation.",
                   "", "[Test forecast figure](figures/linear-regression-test.png)"])
    (ROOT / "docs/linear-regression-results.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    test = splits["Test"]
    times = [time for time, selected in zip(target_times, test) if selected]
    path = ROOT / "data/linear-regression-test.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("target_timestamp", "observed_pct", "predicted_pct", "persistence_pct"))
        for time, actual, estimate, persistence in zip(times, targets[test], predicted[test], inputs[test, 2]):
            writer.writerow((time.isoformat(), f"{actual:.2f}", f"{estimate:.8f}", f"{persistence:.2f}"))
    plot_predictions(times, targets[test], predicted[test])


if __name__ == "__main__":
    main()
