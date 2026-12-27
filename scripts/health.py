"""Exit 0 for HTTP 2xx, 1 for other responses or network errors."""
import argparse
import ssl
import time
from datetime import datetime
from urllib.error import HTTPError
from urllib.request import urlopen

parser = argparse.ArgumentParser()
parser.add_argument("url")
parser.add_argument("--ca", help="Trusted certificate file")
args = parser.parse_args()
if not args.url.startswith(("http://", "https://")):
    parser.error("Use HTTP or HTTPS")
print("===== APPLICATION HEALTH REPORT =====")
print("URL:", args.url)
print("Time:", datetime.now().astimezone().isoformat(timespec="seconds"))
start = time.monotonic()
try:
    with urlopen(args.url, timeout=5, context=ssl.create_default_context(cafile=args.ca)) as response:
        status = response.status
except HTTPError as error:
    status = error.code
except (OSError, ValueError) as error:
    print("Error:", error)
    print("Application Status: DOWN")
    raise SystemExit(1)
up = 200 <= status < 300
print("HTTP Status:", status)
print(f"Response Time: {time.monotonic() - start:.3f} seconds")
print("Application Status:", "UP" if up else "DOWN")
raise SystemExit(0 if up else 1)
