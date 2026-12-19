import argparse
import sys
import json 

parser = argparse.ArgumentParser(description="Analyze auth log files.")
parser.add_argument("logfile", help="Path to the auth log file")
parser.add_argument("--threshold", type=int, default=3, help="Failed login alert threshold")
parser.add_argument("--json", action="store_true", help="Output results as JSON")
args = parser.parse_args()

failed_counts = {}                                                               # Store IP addresses and their failed login counts          

try:
    with open(args.logfile, "r") as log_file:                                        # Read the log file
        for line in log_file:                                                    # Loop through each line in the file
            if "Failed password" in line:                                        # Check if the line indicates a failed login attempt
                parts = line.split()                                             # Split the line into individual words
                ip = parts[-4]                                                   # Extract the IP address
                if ip in failed_counts:                                          # Increment the count if the IP exists, otherwise initialize it to 1
                    failed_counts[ip] += 1
                else:
                    failed_counts[ip] = 1


    if args.json:
        json_dump = {"threshold": args.threshold, "failed_counts": failed_counts}
        print(json.dumps(json_dump, indent=2))
    else:
        for ip, count in failed_counts.items():                                      # Print summary of failed login attempts per IP
            if count >= args.threshold:
                print(f"ALERT: {ip} has {count} failed login attempts!")
            else:
                print(f"Normal: {ip} has only {count} failed login attempt(s).")        

except FileNotFoundError:                                                        # Handle missing log file error
    print(f"Error: The file '{args.logfile}' was not found.")
    sys.exit(1)