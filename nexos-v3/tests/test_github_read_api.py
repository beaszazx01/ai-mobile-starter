import json
import unittest
from unittest.mock import MagicMock, patch

import github_read_api as api


class GitHubReadAPITests(unittest.TestCase):
    def response(self, data):
        result = MagicMock()
        result.__enter__.return_value = result
        result.read.return_value = json.dumps(data).encode()
        return result

    @patch.object(api, "_get_json")
    def test_lists_only_issues(self, get_json):
        get_json.return_value = [
            {"number": 1, "title": "Task"},
            {"number": 2, "pull_request": {}},
        ]
        result = api.list_open_tasks()
        self.assertEqual([x["number"] for x in result], [1])
        get_json.assert_called_once_with(api.ISSUES_URL)

    @patch.object(api, "_get_json")
    def test_reads_issue_details(self, get_json):
        get_json.return_value = {"number": 7, "body": "Task body"}
        self.assertEqual(api.get_task(7)["body"], "Task body")
        get_json.assert_called_once_with(api.BASE_URL + "/issues/7")

    @patch.object(api, "_get_json")
    def test_reads_comments(self, get_json):
        get_json.return_value = [{"id": 9, "body": "Review"}]
        result = api.list_task_comments(7)
        self.assertEqual(result[0]["body"], "Review")
        get_json.assert_called_once_with(
            api.BASE_URL + "/issues/7/comments?per_page=100"
        )

    def test_rejects_invalid_issue_numbers(self):
        for value in (0, -1, "7", True, None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    api.get_task(value)

    @patch.object(api, "_get_json")
    def test_rejects_pull_request_as_task(self, get_json):
        get_json.return_value = {"number": 7, "pull_request": {}}
        with self.assertRaises(ValueError):
            api.get_task(7)

    @patch.object(api, "_get_json")
    def test_rejects_non_list_comments(self, get_json):
        get_json.return_value = {"message": "error"}
        with self.assertRaises(ValueError):
            api.list_task_comments(7)

    @patch.object(api, "build_opener")
    @patch.object(api, "_read_token", return_value="")
    def test_missing_token_stops_before_network(self, token, opener):
        with self.assertRaises(RuntimeError):
            api._get_json(api.ISSUES_URL)
        opener.assert_not_called()

    @patch.object(api, "build_opener")
    @patch.object(api, "_read_token", return_value="test-token")
    def test_rejects_oversized_response(self, token, opener):
        result = MagicMock()
        result.__enter__.return_value = result
        result.read.return_value = b"x" * (api.MAX_RESPONSE_BYTES + 1)
        opener.return_value.open.return_value = result

        with self.assertRaises(ValueError):
            api._get_json(api.ISSUES_URL)

        opener.return_value.open.assert_called_once()


    @patch.object(api, "build_opener")
    @patch.object(api, "_read_token", return_value="test-token")
    def test_uses_configured_network_timeout(self, token, opener):
        response = self.response({})
        opener.return_value.open.return_value = response

        self.assertEqual(api._get_json(api.ISSUES_URL), {})
        self.assertEqual(
            opener.return_value.open.call_args.kwargs["timeout"],
            api.TIMEOUT_SECONDS,
        )

    def test_redirect_handler_refuses_redirects(self):
        handler = api.NoRedirectHandler()
        request = api.Request(api.ISSUES_URL)

        result = handler.redirect_request(
            request, None, 302, "Found", {}, "https://example.invalid/steal"
        )

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
