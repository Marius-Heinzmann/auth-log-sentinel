# auth-log-sentinel

![Run Tests](https://github.com/Marius-Heinzmann/auth-log-sentinel/actions/workflows/tests.yml/badge.svg)

A lightweight Python CLI tool that scans Linux SSH authentication logs (`auth.log`) for repeated failed login attempts and flags suspicious IP addresses.

Built from scratch using only the Python standard library for runtime – no external runtime dependencies, no AI-generated boilerplate.

## Features

- **CLI argument parsing:** Pass any log file path via `logfile` and control behavior with `argparse` (`--help`, `--threshold`, `--json`, `--csv`).
- **Failed login filtering:** Scans log entries line by line for `failed password` and `invalid user` events (case-insensitive matching).
- **IP extraction & counting:** Parses the source IP address from standard `sshd` log lines and tracks attempts per IP in a dictionary (`failed_counts`).
- **Threshold-based alerting:** Flags IPs that reach or exceed a configurable threshold (default: `3`) and marks others as normal.
- **JSON output mode:** Optional `--json` flag outputs `threshold` and `failed_counts` as formatted JSON for automation and pipelines.
- **CSV report export:** Optional `--csv <path>` flag writes `ip,failed_attempts,threshold,alert` rows to a CSV file with `OSError` handling.
- **Clean error handling:** Handles missing arguments via `argparse` and nonexistent files or failed CSV writes using `sys.exit(1)` instead of crashing with a traceback.

## Requirements

- Python 3.x (no external packages required to run `analyzer.py`)
- `pytest` (optional, for running the test suite)

## Usage

```bash
# Default run (alert threshold: 3)
python3 analyzer.py tests/sample_auth.log

# Custom alert threshold
python3 analyzer.py tests/sample_auth.log --threshold 5

# Structured JSON output (e.g., for scripts or pipelines)
python3 analyzer.py tests/sample_auth.log --json

# Export report as CSV (with custom alert threshold)
python3 analyzer.py tests/sample_auth.log --threshold 2 --csv report.csv
```

**Example text output:**

```text
ALERT: 192.168.1.10 has 4 failed login attempts!
Normal: 10.0.0.5 has only 1 failed login attempt(s).
```

**Example JSON output (`--json`):**

```json
{
  "threshold": 3,
  "failed_counts": {
    "192.168.1.10": 4,
    "10.0.0.5": 1
  }
}
```

**Example CSV output (`--csv report.csv`):**

```csv
ip,failed_attempts,threshold,alert
192.168.1.10,4,3,True
10.0.0.5,1,3,False
```

**Error handling examples:**

```text
python3 analyzer.py
-> usage: analyzer.py [-h] [--threshold THRESHOLD] [--json] [--csv CSV] logfile
-> analyzer.py: error: the following arguments are required: logfile

python3 analyzer.py missing.log
-> Error: The file 'missing.log' was not found.
```

## Testing

Set up a local virtual environment and run the test suite from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip pytest
pytest -v
```

GitHub Actions automatically runs `pytest -v` on pushes and pull requests to `main`.

Current `tests/test_analyzer.py` coverage includes:
- `count_failed_logins()`: grouping failed attempts by IPv4 address, empty input (`[]`), non-matching lines, missing IPv4 addresses, single-pass generator/iterator consumption, and `invalid user` log entries
- `main()`: missing file exit code (`SystemExit(1)`), `--threshold` text output, `--json` output, and `--csv` report output

## Releases

- `v0.4.0` – Added `invalid user` log matching, optional `--csv <path>` export with `OSError` handling, and CLI CSV test coverage (10 passing tests).
- `v0.3.0` – Added CLI tests for `main()` covering missing files, `--threshold` text output, and JSON output.
- `v0.2.0` – Refactored log parsing, added `pytest` suite, configured GitHub Actions CI, and fixed the status badge.

## Current Limitations

- Matches lines containing `"failed password"` or `"invalid user"` (case-insensitive), which can be broad for non-SSH lines, and extracts the first IPv4 match per line via `IPV4_PATTERN` (no strict `0–255` octet validation or IPv6 support yet).
- `.log` files are ignored by `.gitignore`, so sample fixtures like `tests/sample_auth.log` require an explicit exception (e.g., `!tests/sample_auth.log`) or `git add -f`.

## Roadmap

- Add a `pytest` test for `OSError` handling on invalid `--csv` paths
- Support IPv6 addresses and stricter IP validation

---

*Part of my hands-on learning journey in Python, Linux administration, and Cybersecurity fundamentals.*