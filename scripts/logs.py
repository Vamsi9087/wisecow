"""Summarize Apache or Nginx common and combined access logs."""
import argparse
import re
from collections import Counter

parser = argparse.ArgumentParser()
parser.add_argument("log")
args = parser.parse_args()
pages, clients = Counter(), Counter()
missing = skipped = 0
pattern = re.compile(r'^(\S+) \S+ \S+ \[[^\]]+\] "\S+ (\S+) HTTP/[\d.]+" (\d{3}) ')
with open(args.log, errors="replace") as stream:
    for line in stream:
        match = pattern.match(line)
        if not match:
            skipped += 1
            continue
        client, path, status = match.groups()
        pages[path.split("?")[0]] += 1
        clients[client] += 1
        missing += status == "404"
print("===== LOG ANALYSIS REPORT =====")
print("Total Requests:", sum(pages.values()))
print("404 Errors:", missing)
print("Skipped Lines:", skipped)
for label, counts in [("Requested Pages", pages), ("IP Addresses", clients)]:
    print("\nTop 10", label)
    for name, count in counts.most_common(10):
        print(name, count)
