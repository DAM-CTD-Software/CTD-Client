from typing import Callable
from PySide6.QtWidgets import QMessageBox


class ViewMixin:
    """
    This Mixin provides the link between Views and Controllers without the need
    of View Objects to hold Controller Objects and thereby fullfil
    encapsulation as specified in MVC.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.callbacks = {}

    def add_callback(self, key: str, method: Callable):
        """
        Lets commands directly call a controller method, without
        owning the respective object. This method is exclusevely being used by
        the controller and allows the registration of a certain method to a
        certain keyword, upon which it will be called.
        """

        self.callbacks[key] = method

    def bind_commands_to_callbacks(self, callback: str):
        """
        Allows the usage of callback functions inside of Qt object that
        feature a command argument.
        """

        return self.callbacks[callback]

    def error_message(self, message: str):
        QMessageBox.critical(self, "Error", message)
