# auth-log-sentinel

A lightweight Python CLI tool that scans Linux SSH authentication logs (`auth.log`) for repeated failed login attempts and flags suspicious IP addresses.

Built from scratch using only the Python standard library – no external dependencies, no AI-generated boilerplate.

## Features

- **Flexible log input:** Pass any log file path via command-line argument (`sys.argv[1]`).
- **Failed login filtering:** Scans log entries line by line for `Failed password` events.
- **IP extraction & counting:** Parses the source IP address from standard `sshd` log lines and tracks attempts per IP in a dictionary (`counts`).
- **Threshold-based alerting:** Flags IPs that reach or exceed a configurable threshold (default: `threshold = 3`) and marks others as normal.
- **Clean error handling:** Handles missing CLI arguments and nonexistent files using `sys.exit(1)` and `try/except FileNotFoundError` instead of crashing with a traceback.

## Requirements

- Python 3.x
- No external packages required

## Usage

```bash
python3 analyzer.py <path-to-log-file>
```

### Example

```bash
python3 analyzer.py sample_auth.log
```

**Example output:**

```text
ALERT: 203.0.113.42 has 5 failed login attempts!
Normal: 203.0.113.46 has only 1 failed login attempt(s).
```

**Error handling examples:**

```bash
python3 analyzer.py
# -> Error: Please provide a log file.
# -> Usage: python3 analyzer.py <filename>

python3 analyzer.py missing.log
# -> Error: The file 'missing.log' was not found.
```

## Current Limitations

This is an intentionally simple v1 learning project:
- Expects standard `sshd` log formatting where the IP address sits at position `-4` from the end of a split line.
- Threshold is currently defined in the script (`threshold = 3`).
- `.log` files are ignored by `.gitignore` by default, so you should provide your own test log file (or create a small `sample_auth.log`).

## Roadmap

- Add `argparse` support (e.g., `--threshold` and `--help`)
- Support more SSH log variants (e.g., `invalid user` entries)
- Add optional JSON/CSV report export
- Write basic unit tests

---

*Part of my hands-on learning journey in Python, Linux administration, and Cybersecurity fundamentals.*