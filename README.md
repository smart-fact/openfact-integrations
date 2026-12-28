# OpenFACT | Integrations

## Order Check

[Try the offline browser example](https://openfact.co.uk/order-check/) or connect an [OpenFACT Core](https://openfact.co.uk/core/) terminal. The PC reads the local CSV on every scan. It never writes to the orders file. Start with sample data on a trusted bench.

1. In Core settings.toml choose OPENFACT_PROFILE = "order-check". Power cycle. Attach the keyboard-mode scanner to the **computer** and set an Enter suffix. Connect the Pico by USB data cable.
2. In a Python 3.9+ virtual environment run the commands below from this directory. Use the port list to find the Pico **data** port, separate from the REPL. Replace the example port with your own. If the two interfaces are unclear, check the USB interface descriptions before sending anything.
3. Focus the running bridge terminal. Type 14284 or scan the [sample sheet](https://openfact.co.uk/assets/sheets/14284.svg). JOB-14284 and JOB 14284 also work. For a keyboard-only preview run python3 order_check.py without a port. Press Ctrl+C to stop.
4. Change the 14284 row to HOLD in a copy of orders.csv and scan again. The record is only checked on scan. Use an atomic file replacement for updates. A printed job number does not encode the revision. Compare the displayed letter with the paper.

```sh
python3 -m pip install pyserial
python3 -m serial.tools.list_ports -v
cp orders.csv trial.csv
python3 order_check.py --port /dev/ttyACM1 --orders trial.csv
python3 -m unittest
```

The [CircuitPython USB CDC](https://docs.circuitpython.org/en/latest/shared-bindings/usb_cdc/index.html) data interface receives newline-terminated ASCII. WAIT clears the result on start or scan. OC1 14284 READY 8 B 0905 carries job, status, kits, revision and local host time HHMM. Valid states are READY, CHECK, HOLD and CANCELLED. Use CHECK when a revision needs review. UNKNOWN means no match. ERROR means unusable records, including duplicate jobs. Results expire on the device after 30 seconds or clear on USB data disconnect. Check the source system before acting on a status. No direct scanner host or live order service is included.

## Workstation exports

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

## Licence

Under the Apache License 2.0. [LICENSING.md](LICENSING.md) says which covers what, and whose the other parts are. This is experimental work and comes without a warranty. [OpenFACT project guide](https://openfact.co.uk/)

## Replay an archived connected trial

With Python 3.9 or newer, run `python3 replay.py` for the bundled synthetic example. It reads logs from the archived arrival-only trial. Use worklog.py above for a new Events download from the [connected factory](https://openfact.co.uk/connected-factory/). Run `python3 -m unittest` to compare the recorded arrivals with the companion CSV and test inconsistent observations.

The example has 15 observations, two refused presses and three accepted arrivals for JOB-14284. The final state is REVIEW. The replay checks the example's sequence, known clipboard, hold, route order, tote profile, arithmetic and dashboard state. Sequence numbers start at one. Use a single complete session per file. This local consistency check cannot prove that an event came from hardware or that a kit was dispatched.
