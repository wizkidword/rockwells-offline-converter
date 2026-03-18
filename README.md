# Offline Converter (Audited)

Audited and improved version of `offline_converter.py` from `scripts/!Audit`.

## What it does

- Opens a small Tkinter GUI
- Lets you select a local file
- Runs a simulated conversion in a background thread
- Shows conversion status in the UI

## Run

```bash
python3 offline_converter.py
```

## Test

```bash
pytest -q
```

## Notes

- Behavior is intentionally preserved as a simulated conversion (`time.sleep`) plus a success/error message.
- No third-party dependencies are required.
