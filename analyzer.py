import argparse
import sys
import json 
import re

parser = argparse.ArgumentParser(description="Analyze auth log files.")                         
parser.add_argument("logfile", help="Path to the auth log file")
parser.add_argument("--threshold", type=int, default=3, help="Failed login alert threshold")
parser.add_argument("--json", action="store_true", help="Output results as JSON")
args = parser.parse_args()

failed_counts = {}                                                                  # Store IP addresses and their failed login counts          
ipv4_pattern = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")                           

try:
    with open(args.logfile, "r") as log_file:                                       
        for line in log_file:                                                       
            if "Failed password" in line:                                           # Check if the line indicates a failed login attempt
                                                                                  
                match = ipv4_pattern.search(line)                                   # Looks for an ipv4 address
                                                                                  
                if match:
                    ip = match.group(0)                                              # Extract the IP address
                    if ip in failed_counts:                                          # Count failed attempts per IP
                        failed_counts[ip] += 1
                    else:
                        failed_counts[ip] = 1


    if args.json:                                                                    # Output structured JSON for automation/pipelines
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