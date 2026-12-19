# auth-log-sentinel

A lightweight Python CLI tool that scans Linux SSH authentication logs (`auth.log`) for repeated failed login attempts and flags suspicious IP addresses.

Built from scratch using only the Python standard library – no external dependencies, no AI-generated boilerplate.

## Features

- **Flexible log input:** Pass any log file path via command-line argument (`sys.argv`).
- **Failed login filtering:** Scans log entries line by line for `Failed password` events.
- **IP extraction & counting:** Parses the source IP address from standard `sshd` log lines and tracks attempts per IP using a dictionary.
- **Threshold-based alerting:** Flags IPs that reach or exceed a configurable threshold (default: `3` attempts) and marks others as unauffällig / low-risk.
- **Basic error handling:** Handles missing CLI arguments and nonexistent files cleanly using `sys.exit(1)` and `try/except FileNotFoundError` instead of crashing with a traceback.

## Requirements

- Python 3.x
- No external packages required

## Usage

```bash
python3 analyzer.py <path-to-log-file>

## Current Limitations

This is an intentionally simple v1 learning project:
- Expects standard `sshd` log formatting where the IP address sits at position `-4` from the end of a split line.
- Threshold is currently defined in the script (`schwellenwert = 3`).
- `.log` files are ignored by `.gitignore` by default, so you should provide your own test log file (or create a small `sample_auth.log`).

## Roadmap

- Add `argparse` support (e.g., `--threshold` and `--help`)
- Support more SSH log variants (e.g., `invalid user` entries)
- Add optional JSON/CSV report export
- Write basic unit tests