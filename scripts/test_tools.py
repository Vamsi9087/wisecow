import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def run_tool(name, *args, data=None):
    return subprocess.run([sys.executable, Path(__file__).with_name(name), *args],
                          input=data, text=True, capture_output=True, timeout=10)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(int(self.path[1:]))
        self.end_headers()


class Tools(unittest.TestCase):
    def test_http(self):
        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                for code in (200, 204, 404, 503):
                    result = run_tool("health.py", f"http://127.0.0.1:{server.server_port}/{code}")
                    self.assertEqual(result.returncode, int(code >= 400))
                    self.assertIn(str(code), result.stdout)
            finally:
                server.shutdown()

    def test_logs(self):
        result = run_tool("logs.py", "/dev/stdin", data=(
            '127.0.0.1 - - [date] "GET /a HTTP/1.1" 404 3\n'
            '127.0.0.1 - - [date] "GET /a?q HTTP/1.1" 200 1\ninvalid\n'))
        self.assertEqual(result.returncode, 0)
        self.assertIn("Requests 2 404s 1 Skipped 1", result.stdout)
        self.assertIn("2 /a", result.stdout)
        self.assertIn("2 127.0.0.1", result.stdout)


if __name__ == "__main__":
    unittest.main()
