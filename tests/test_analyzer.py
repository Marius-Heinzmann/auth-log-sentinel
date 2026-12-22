from analyzer import count_failed_logins
from analyzer import main
import sys
import pytest
import json
import csv

def test_count_failed_logins_groups_by_ip():
    lines = [
        "Dec 21 15:00:01 server sshd[101]: Failed password for invalid user admin from 192.168.1.10 port 51234 ssh2",
        "Dec 21 15:00:05 server sshd[102]: Failed password for root from 192.168.1.10 port 51235 ssh2",
        "Dec 21 15:01:10 server sshd[103]: Failed password for user1 from 10.0.0.5 port 44321 ssh2",
        "Dec 21 15:02:00 server sshd[104]: Accepted password for marius from 192.168.1.50 port 52000 ssh2",
    ]
    result = count_failed_logins(lines)
    assert result == {"192.168.1.10": 2, "10.0.0.5": 1}


def test_empty_input():
    lines = []
    result = count_failed_logins(lines)
    assert result == {}

def test_no_matching_lines():
    lines = [
        "",
        "Dec 21 15:02:00 server sshd[104]: Accepted password for marius from 192.168.1.50 port 52000 ssh2",
        "Dec 21 15:03:12 server systemd[1]: Started OpenSSH server daemon.",
    ]
    result = count_failed_logins(lines)
    assert result == {}

def test_failed_password_without_ipv4():
    lines = [
        "Dec 21 15:04:01 server sshd[105]: Failed password for invalid user admin from 2001:db8::1 port 51234 ssh2",
        "Dec 21 15:04:09 server sshd[106]: Failed password for root from unknown-host ssh2",
    ]
    result = count_failed_logins(lines)
    assert result == {}

def test_generator_input():
    lines = [
        "Dec 21 15:00:01 server sshd[101]: Failed password for invalid user admin from 192.168.1.10 port 51234 ssh2",
        "Dec 21 15:00:05 server sshd[102]: Failed password for root from 192.168.1.10 port 51235 ssh2",
        "Dec 21 15:01:10 server sshd[103]: Failed password for user1 from 10.0.0.5 port 44321 ssh2",
    ]
    line_stream = (line for line in lines)

    result = count_failed_logins(line_stream)

    assert result == {"192.168.1.10": 2, "10.0.0.5": 1}

def test_main_missing_file(monkeypatch, capsys):
    # 1. Simulate calling the script from the terminal
    monkeypatch.setattr(sys, "argv", ["analyzer.py", "does_not_exist.log"])

    # 2. Verify that main() exits with status code 1
    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    # 3. Capture console output and check the error message
    captured = capsys.readouterr()
    assert "not found" in captured.out  # oder captured.err, je nach deinem print()


def test_main_threshold_text_output(tmp_path, monkeypatch, capsys):
    # Create a temporary SSH auth log with mixed failure counts
    log_file = tmp_path / "auth.log"
    log_file.write_text(
        "\n".join([
            "Dec 21 15:00:01 server sshd[101]: Failed password for root from 192.168.1.10 port 51235 ssh2",
            "Dec 21 15:00:02 server sshd[102]: Failed password for root from 192.168.1.10 port 51236 ssh2",
            "Dec 21 15:00:03 server sshd[103]: Failed password for user1 from 10.0.0.5 port 44321 ssh2",
        ])
        + "\n",
        encoding="utf-8",
    )

    # Simulate CLI call with an explicit threshold
    monkeypatch.setattr(sys, "argv", ["analyzer.py", str(log_file), "--threshold", "2"])

    main()

    captured = capsys.readouterr()
    assert "ALERT:" in captured.out
    assert "192.168.1.10" in captured.out
    assert "Normal:" in captured.out
    assert "10.0.0.5" in captured.out

def test_main_json_output(tmp_path, monkeypatch, capsys):
    # Create a temporary log file with two failed attempts for one IP
    log_file = tmp_path / "auth.log"
    log_file.write_text(
        "\n".join([
            "Dec 21 15:00:01 server sshd[101]: Failed password for root from 192.168.1.10 port 51235 ssh2",
            "Dec 21 15:00:02 server sshd[102]: Failed password for root from 192.168.1.10 port 51236 ssh2",
        ])
        + "\n",
        encoding="utf-8",
    )

    # Simulate CLI call requesting JSON output
    monkeypatch.setattr(sys, "argv", ["analyzer.py", str(log_file), "--json"])

    main()

    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert payload["failed_counts"]["192.168.1.10"] == 2
    assert "threshold" in payload


def test_count_failed_logins_invalid_user():
    # Mix standard failed attempts, invalid user lines, and unrelated SSH entries.
    lines = [
        "Dec 22 14:10:01 server sshd[101]: Failed password for root from 192.168.1.10 port 51235 ssh2",
        "Dec 22 14:10:05 server sshd[102]: Failed password for invalid user admin from 192.168.1.10 port 51236 ssh2",
        "Dec 22 14:10:09 server sshd[103]: Invalid user deploy from 10.0.0.5 port 44321",
        "Dec 22 14:10:12 server sshd[104]: Accepted publickey for marius from 10.0.0.9 port 50000 ssh2",
    ]

    result = count_failed_logins(lines)

    assert result == {
        "192.168.1.10": 2,
        "10.0.0.5": 1,
    }

def test_main_csv_output(tmp_path, monkeypatch):
    log_file = tmp_path / "sample.log"
    log_file.write_text(
        "Dec 22 14:10:01 server sshd[101]: Failed password for root from 192.168.1.10 port 51235 ssh2\n"
        "Dec 22 14:10:05 server sshd[102]: Invalid user admin from 192.168.1.10 port 51236\n"
        "Dec 22 14:10:09 server sshd[103]: Failed password for guest from 10.0.0.5 port 44321 ssh2\n",
        encoding="utf-8",
    )
    csv_file = tmp_path / "report.csv"

    monkeypatch.setattr(
        sys,
        "argv",
        ["analyzer.py", str(log_file), "--threshold", "2", "--csv", str(csv_file)],
    )

    main()

    with open(csv_file, mode="r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))

    assert rows == [
        ["ip", "failed_attempts", "threshold", "alert"],
        ["192.168.1.10", "2", "2", "True"],
        ["10.0.0.5", "1", "2", "False"],
    ]