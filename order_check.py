"""Read-only PC bridge for an OpenFACT Core USB data port."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import re
import sys

SAMPLE = Path(__file__).with_name('orders.csv')


def lookup(raw, path, now):
    match = re.fullmatch(r'(?:JOB[ -])?([0-9]{5})', raw.strip(), re.I | re.ASCII)
    if not match:
        return 'UNKNOWN'
    job = match.group(1)
    try:
        with path.open(newline='', encoding='utf-8-sig') as stream:
            rows = csv.reader(stream, strict=True)
            if next(rows, []) != ['job', 'status', 'kits', 'revision']:
                return 'ERROR'
            found = {}
            for key, status, kits, revision in rows:
                if (key in found or not re.fullmatch('[0-9]{5}', key)
                        or status not in ('READY', 'CHECK', 'HOLD', 'CANCELLED')
                        or not re.fullmatch('[1-9][0-9]{0,2}', kits)
                        or not re.fullmatch('[A-Z]', revision)):
                    return 'ERROR'
                found[key] = (status, kits, revision)
    except (OSError, ValueError, csv.Error):
        return 'ERROR'
    if job not in found:
        return 'UNKNOWN'
    return ' '.join(('OC1', job, *found[job], now.strftime('%H%M')))


def run(stream, port, path):
    def send(value):
        data = (value+'\n').encode('ascii')
        if port and port.write(data) != len(data):
            raise OSError('Incomplete serial write')
        print(value, flush=True)

    send('WAIT')
    for raw in stream:
        # Clear the previous indication before opening a potentially slow file.
        send('WAIT')
        send(lookup(raw, path, datetime.now()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--orders', type=Path, default=SAMPLE)
    parser.add_argument('--port', help='Pico USB CDC data port. Omit to preview locally.')
    args = parser.parse_args()
    if args.port:
        import serial
        with serial.Serial(args.port, 115200, write_timeout=2) as device:
            run(sys.stdin, device, args.orders)
    else:
        run(sys.stdin, None, args.orders)
