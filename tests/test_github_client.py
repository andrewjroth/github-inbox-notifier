import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

from github_notifier.github_client import GitHubClient


class TestGitHubClient(unittest.TestCase):
    def setUp(self):
        self.client = GitHubClient("fake_token")

    @patch("requests.Session.get")
    def test_fetch_notifications_200(self, mock_get):
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [{"id": "1", "subject": {"title": "Test"}}]
        mock_response.headers = {"Last-Modified": "Thu, 30 Apr 2026 13:00:00 GMT", "X-Poll-Interval": "60"}
        mock_get.return_value = mock_response

        result = self.client.get_notifications()

        self.assertIsNotNone(result)
        notifications = result["notifications"]
        self.assertEqual(len(notifications), 1)
        self.assertEqual(notifications[0]["id"], "1")
        self.assertIn("last_modified", result)
        self.assertEqual(self.client.poll_interval, 60)

    @patch("requests.Session.get")
    def test_fetch_notifications_304(self, mock_get):
        # Mock 304 Not Modified
        mock_response = MagicMock()
        mock_response.status_code = 304
        mock_response.headers = {"X-Poll-Interval": "30"}
        mock_get.return_value = mock_response

        result = self.client.get_notifications(since=datetime(2026, 4, 30, 12, 0, 0))

        self.assertIsNone(result)
        self.assertEqual(self.client.poll_interval, 30)

    @patch("requests.Session.patch")
    def test_mark_as_read_success(self, mock_patch):
        mock_response = MagicMock()
        mock_response.status_code = 205
        mock_patch.return_value = mock_response

        success = self.client.mark_notification_as_read("thread123")
        self.assertTrue(success)
        mock_patch.assert_called_with("https://api.github.com/notifications/threads/thread123")

    @patch("requests.Session.delete")
    def test_mark_as_done_success(self, mock_delete):
        mock_response = MagicMock()
        mock_response.status_code = 204
        mock_delete.return_value = mock_response

        success = self.client.mark_notification_as_done("thread123")
        self.assertTrue(success)
        mock_delete.assert_called_with("https://api.github.com/notifications/threads/thread123")

    @patch("requests.Session.delete")
    def test_unsubscribe_success(self, mock_delete):
        mock_response = MagicMock()
        mock_response.status_code = 204
        mock_delete.return_value = mock_response

        success = self.client.notification_unsubscribe("thread123")
        self.assertTrue(success)
        mock_delete.assert_called_with("https://api.github.com/notifications/threads/thread123/subscription")


if __name__ == "__main__":
    unittest.main()
