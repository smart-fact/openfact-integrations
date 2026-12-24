"""Convert a tabletop CSV export into local JSON Lines."""
import argparse
import csv
import json
import re
from datetime import datetime


def arrivals(stream):
    rows = csv.reader(stream)
    if next(rows, None) != ["job", "station", "utc"]:
        raise ValueError("Expected the tabletop job,station,utc header")
    for row in rows:
        if len(row) != 3:
            raise ValueError(f"Invalid row {rows.line_num}")
        job, station, utc = row
        if not re.fullmatch(r"JOB-[0-9]{3,}", job) or station not in ("Cutting", "Assembly", "Packing"):
            raise ValueError(f"Invalid job or station on row {rows.line_num}")
        datetime.strptime(utc, "%Y-%m-%dT%H:%M:%S.%fZ")
        yield {"type": "station.arrival", "job": job, "station": station, "utc": utc}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export")
    args = parser.parse_args()
    try:
        with open(args.export, encoding="utf-8-sig", newline="") as source:
            records = list(arrivals(source))
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    for record in records:
        print(json.dumps(record))
