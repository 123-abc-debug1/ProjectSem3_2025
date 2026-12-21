"""Create and validate the Day 1 synthetic observations."""
import argparse
import csv
import math
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

FIELDS = ("timestamp", "temperature_c", "relative_humidity_pct", "soil_moisture_pct", "source")
INTERVAL = timedelta(minutes=30)


def generate(path):
    rng = random.Random(42)
    start = datetime.fromisoformat("2025-01-01T00:00:00+00:00")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        for index in range(14 * 48):
            cycle = math.sin(2 * math.pi * (index % 48 - 16) / 48)
            temperature = 22 + 4 * cycle + rng.gauss(0, 0.35)
            humidity = 62 - 10 * cycle + rng.gauss(0, 1.2)
            moisture = 58 - 35 * (1 - math.exp(-index / 520)) - 0.45 * cycle
            moisture += rng.gauss(0, 0.28)
            writer.writerow((start + index * INTERVAL, f"{temperature:.2f}",
                             f"{humidity:.2f}", f"{moisture:.2f}", "synthetic"))
    print(f"Created 672 synthetic observations: {path.as_posix()}")


def validate(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("unexpected CSV headers")
        first = previous = None
        count = 0
        for row in reader:
            line = reader.line_num
            stamp = datetime.fromisoformat(row["timestamp"])
            if stamp.utcoffset() is None or (previous and stamp - previous != INTERVAL):
                raise ValueError(f"row {line}: expected timezone and a 30-minute interval")
            for field, low, high in (
                ("temperature_c", -40, 85),
                ("relative_humidity_pct", 0, 100),
                ("soil_moisture_pct", 0, 100),
            ):
                if not low <= float(row[field]) <= high:
                    raise ValueError(f"row {line}: {field} out of range")
            if row["source"] != "synthetic" or None in row:
                raise ValueError(f"row {line}: expected a synthetic observation")
            first = first or stamp
            previous = stamp
            count += 1
        if first is None or previous - first < timedelta(days=2):
            raise ValueError("dataset must span at least 48 hours")
        print(f"PASS: {count} synthetic observations at 30-minute intervals")
        print(f"Range: {first.isoformat()} to {previous.isoformat()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("generate", "validate"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "generate":
            generate(args.path)
        else:
            validate(args.path)
    except FileNotFoundError:
        print(f"ERROR: CSV file not found: {args.path.as_posix()}", file=sys.stderr)
        return 1
    except (OSError, TypeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
