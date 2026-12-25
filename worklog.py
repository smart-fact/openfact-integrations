"""Print a CSV summary of confirmed operations from a single workstation session."""
import csv
import json
import sys

ROUTE = ['CUT-01', 'ASM-02', 'PACK-01']


def operations(lines):
    progress = {}
    active = None
    requested = False
    for n, line in enumerate(lines, 1):
        e = json.loads(line)
        key = e['job'], e['station'], e['operator']
        if e['seq'] != n:
            raise ValueError(f'Unexpected sequence at line {n}')
        kind = e['type']
        if kind == 'started':
            if active or e['stage'] != progress.get(e['job'], 0) or ROUTE[e['stage']] != e['station']:
                raise ValueError(f'Unexpected start at line {n}')
            active = key
            wait = e['wait_ms']
        elif kind in ('requested', 'cancel', 'pause', 'problem', 'resolve', 'resumed'):
            if active != key:
                raise ValueError(f'Unexpected operator action at line {n}')
            requested = kind == 'requested'
        elif kind == 'completed':
            if (active != key or not requested or e['source'] != 'screen'
                    or e['stage'] != progress.get(e['job'], 0) + 1 or e['phase'] != 'COMPLETE'):
                raise ValueError(f'Unexpected completion at line {n}')
            progress[e['job']] = e['stage']
            yield (*key, e['utc'], wait, e['work_ms'], e['pause_ms'], e['problem_ms'])
            active = None
            requested = False


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as source:
        rows = list(operations(source))
    writer = csv.writer(sys.stdout)
    writer.writerow(['job', 'station', 'operator', 'completed_utc', 'wait_ms',
                     'work_ms', 'pause_ms', 'problem_ms'])
    writer.writerows(rows)
