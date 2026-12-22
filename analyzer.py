import argparse
import sys
import json 
import re
import csv
                                                                     
IPV4_PATTERN = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")    

def write_csv_report(output_path: str, failed_counts: dict[str, int], threshold: int) -> None:
    # Write one row per IP with explicit headers for downstream tools.
    with open(output_path, mode="w", encoding="utf-8", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["ip", "failed_attempts", "threshold", "alert"])

        for ip, count in failed_counts.items():
            is_alert = count >= threshold
            writer.writerow([ip, count, threshold, is_alert])

def count_failed_logins(log_lines):

    failed_counts = {}                                                          # Store IP addresses and their failed login counts  

    for line in log_lines:            
        normalized_line = line.lower()                                           
        if "failed password" in normalized_line or "invalid user" in normalized_line:                                              # Check if the line indicates a failed login attempt                                                                            
            match = IPV4_PATTERN.search(line)                                   # Looks for an ipv4 address                                                                      
            if match:
                ip = match.group(0)                                              # Extract the IP address
                if ip in failed_counts:                                          # Count failed attempts per IP
                    failed_counts[ip] += 1
                else:
                    failed_counts[ip] = 1
    return failed_counts


def main():

    parser = argparse.ArgumentParser(description="Analyze auth log files.")                         
    parser.add_argument("logfile", help="Path to the auth log file")
    parser.add_argument("--threshold", type=int, default=3, help="Failed login alert threshold")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    parser.add_argument("--csv", type=str, default=None, help="Export the analysis results to a CSV file at the given path.",
)
    args = parser.parse_args()

    try:
        with open(args.logfile, "r", encoding="utf-8") as log_file:                                       
            failed_counts = count_failed_logins(log_file)
            
        if args.csv:
            try:
                write_csv_report(args.csv, failed_counts, args.threshold)
            except OSError as exc:
                print(f"Error: Could not write CSV file '{args.csv}': {exc}", file=sys.stderr)
                sys.exit(1)
            return
        
        if args.json:                                                                    # JSON output for pipelines
            json_dump = {"threshold": args.threshold, "failed_counts": failed_counts}
            print(json.dumps(json_dump, indent=2))
        else:
            for ip, count in failed_counts.items():                                      # Print summary of failed login attempts per IP
                if count >= args.threshold:
                    print(f"ALERT: {ip} has {count} failed login attempts!")
                else:
                    print(f"Normal: {ip} has only {count} failed login attempt(s).")        

    except FileNotFoundError:                                                            # Handle missing log file error
        print(f"Error: The file '{args.logfile}' was not found.")
        sys.exit(1)


if __name__ == "__main__":
    main()