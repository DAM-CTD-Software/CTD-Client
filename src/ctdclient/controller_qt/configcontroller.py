from PySide6.QtCore import QObject
from PySide6.QtWidgets import QCheckBox, QLineEdit

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.view_qt.mainWindow import MainWindow


class ConfigurationController(QObject):
    def __init__(self, config: ConfigurationFile, window: MainWindow):
        super().__init__(window)
        self.config = config

        # -------------------- Saved Measurement tab settings --------------------
        self._bind_checkbox(
            window.measurements_window.autoproccess,
            "processing",
            "auto_process",
        )

        self._bind_line_edits(
            window.settings_window.measurement_settings.seasave_psa_edit,
            "ctd",
            "seasave_psa",
        )

        # -------------------- Saved settings tab settings --------------------

    def _bind_checkbox(
        self, checkbox: QCheckBox, section: str, key: str
    ) -> None:
        checkbox.setChecked(self.config[section].get(key, False))
        checkbox.toggled.connect(
            lambda checked: self._save_setting(section, key, checked)
        )

    def _bind_line_edits(
        self, lineEdit: QLineEdit, section: str, key: str
    ) -> None:
        lineEdit.setText(self.config[section].get(key, ""))

        lineEdit.textChanged.connect(
            lambda text: self._save_setting(section, key, text)
        )

    def _save_setting(self, section: str, key: str, value: bool | str) -> None:
        self.config[section][key] = value
        self.config.write(use_internal_values=False)
