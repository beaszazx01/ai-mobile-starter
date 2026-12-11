import errno
import json
import sys
import threading
import unittest
from contextlib import closing
from http.client import HTTPConnection, HTTPResponse
from http.server import HTTPServer
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_gateway as gateway


class GatewayChecks:
    """Apply the same Gateway contract to both test fixtures."""

    def test_health_is_read_only(self):
        status, data = self.request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertTrue(data["read_only"])
        self.assertFalse(data["execution_enabled"])

    def test_task_status_uses_read_only_reader(self):
        expected = {
            "schema_version": 1,
            "read_only": True,
            "total": 0,
            "items": [],
        }
        with patch.object(gateway, "get_status", return_value=expected) as reader:
            status, data = self.request("GET", "/v1/tasks")

        self.assertEqual(status, 200)
        self.assertEqual(data, expected)
        reader.assert_called_once_with()

    def test_status_reader_failure_returns_503(self):
        with patch.object(
            gateway, "get_status", side_effect=OSError("private path")
        ):
            status, data = self.request("GET", "/v1/tasks")

        self.assertEqual(status, 503)
        self.assertEqual(data, {"error": "status_unavailable"})

    def test_unknown_path_returns_404(self):
        status, data = self.request("GET", "/anything")
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "not_found")

    def test_query_string_is_rejected(self):
        status, data = self.request("GET", "/health?debug=1")
        self.assertEqual(status, 400)
        self.assertEqual(data["error"], "invalid_request")

    def test_post_is_rejected(self):
        status, data = self.request("POST", "/v1/tasks")
        self.assertEqual(status, 405)
        self.assertEqual(data["error"], "method_not_allowed")

    def test_put_is_rejected(self):
        status, data = self.request("PUT", "/v1/tasks")
        self.assertEqual(status, 405)

    def test_delete_is_rejected(self):
        status, data = self.request("DELETE", "/v1/tasks")
        self.assertEqual(status, 405)


class GatewayBehaviorTests(GatewayChecks, unittest.TestCase):
    def request(self, method, path):
        request_bytes = f"{method} {path} HTTP/1.0\r\n\r\n".encode("ascii")
        response_bytes = BytesIO()
        connection = SimpleNamespace(
            makefile=lambda mode, buffering: BytesIO(request_bytes),
            sendall=response_bytes.write,
        )
        gateway.GatewayHandler(connection, ("127.0.0.1", 0), None)

        # Parse the real HTTP response, including its framing and body.
        response_bytes.seek(0)
        response_stream = SimpleNamespace(makefile=lambda mode: response_bytes)
        with closing(HTTPResponse(response_stream)) as response:
            response.begin()
            body = response.read()
            return response.status, json.loads(body) if body else None


class GatewayTransportTests(GatewayChecks, unittest.TestCase):
    def setUp(self):
        try:
            self.server = HTTPServer(("127.0.0.1", 0), gateway.GatewayHandler)
        except PermissionError as error:
            if error.errno not in (errno.EACCES, errno.EPERM):
                raise
            self.skipTest(f"Cannot open loopback HTTP listener on 127.0.0.1: {error}")

        self.addCleanup(self.server.server_close)
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True,
        )
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.thread.join(timeout=2)

    def request(self, method, path):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        with closing(connection) as conn:
            conn.request(method, path)
            with closing(conn.getresponse()) as response:
                body = response.read()
                return response.status, json.loads(body) if body else None


if __name__ == "__main__":
    unittest.main()
