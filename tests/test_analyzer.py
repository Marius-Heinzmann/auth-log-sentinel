from analyzer import count_failed_logins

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