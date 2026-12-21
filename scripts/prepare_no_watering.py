"""Prepare the synthetic no-watering data and draw its comparison figure."""
import csv
from collections import deque
from datetime import datetime
from pathlib import Path
from statistics import mean

from PIL import Image, ImageDraw, ImageFont

from day1_data import validate

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/day1-simulated.csv"
CLEAN = ROOT / "data/no-watering-clean.csv"
FIGURE = ROOT / "docs/figures/no-watering-denoising.png"
WINDOW = 6


def prepare_csv():
    validate(RAW)
    with RAW.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        original_fields = list(reader.fieldnames)
        rows = list(reader)

    window = deque(maxlen=WINDOW)
    for row in rows:
        row["timestamp"] = datetime.fromisoformat(row["timestamp"]).isoformat()
        window.append(float(row["soil_moisture_pct"]))
        row["soil_moisture_smoothed_pct"] = f"{mean(window):.4f}"

    with CLEAN.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, original_fields + ["soil_moisture_smoothed_pct"])
        writer.writeheader()
        writer.writerows(rows)
    return rows


def draw_comparison(rows):
    canvas = Image.new("RGB", (1600, 920), "white")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=25)
    title_font = ImageFont.load_default(size=42)
    draw.text((115, 50), "Soil moisture during simulated drying", font=title_font, fill="#172C43")
    draw.text((115, 110), "No-watering scenario | 30-minute samples", font=font, fill="#53667A")

    timestamps = [datetime.fromisoformat(row["timestamp"]) for row in rows]
    raw = [float(row["soil_moisture_pct"]) for row in rows]
    smooth = [float(row["soil_moisture_smoothed_pct"]) for row in rows]
    left, right = 135, 1510
    raw_color, smooth_color = "#A75321", "#00668A"
    for color, label, x in ((raw_color, "Raw readings", 135),
                            (smooth_color, "Trailing mean (6 readings)", 455)):
        draw.line((x, 170, x + 44, 170), fill=color, width=5)
        draw.text((x + 57, 170), label, font=font, fill="#172C43", anchor="lm")

    for title, first, last, top, bottom, ticks in (
        ("A  Full 14-day series", 0, 671, 230, 425, [30, 40, 50, 60]),
        ("B  Detail of simulation days 5 and 6", 192, 287, 550, 785, [42, 44, 46, 48]),
    ):
        draw.text((left, top - 35), title, font=font, fill="#172C43")
        minimum = min(min(raw[first:last + 1]), min(smooth[first:last + 1]), ticks[0])
        maximum = max(max(raw[first:last + 1]), max(smooth[first:last + 1]), ticks[-1])

        def x_pos(index):
            return left + (right - left) * (index - first) / (last - first)

        def y_pos(value):
            return bottom - (bottom - top) * (value - minimum) / (maximum - minimum)

        for tick in ticks:
            y = y_pos(tick)
            draw.line((left, y, right, y), fill="#DAE2EA", width=2)
            draw.text((left - 14, y), str(tick), font=font, fill="#53667A", anchor="rm")
        draw.line((left, top, left, bottom, right, bottom), fill="#53667A", width=2)
        draw.text((left - 10, top - 10), "%", font=font, fill="#53667A", anchor="rs")
        tick_step = 96 if first == 0 else 24
        for index in range(first, last + 1, tick_step):
            timestamp = timestamps[index]
            label = (f"Day {(timestamp - timestamps[0]).days + 1}" if first == 0
                     else f"Day {(timestamp - timestamps[0]).days + 1}, {timestamp:%H:%M}")
            draw.text((x_pos(index), bottom + 9), label, font=font, fill="#53667A", anchor="mt")
        for values, color, width in ((raw, raw_color, 2), (smooth, smooth_color, 4)):
            draw.line([(x_pos(i), y_pos(values[i])) for i in range(first, last + 1)],
                      fill=color, width=width)

    draw.text((800, 880), "Simulation time (UTC)", font=font, fill="#172C43", anchor="mm")
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(FIGURE, dpi=(160, 160))


if __name__ == "__main__":
    observations = prepare_csv()
    draw_comparison(observations)
    print(f"Wrote {len(observations)} cleaned rows and the denoising comparison figure.")


