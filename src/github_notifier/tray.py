import os
import webbrowser

from PySide6.QtGui import QAction, QIcon, QPalette
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon


def get_icon():
    # Determine if the theme is dark
    palette = QApplication.palette()
    window_color = palette.color(QPalette.Window)
    # Using the lightness/value of the window color to determine theme
    if window_color.value() < 128:
        icon_path = "GitHub_Invertocat_White.png"
    else:
        icon_path = "GitHub_Invertocat_Black.png"

    # Get absolute path relative to this file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(current_dir, icon_path)

    return QIcon(full_path)


class TrayApp:
    def __init__(self, on_exit):
        self.on_exit = on_exit
        self.tray_icon = None

    def run(self, app):
        # Create the tray icon
        self.tray_icon = QSystemTrayIcon()

        # Set the icon based on system theme
        self.tray_icon.setIcon(get_icon())
        self.tray_icon.setToolTip("GitHub Notifier")

        # Create the menu
        menu = QMenu()

        open_notifications_action = QAction("Open Notifications", menu)
        open_notifications_action.triggered.connect(lambda: webbrowser.open("https://github.com/notifications"))
        menu.addAction(open_notifications_action)

        exit_action = QAction("Exit", menu)
        exit_action.triggered.connect(self.stop)
        menu.addAction(exit_action)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()

    def stop(self):
        self.tray_icon.hide()
        if self.on_exit:
            self.on_exit()
