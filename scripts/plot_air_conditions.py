"""Plot the air temperature and relative humidity of the simulated series."""
import csv
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from day1_data import validate

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/day1-simulated.csv"
OUTPUT = ROOT / "docs/figures/air-temperature-humidity.png"


def main():
    validate(RAW)
    with RAW.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))

    image = Image.new("RGB", (1500, 900), "white")
    draw = ImageDraw.Draw(image)
    title = ImageFont.load_default(size=41)
    label = ImageFont.load_default(size=27)
    tick_font = ImageFont.load_default(size=23)
    ink, muted, grid = "#202020", "#444444", "#DDDDDD"
    left, right = 115, 1430
    draw.text((left, 40), "Air temperature and relative humidity", font=title, fill=ink)
    draw.text((left, 98), "Simulated no-watering scenario | 672 half-hourly readings",
              font=tick_font, fill=muted)

    def x_pos(index):
        return left + (right - left) * index / (len(rows) - 1)

    panels = (
        ("A  Air temperature (deg C)", "temperature_c", 180, 410, [16, 19, 22, 25, 28]),
        ("B  Air relative humidity (%)", "relative_humidity_pct", 520, 750, [45, 55, 65, 75, 80]),
    )
    day_ticks = range(0, len(rows), 96)
    start = datetime.fromisoformat(rows[0]["timestamp"])
    for title_text, field, top, bottom, ticks in panels:
        values = [float(row[field]) for row in rows]
        lower, upper = ticks[0], ticks[-1]
        if not lower <= min(values) <= max(values) <= upper:
            raise ValueError(f"{field} is outside its display range")

        def y_pos(value):
            return bottom - (bottom - top) * (value - lower) / (upper - lower)

        draw.text((left, top - 37), title_text, font=label, fill=ink)
        for tick in ticks:
            y = y_pos(tick)
            draw.line((left, y, right, y), fill=grid, width=2)
            draw.text((left - 12, y), str(tick), font=tick_font, fill=muted, anchor="rm")
        for i in day_ticks:
            x = x_pos(i)
            draw.line((x, top, x, bottom), fill=grid, width=1)
            if bottom == panels[-1][3]:
                date = datetime.fromisoformat(rows[i]["timestamp"])
                draw.text((x, bottom + 13), f"Day {(date - start).days + 1}",
                          font=tick_font, fill=muted, anchor="mt")
        draw.line((left, top, left, bottom, right, bottom), fill=muted, width=2)
        draw.line([(x_pos(i), y_pos(value)) for i, value in enumerate(values)],
                  fill=ink, width=3)
    draw.text((765, 837), "Simulation time (UTC)", font=label, fill=ink, anchor="mm")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, dpi=(160, 160))


if __name__ == "__main__":
    main()
