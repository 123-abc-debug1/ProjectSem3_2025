"""Compare 12-hour temperature and relative-humidity forecasts.

The existing 30-minute soil-moisture experiment is left unchanged. This
additional task predicts air temperature and relative humidity 24 samples
after each forecast origin, using the same chronological day partitions.
"""
import csv
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from linear_regression import FEATURES, min_max_parameters, metrics, normalize_inputs
from lstm import EPOCHS, HIDDEN, SEED, fit, forward

ROOT = Path(__file__).resolve().parents[1]
HORIZON = 24  # 24 * 30 minutes = 12 hours
WINDOW = 6
TARGETS = (("temperature_c", "Air temperature", "°C", 0),
           ("relative_humidity_pct", "Air relative humidity", "%", 1))


def load_data():
    with (ROOT / "data/no-watering-clean.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    timestamps = [datetime.fromisoformat(row["timestamp"]) for row in rows]
    features = np.asarray([[float(row[name]) for name in FEATURES] for row in rows])
    if len(rows) != 672 or not np.isfinite(features).all():
        raise ValueError("Expected 672 finite synthetic observations")
    if any(b - a != timedelta(minutes=30) for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("Expected one observation every 30 minutes")
    return timestamps, features


def forecast_inputs(features, target_indices):
    origins = target_indices - HORIZON
    if np.any(origins < WINDOW - 1):
        raise ValueError("A forecast origin does not have six history readings")
    minimum, span = min_max_parameters(features[origins])
    normalized = (features - minimum) / span
    normalized[:, :2] = np.clip(normalized[:, :2], 0, 1)
    windows = np.stack([normalized[i - WINDOW + 1:i + 1] for i in origins])
    return origins, normalized[origins], windows


def linear_predict(x, train_mask, target):
    design = np.column_stack((np.ones(len(x)), x))
    coefficients, _, rank, _ = np.linalg.lstsq(design[train_mask], target[train_mask], rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Training design is rank deficient")
    return design @ coefficients


def plot_results(times, observed, predictions):
    image = Image.new("RGB", (1600, 1120), "white")
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.load_default(size=42)
    font = ImageFont.load_default(size=24)
    small = ImageFont.load_default(size=20)
    ink, muted = "#172C43", "#53667A"
    draw.text((100, 38), "12-hour air-condition forecasts", font=title_font, fill=ink)
    draw.text((100, 92), "Synthetic no-watering data | held-out target days 13-14", font=font, fill=muted)
    colours = {"Observed": "#A75321", "Linear regression": "#00668A",
               "LSTM": "#71388C", "Persistence": "#667788"}
    for name, colour, x in (("Observed", colours["Observed"], 110),
                            ("Linear regression", colours["Linear regression"], 310),
                            ("LSTM", colours["LSTM"], 620),
                            ("Persistence", colours["Persistence"], 790)):
        draw.line((x, 145, x + 36, 145), fill=colour, width=5)
        draw.text((x + 45, 145), name, font=small, fill=ink, anchor="lm")

    panels = (("Air temperature", "°C", observed["temperature_c"],
               predictions["temperature_c"], 205, 575),
              ("Air relative humidity", "%", observed["relative_humidity_pct"],
               predictions["relative_humidity_pct"], 700, 1070))
    for label, unit, actual, pred, top, bottom in panels:
        left, right = 115, 1510
        draw.text((left, top - 48), f"{label} ({unit})", font=font, fill=ink)
        all_values = np.concatenate([actual, *pred.values()])
        low = float(np.floor(all_values.min() - 1))
        high = float(np.ceil(all_values.max() + 1))
        if high <= low:
            high = low + 1

        def px(index):
            return left + (right - left) * index / max(1, len(actual) - 1)

        def py(value):
            return bottom - (bottom - top) * (value - low) / (high - low)

        for tick in np.linspace(low, high, 5):
            y = py(tick)
            draw.line((left, y, right, y), fill="#DCE4EB", width=2)
            draw.text((left - 12, y), f"{tick:.0f}", font=small, fill=muted, anchor="rm")
        draw.line((left, top, left, bottom, right, bottom), fill=muted, width=2)
        for index in range(0, len(times), 24):
            draw.text((px(index), bottom + 10), times[index].strftime("Day %d %H:%M"),
                      font=small, fill=muted, anchor="mt")
        series = [(actual, colours["Observed"]),
                  (pred["linear"], colours["Linear regression"]),
                  (pred["lstm"], colours["LSTM"]),
                  (pred["persistence"], colours["Persistence"])]
        for values, colour in series:
            draw.line([(px(i), py(value)) for i, value in enumerate(values)],
                      fill=colour, width=3)

    draw.text((800, 1105), "Target timestamps in simulation time (UTC)",
              font=small, fill=ink, anchor="mm")
    output = ROOT / "docs/figures/forecast-12h-temperature-humidity.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, dpi=(160, 160))
    return output


def main():
    timestamps, features = load_data()
    # The timestamp being predicted determines the split. The forecast origin
    # is exactly 12 hours earlier, so no target uses observations from after it.
    target_indices = np.arange(HORIZON + WINDOW - 1, len(timestamps))
    origins, x, windows = forecast_inputs(features, target_indices)
    target_times = [timestamps[i] for i in target_indices]
    day = np.asarray([(t - timestamps[0]).days + 1 for t in target_times])
    train = day <= 10
    validation = (day > 10) & (day <= 12)
    test = day > 12
    if (train.sum(), validation.sum(), test.sum()) != (451, 96, 96):
        raise ValueError("Unexpected chronological target counts")

    output_rows = []
    all_observed, all_predictions = {}, {}
    report = [
        "# 12-hour air temperature and relative-humidity forecasts", "",
        "This is a separate forecast task from the existing 30-minute soil-moisture comparison. It uses the same 672-row synthetic no-watering series.",
        "The target is the air temperature or relative humidity 24 half-hour samples (12 hours) after the forecast origin. At each test origin, only readings available at that origin are used. The linear model uses the latest four-feature observation; the LSTM uses the latest six observations (three hours).",
        "Target timestamps are split chronologically: days 1-10 for training, 11-12 for validation, and 13-14 for testing. Input scaling and LSTM target scaling are fitted on training data only. Each method is evaluated on the same 96 test targets for each variable.",
        "All readings are synthetic. The results do not establish performance with a physical sensor.", "",
    ]
    metric_rows = []
    for column, label, unit, feature_column in TARGETS:
        target = features[target_indices, feature_column]
        linear = linear_predict(x, train, target)
        target_min, target_span = min_max_parameters(target[train, None])
        scaled_target = (target - target_min[0]) / target_span[0]
        params, best_epoch = fit(windows[train], scaled_target[train],
                                 windows[validation], scaled_target[validation])
        lstm = forward(windows, params)[0] * target_span[0] + target_min[0]
        persistence = features[origins, feature_column]
        all_observed[column] = target[test]
        all_predictions[column] = {"linear": linear[test], "lstm": lstm[test],
                                   "persistence": persistence[test]}
        metric_rows.append((label, unit, metrics(target[test], persistence[test]),
                            metrics(target[test], linear[test]), metrics(target[test], lstm[test])))
        if column == TARGETS[0][0]:
            chosen_epochs = best_epoch
        output_rows.append((column, target[test], linear[test], lstm[test], persistence[test]))

    report.extend([
        f"LSTM configuration: one layer with {HIDDEN} units, Adam learning rate 0.003, seed {SEED}; validation MSE selected the epoch separately for each target (temperature: {chosen_epochs}; relative humidity: {best_epoch}) from {EPOCHS} epochs.",
        "", "## Test errors", "",
        "| Target | Unit | Persistence MAE | Persistence RMSE | Linear MAE | Linear RMSE | LSTM MAE | LSTM RMSE |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ])
    for label, unit, persistence, linear, lstm in metric_rows:
        report.append(f"| {label} | {unit} | {persistence[0]:.4f} | {persistence[1]:.4f} | {linear[0]:.4f} | {linear[1]:.4f} | {lstm[0]:.4f} | {lstm[1]:.4f} |")

    csv_path = ROOT / "data/forecast-12h-test.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("target_timestamp", "temperature_observed_c", "temperature_linear_c",
                         "temperature_lstm_c", "temperature_persistence_c",
                         "relative_humidity_observed_pct", "relative_humidity_linear_pct",
                         "relative_humidity_lstm_pct", "relative_humidity_persistence_pct"))
        for i, time in enumerate(t for t, keep in zip(target_times, test) if keep):
            writer.writerow((time.isoformat(),
                             *(f"{array[i]:.8f}" for array in [all_observed["temperature_c"],
                               all_predictions["temperature_c"]["linear"],
                               all_predictions["temperature_c"]["lstm"],
                               all_predictions["temperature_c"]["persistence"],
                               all_observed["relative_humidity_pct"],
                               all_predictions["relative_humidity_pct"]["linear"],
                               all_predictions["relative_humidity_pct"]["lstm"],
                               all_predictions["relative_humidity_pct"]["persistence"]])))

    figure = plot_results([t for t, keep in zip(target_times, test) if keep],
                          all_observed, all_predictions)
    report.extend(["", f"![12-hour forecast comparison]({figure.relative_to(ROOT).as_posix()})", ""])
    results_path = ROOT / "docs/forecast-12h-results.md"
    results_path.write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report[:12]))
    print(f"\nWrote {test.sum()} shared test targets per variable.")
    print(f"CSV: {csv_path}")
    print(f"Figure: {figure}")
    print(f"Results: {results_path}")


if __name__ == "__main__":
    main()

