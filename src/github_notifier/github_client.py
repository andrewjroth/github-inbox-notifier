import logging
from datetime import datetime
from datetime import datetime as dt

import requests


class GitHubClient:
    def __init__(self, token):
        self.token = token
        self.base_url = "https://api.github.com"
        self.poll_interval: int = 60
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "GitHub-Inbox-Notifier",
            }
        )

    def get_notifications(self, since: datetime | None = None) -> dict | None:
        headers = {}
        if since:
            headers["If-Modified-Since"] = since.strftime("%a, %d %b %Y %H:%M:%S %Z")

        try:
            response = self.session.get(f"{self.base_url}/notifications", headers=headers)

            # Update poll interval from GitHub header if present
            if "X-Poll-Interval" in response.headers:
                self.poll_interval = int(response.headers["X-Poll-Interval"])

            if response.status_code == 304:
                logging.debug("No new notifications (304 Not Modified)")
                return None
            elif response.status_code == 200:
                result = {"notifications": response.json()}
                last_modified_str = response.headers.get("Last-Modified")
                if last_modified_str:
                    result["last_modified"] = dt.strptime(last_modified_str, "%a, %d %b %Y %H:%M:%S %Z")
                return result
            else:
                logging.error(f"Error fetching notifications: {response.status_code} {response.text}")
                return None
        except Exception as e:
            logging.error(f"Exception fetching notifications: {e}")
            return None

    def mark_notification_as_read(self, thread_id: str) -> bool:
        """Marks a notification thread as read."""
        try:
            response = self.session.patch(f"{self.base_url}/notifications/threads/{thread_id}")
            return response.status_code == 205
        except Exception as e:
            logging.error(f"Exception marking notification as read: {e}")
            return False

    def mark_notification_as_done(self, thread_id: str) -> bool:
        """Marks a notification thread as done (archived)."""
        try:
            response = self.session.delete(f"{self.base_url}/notifications/threads/{thread_id}")
            return response.status_code == 204
        except Exception as e:
            logging.error(f"Exception marking notification as done: {e}")
            return False

    def notification_unsubscribe(self, thread_id: str) -> bool:
        """Unsubscribes from a notification thread."""
        try:
            response = self.session.delete(f"{self.base_url}/notifications/threads/{thread_id}/subscription")
            return response.status_code == 204
        except Exception as e:
            logging.error(f"Exception unsubscribing from notification: {e}")
            return False
