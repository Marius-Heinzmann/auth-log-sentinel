import sys

if len(sys.argv) < 2:                                                            # Check if a log file argument was provided
    print("Error: Please provide a log file.")
    print("Usage: python3 analyzer.py <filename>")
    sys.exit(1)

filename = sys.argv[1]
failed_counts = {}                                                               # Store IP addresses and their failed login counts
threshold = 3               

try:
    with open(filename, "r") as lof_file:                                        # Read the log file
        for line in lof_file:                                                    # Loop through each line in the file
            if "Failed password" in line:                                        # Check if the line indicates a failed login attempt
                parts = line.split()                                             # Split the line into individual words
                ip = parts[-4]                                                   # Extract the IP address
                if ip in failed_counts:                                          # Increment the count if the IP exists, otherwise initialize it to 1
                    failed_counts[ip] += 1
                else:
                    failed_counts[ip] = 1

    for ip, count in failed_counts.items():                                      # Print summary of failed login attempts per IP
        if count >= threshold:
            print(f"ALERT: {ip} has {count} failed login attempts!")
        else:
            print(f"Normal: {ip} has only {count} failed login attempt(s).")        

except FileNotFoundError:                                                        # Handle missing log file error
    print(f"Error: The file '{filename}' was not found.")
    sys.exit(1)                