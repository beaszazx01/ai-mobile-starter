#!/usr/bin/env python3
"""Read-only localhost HTTP gateway for Nexos Aethel."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

from task_status import get_status

HOST = "127.0.0.1"
PORT = 8765


class GatewayHandler(BaseHTTPRequestHandler):
    server_version = "NexosGateway/1.0"

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path)

        if path.query or path.fragment:
            self.send_json(400, {"error": "invalid_request"})
            return

        if path.path == "/health":
            self.send_json(200, {
                "status": "ok",
                "read_only": True,
                "execution_enabled": False,
            })
            return

        if path.path == "/v1/tasks":
            try:
                self.send_json(200, get_status())
            except (OSError, ValueError, TypeError):
                self.send_json(503, {"error": "status_unavailable"})
            return

        self.send_json(404, {"error": "not_found"})

    def _method_not_allowed(self):
        self.send_json(405, {"error": "method_not_allowed"})

    do_POST = _method_not_allowed
    do_PUT = _method_not_allowed
    do_PATCH = _method_not_allowed
    do_DELETE = _method_not_allowed
    do_OPTIONS = _method_not_allowed
    do_HEAD = _method_not_allowed

    def log_message(self, fmt, *args):
        print("GATEWAY:", fmt % args)


def main():
    server = HTTPServer((HOST, PORT), GatewayHandler)
    print(f"NEXOS_GATEWAY_READY http://{HOST}:{PORT}")
    print("READ_ONLY=true EXECUTION_ENABLED=false")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nNEXOS_GATEWAY_STOPPING")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
