# Audit Notes - offline_converter.py

## Summary
The original script had multiple correctness and runtime issues that prevented normal execution. The audited version keeps the intended UX (browse + convert + status) while fixing thread/queue/UI logic and improving maintainability.

## Key bugs found and fixed

1. **Missing imports**
   - `queue`, `threading`, and `tkinter as tk` were used but never imported.

2. **Incorrect conversion flow**
   - `start_conversion` started `run_conversion` directly (queue consumer), not `convert_file` (producer).
   - This meant no conversion result was produced.

3. **Invalid queue API usage**
   - `convert_queue.clear()` does not exist on `queue.Queue`.

4. **Undefined function reference**
   - `update_status(...)` was called but never defined.

5. **Selected file path corruption**
   - The code stored `"Selected: filename"` in the variable later passed as a file path.
   - This guaranteed path validation failures.

6. **Convert button remained disabled after file selection**
   - UX prevented expected conversion trigger flow.

7. **Thread-safety risk for UI updates**
   - Needed explicit queue polling from main thread to safely update Tkinter state.

## Improvements made

- Introduced a clear app class (`OfflineConverterApp`) with encapsulated state.
- Added robust queue polling loop via `root.after(...)`.
- Added conversion worker thread with backpressure handling (`queue.Full`).
- Added explicit status text transitions (`Converting...`, final result).
- Added unit tests for conversion behavior and error paths.
- Added type hints and docstrings for easier maintenance.

## Behavior preserved

- Core interaction model remains: browse file -> convert -> show result.
- Conversion still simulated by delay and success message.
