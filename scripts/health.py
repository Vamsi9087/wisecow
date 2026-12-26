"""Exit 0 for HTTP 2xx, 1 for other responses or network errors."""
import argparse
import ssl
from urllib.error import HTTPError
from urllib.request import urlopen

parser = argparse.ArgumentParser()
parser.add_argument("url")
parser.add_argument("--ca", help="Trusted certificate file")
args = parser.parse_args()
if not args.url.startswith(("http://", "https://")):
    parser.error("Use HTTP or HTTPS")
try:
    with urlopen(args.url, timeout=5, context=ssl.create_default_context(cafile=args.ca)) as response:
        status = response.status
except HTTPError as error:
    status = error.code
except (OSError, ValueError) as error:
    print("DOWN", error)
    raise SystemExit(1)
up = 200 <= status < 300
print("UP" if up else "DOWN", status)
raise SystemExit(0 if up else 1)
