import multiprocessing
import socket
import sys
from importlib.resources import as_file, files
from pathlib import Path

from platformdirs import user_config_dir
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from ctdclient import __version__
from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.controller.maincontroller import MainController
from ctdclient.utils import get_config_path

# global variable to keep the socket lock alive
_lock_socket = None


def main():
    """The main entry point of the software."""
    if check_if_running():
        sys.exit("CTD-Client is already running.")

    app = QApplication(sys.argv)
    app.setApplicationName("CTD-Client")
    app.setApplicationVersion(__version__)
    config_dir = Path(user_config_dir("ctdclient"))
    resources = (
        Path(sys._MEIPASS)
        if getattr(sys, "frozen", False)
        else files("ctdclient.resources")
    )
    with as_file(resources) as resource_dir:
        config_path = get_config_path(config_dir, resource_dir / "templates")
        config = ConfigurationFile(config_path)
        app.setWindowIcon(QIcon(str(resource_dir / "icon.ico")))

        # initialize objects
        main_controller = MainController(config)
        main_window = main_controller.mainwindow
        main_window.show()

        return app.exec()


def check_if_running() -> bool:
    """Checks whether CTD-Client is already running using a socket lock"""
    global _lock_socket

    _lock_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        _lock_socket.bind(("127.0.0.1", 59432))
        return False
    except OSError:
        return True


if __name__ == "__main__":
    # necessary for PyInstaller, to avoid spawning endless loops of the Clients
    # process. See https://pyinstaller.org/en/stable/common-issues-and-pitfalls.html
    multiprocessing.freeze_support()
    sys.exit(main())
