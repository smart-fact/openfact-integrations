# OpenFACT | Integrations

Run python3 worklog.py examples/workstation.jsonl with Python 3.9+ or pass an Events download from the workstation or tabletop factory. Expect three confirmed operations for 14284 in the sample. Each CSV row gives the job, station, operator, completion time and separate waiting, working, paused and problem durations in milliseconds. Incomplete operations stay out of the summary. Use trusted local exports only.

## Archived arrival exports

Convert a [tabletop factory](https://github.com/smart-fact/openfact-tabletop-factory) CSV export into one JSON object per arrival using Python 3.9 or newer. The example runs locally and sends nothing.

```sh
python3 arrivals.py sample.csv
```

Expect three records, starting with this one.

```json
{"type": "station.arrival", "job": "JOB-101", "station": "Cutting", "utc": "2026-01-01T09:00:00.000Z"}
```

To use a fresh export, move a sample job through all three stations in the browser and export CSV. Save it as `demo.csv` and run `python3 arrivals.py demo.csv > demo.jsonl`. The converter checks the fields before printing. It preserves the export order and does not deduplicate repeated imports.

Packing means arrival at the packing station. It gives no evidence of dispatch. The event name is illustrative. There is no hosted API or released MQTT, Node-RED or SmartFACT connector.

## Release status

Local development material. No open licence has been assigned yet. [OpenFACT project guide](https://openfact.co.uk/)

## Replay an archived connected trial

With Python 3.9 or newer, run `python3 replay.py` for the bundled synthetic example. It reads logs from the archived arrival-only trial. Use worklog.py above for a new Events download from the [connected factory](https://openfact.co.uk/connected-factory/). Run `python3 -m unittest` to compare the recorded arrivals with the companion CSV and test inconsistent observations.

The example has 15 observations, two refused presses and three accepted arrivals for JOB-14284. The final state is REVIEW. The replay checks the example's sequence, known clipboard, hold, route order, tote profile, arithmetic and dashboard state. Sequence numbers start at one. Use a single complete session per file. This local consistency check cannot prove that an event came from hardware or that a kit was dispatched.
