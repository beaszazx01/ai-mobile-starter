import json
import sys
import threading
import unittest
from http.client import HTTPConnection
from http.server import HTTPServer
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_gateway as gateway


class LocalGatewayTests(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), gateway.GatewayHandler)
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True,
        )
        self.thread.start()
        self.port = self.server.server_port

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method, path):
        conn = HTTPConnection("127.0.0.1", self.port, timeout=3)
        conn.request(method, path)
        response = conn.getresponse()
        body = response.read()
        conn.close()
        return response.status, json.loads(body) if body else None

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


if __name__ == "__main__":
    unittest.main()
