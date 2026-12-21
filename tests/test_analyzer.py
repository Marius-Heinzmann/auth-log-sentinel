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
    pass