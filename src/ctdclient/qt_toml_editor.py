from pathlib import Path

import tomlkit
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class TomlEditor(QWidget):
    """General editor to configure toml files."""

    saved = Signal(str)
    cancelled = Signal()

    def __init__(
        self,
        parent=None,
        title="Toml Editor",
        possible_parameters=(),
        default_dir_to_save_in=None,
    ):
        super().__init__(parent)
        self.possible_parameters = possible_parameters
        self.default_directory = Path(default_dir_to_save_in or Path.cwd())
        self.file_path = None
        self.config_data = tomlkit.document()
        self.field_readers = []

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(title))

        buttons = QHBoxLayout()
        load_button = QPushButton("Load TOML")
        load_button.clicked.connect(self.load_toml)
        self.save_button = QPushButton("Save TOML")
        self.save_button.clicked.connect(self.save_toml)
        self.save_button.setEnabled(False)
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.cancelled.emit)
        buttons.addWidget(load_button)
        buttons.addWidget(self.save_button)
        buttons.addWidget(cancel_button)
        layout.addLayout(buttons)

        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        layout.addWidget(self.scroll_area)

    def load_toml(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Load TOML file",
            str(self.default_directory),
            "TOML files (*.toml)",
        )
        if filename:
            self.load_config(filename)

    def load_config(self, file_path):
        self.save_button.setEnabled(False)
        self.file_path = None

        try:
            path = Path(file_path)
            self.config_data = tomlkit.parse(path.read_text(encoding="utf-8"))
            self.populate_fields()
        except Exception as error:
            self.bad_input_warning(f"Failed to load file: {error}")
            return False

        self.file_path = path
        self.save_button.setEnabled(True)
        return True

    def populate_fields(self):
        self.field_readers.clear()

        old_content = self.scroll_area.takeWidget()
        if old_content is not None:
            old_content.deleteLater()

        content = QWidget()
        form = QFormLayout(content)
        self.scroll_area.setWidget(content)

        for key in self.possible_parameters:
            self.add_field(form, self.config_data, key)
        self.load_config_specific_data(form)

    def add_field(self, form, data, key):
        value = data.get(key, "")

        if key == "body":
            field = QPlainTextEdit()
            field.setPlainText(str(value))
            field.setMinimumHeight(150)
            reader = field.toPlainText

        elif key == "open_draft":
            field = QCheckBox()
            field.setChecked(str(value).lower() == "true")
            reader = lambda: "true" if field.isChecked() else "false"
        else:
            field = QLineEdit(str(value))
            if key == "password":
                field.setEchoMode(QLineEdit.EchoMode.Password)
            reader = field.text
        self.field_readers.append((data, key, reader))

        if key == "target_file_directory":
            container = QWidget()
            row = QHBoxLayout(container)
            row.setContentsMargins(0, 0, 0, 0)

            dir_button = QPushButton("Pick directory")
            dir_button.clicked.connect(lambda: self.choose_directory(field))
            row.addWidget(field)
            row.addWidget(dir_button)
            form.addRow(key.replace("_", " "), container)
        else:
            form.addRow(key.replace("_", " "), field)

    def choose_directory(self, field):
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select directory",
            field.text(),
        )
        if directory:
            field.setText(directory)

    def save_toml(self):
        for data, key, reader in self.field_readers:
            data[key] = reader()

        if not self.check_input():
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save TOML file",
            str(self.suggested_save_path()),
            "TOML files (*.toml)",
        )
        if not filename:
            return
        path = Path(filename)
        if not path.suffix:
            path = path.with_suffix(".toml")

        if not self.validate_save_path(path):
            return
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(tomlkit.dumps(self.config_data), encoding="utf-8")
        except Exception as error:
            self.bad_input_warning(f"Failed to save file: {error}")
            return
        self.file_path = path
        self.saved.emit(str(path))

    def suggested_save_path(self):
        filename = (
            self.file_path.name
            if self.file_path is not None
            else "config.toml"
        )
        return self.default_directory / filename

    def validate_save_path(self, path):
        return True

    def check_input(self):
        return True

    def load_config_specific_data(self, form):
        pass

    def bad_input_warning(self, message):
        QMessageBox.warning(self, "Configuration", message)
