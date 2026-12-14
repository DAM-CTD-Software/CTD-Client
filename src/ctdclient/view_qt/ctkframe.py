from PySide6.QtWidgets import QWidget, QFrame
from ctdclient.definitions import config


class CtkFrame(QFrame):
    def __init__(
        self,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.configuration = config
        self.padx = 5
        self.pady = 5
        self.setObjectName("ctdFrame")
        self.set_border(width=0)

    def set_border(self, width: int = 1, color: str = "#1a1a1a"):
        """Sets a uniform, minimal border around the frame."""
        self.setStyleSheet(
            f"""
            QFrame#ctdFrame {{
                background-color: transparent;
                border: {width}px solid {color};
            }}

            """
        )

    def kill(self):
        self.hide()
        self.setParent(None)
        self.deleteLater()
