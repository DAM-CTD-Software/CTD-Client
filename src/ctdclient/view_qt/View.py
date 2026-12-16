from typing import Callable
from PySide6.QtWidgets import QMessageBox


class ViewMixin:
    """Provide a callback registry and an error dialog for Qt views."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.callbacks = {}

    def add_callback(self, key: str, method: Callable):
        """Register a callable under a key for later use by the view."""

        self.callbacks[key] = method

    def error_message(self, message: str):
        QMessageBox.critical(self, "Error", message)
        """Display the given message in a critical Qt message box."""
