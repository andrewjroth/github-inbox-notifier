import asyncio

from desktop_notifier import Button, DesktopNotifier


def make_button(title: str, action):
    return Button(title, on_pressed=action)


class Notifier:
    def __init__(self, app_name="GitHub Notifier", app_icon=None):
        self.notifier = DesktopNotifier(app_name=app_name, app_icon=app_icon)

    async def send_notification(self, title, message, **kwargs):
        """
        Send a desktop notification.
        See: https://github.com/samschott/desktop-notifier for details about supported arguments.
        :param title: Notification title
        :param message: Notification message
        :param kwargs: Additional arguments to send a notification
        """
        await self.notifier.send(title=title, message=message, **kwargs)

    def notify(self, title, message, **kwargs):
        """Synchronous wrapper for send_notification"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        if loop.is_running():
            asyncio.run_coroutine_threadsafe(self.send_notification(title, message, **kwargs), loop)
        else:
            loop.run_until_complete(self.send_notification(title, message, **kwargs))
