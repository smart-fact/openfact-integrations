"""Independently replay the connected factory's synthetic JSON Lines export."""
import argparse
from datetime import datetime
import json
from pathlib import Path

ROUTE = ('Cutting', 'Assembly', 'Packing')
CARDS = {'JOB-14283': 'D1 1 01020305', 'JOB-14284': 'D1 2 01020306',
         'JOB-14285': 'D1 3 01020307'}
TOTES = {'014': ('JOB-14284', 640, 16), '015': ('JOB-14285', 590, 12)}


def replay(lines):
    steps = dict.fromkeys(CARDS, 0)
    selected, tote, quantity = None, '014', 14
    accepted = []
    rejected = 0
    count = 0
    for count, line in enumerate(lines, 1):
        def check(condition, detail):
            if not condition:
                raise ValueError(f'Line {count} - {detail}')

        event = json.loads(line)
        check(isinstance(event, dict) and event.get('seq') == count, 'out of sequence')
        job, kind = event['job'], event['type']
        datetime.strptime(event['utc'], '%Y-%m-%dT%H:%M:%S.%fZ')
        check(job in CARDS, 'unknown job')
        held = job == 'JOB-14283'
        if kind == 'dock.selected':
            check(event['packet'] == CARDS[job] and event['hold'] is held, 'clipboard mismatch')
            selected = job
        check(selected == job, 'inactive job')
        if kind in ('station.arrival', 'station.rejected'):
            check(event['station'] in ROUTE, 'unknown station')
            valid = not held and steps[job] < 3 and ROUTE[steps[job]] == event['station']
            check(valid == (kind == 'station.arrival'), 'invalid arrival decision')
            if valid:
                steps[job] += 1
                accepted.append({k: event[k] for k in ('type', 'job', 'station', 'utc')})
            else:
                rejected += 1
        elif kind == 'scale.reading':
            tote = event['box']
            check(tote in TOTES, 'unknown tote')
            owner, tare, _ = TOTES[tote]
            check(owner == event['box_job'] and tare == event['tare_g'], 'tote mismatch')
            net = event['net_g']
            check(type(net) is int and net >= 0 and net + tare == event['gross_g'], 'mass mismatch')
            nearest = (net + 40) // 80
            quantity = nearest if abs(net - nearest * 80) <= 5 else None
            check(quantity == event['parts'], 'quantity mismatch')
        elif kind != 'dock.selected':
            raise ValueError(f'Line {count} - unknown event')
        owner, _, target = TOTES[tote]
        if held:
            status = 'HOLD'
        elif owner != job:
            status = 'WRONG TOTE'
        elif quantity is None:
            status = 'CHECK WEIGHT'
        elif steps[job] < 3:
            status = 'IN PROGRESS'
        elif quantity != target:
            status = 'SHORT' if quantity < target else 'OVER'
        else:
            status = 'REVIEW'
        check(steps[job] == event['stage'] and status == event['status'], 'dashboard mismatch')
    if not count:
        raise ValueError('Empty event stream')
    return dict(events=count, job=selected, status=status, rejected=rejected, arrivals=accepted)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', nargs='?', default=Path(__file__).with_name('examples') / 'factory.jsonl')
    args = parser.parse_args()
    try:
        with open(args.file, encoding='utf-8') as stream:
            print(json.dumps(replay(stream), indent=2))
    except (KeyError, OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
