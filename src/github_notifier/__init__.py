import json
import logging
import os
import sys
import threading
import time
import webbrowser

import yaml
from PySide6.QtWidgets import QApplication

from .github_client import GitHubClient
from .notifier import Notifier, make_button
from .tray import TrayApp

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

APP_DIR = os.path.expanduser("~/.github_notifier")
CONFIG_FILE = os.path.join(APP_DIR, "config.yml")


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return yaml.safe_load(f)
    return {}


def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        yaml.dump(config, f)


def check_notification_exists(thread_id):
    return os.path.exists(os.path.join(APP_DIR, f"notification-{thread_id}.json"))


def save_notification(notification_data):
    thread_id = notification_data.get("id")
    if thread_id:
        with open(os.path.join(APP_DIR, f"notification-{thread_id}.json"), "w") as f:
            json.dump(notification_data, f, indent=2)
            return True
    logging.error(f"Notification data does not contain an ID: {notification_data}")
    return False


class App:
    def __init__(self, config: dict | None = None):
        self.config: dict = config or {}
        self.token = self.config.get("token") or os.environ.get("GITHUB_TOKEN")

        if not self.token:
            logging.error(
                "GitHub token not found. Please set GITHUB_TOKEN environment variable "
                "or add to ~/.github_notifier_config.yaml"
            )
            # In a real app, we might show a dialog here.
            # For now, we'll just exit.
            raise SystemExit(1)
        logging.info("GitHub token found. Starting application...")
        self.client = GitHubClient(self.token)
        self.notifier = Notifier()
        self.running = True
        self.seen_notifications = set()

    def open_url(self, url: str, thread_id: str = None):
        logging.info(f"Opening URL for {thread_id}: {url}")
        if webbrowser.open(url) and thread_id:
            self.client.mark_notification_as_read(thread_id)

    def do_notification(self, notification_data):
        thread_id = notification_data.get("id")
        title = notification_data.get("subject", {}).get("title", "GitHub Notification")
        repo_name = notification_data.get("repository", {}).get("full_name", "Unknown Repo")
        reason = notification_data.get("reason", "")
        message = f"[{repo_name}] {reason}: {title}"
        web_url = notification_data.get("subject", {}).get("url", "").replace("api.github.com/repos", "github.com")
        if notification_data.get("subject", {}).get("type") == "PullRequest":
            web_url = web_url.replace("/pulls/", "/pull/")
        logging.info(f"New notification: {thread_id} {message}")
        self.notifier.notify(
            "GitHub",
            message,
            buttons=[
                make_button("Mark as Read", lambda: self.client.mark_notification_as_read(thread_id)),
                make_button("Mark as Done", lambda: self.client.mark_notification_as_done(thread_id)),
                make_button("Unsubscribe", lambda: self.client.notification_unsubscribe(thread_id)),
            ],
            on_clicked=lambda: self.open_url(web_url, thread_id),
        )

    def run_polling(self):
        logging.info("Starting polling thread...")
        while self.running:
            response_data = self.client.get_notifications()
            if response_data and "notifications" in response_data:
                for n in response_data["notifications"]:
                    thread_id = n.get("id")
                    if not check_notification_exists(thread_id):
                        self.do_notification(n)
                        save_notification(n)  # Save notification data

            # Sleep based on poll interval (default 60s)
            time.sleep(self.client.poll_interval)

    def stop(self):
        logging.info("Stopping application...")

        self.running = False
        QApplication.quit()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    if not os.path.exists(APP_DIR):
        os.mkdir(APP_DIR, mode=0o777)
    notifier_app = App(load_config())

    # Start polling in a separate thread
    polling_thread = threading.Thread(target=notifier_app.run_polling, daemon=True)
    polling_thread.start()

    # Start Tray icon
    tray = TrayApp(on_exit=notifier_app.stop)
    tray.run(app)

    sys.exit(app.exec())
