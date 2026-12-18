import tomllib
from pathlib import Path

import tomlkit
from ctdam.entry.gui import MainWindow as ModuleEditor
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QMessageBox

from ctdclient.configurationhandler import ConfigurationFile
from ctdclient.view.processing import (
    ModulesDialog,
    Processing,
    WorkflowEntry,
)


class ProcessingController:
    """Manage workflow entries and open the workflow editor."""

    def __init__(self, config: ConfigurationFile, view: Processing) -> None:
        self.config = config
        self.view = view
        # only unique paths to avoid duplications
        self.workflows: dict[Path, WorkflowEntry] = {}
        view.load_workflow_btn.clicked.connect(self.load_workflow)
        view.new_workflow_btn.clicked.connect(lambda: self.open_editor())
        self.load_workflows()

    def load_workflows(self) -> None:
        for workflow in self.config.get_setting("processing", "workflows"):
            path = Path(workflow["path"]).resolve()
            if path not in self.workflows:
                self._display_workflow(path, workflow["enabled"])

    def save_workflows(self) -> None:
        workflows = tomlkit.array().multiline(True)
        for path, entry in self.workflows.items():
            workflows.append(
                {"path": str(path), "enabled": entry.enabled.isChecked()}
            )
        self.config.save_setting("processing", "workflows", workflows)

    def open_editor(self, file_path: Path | None = None) -> None:
        editor = ModuleEditor()
        editor.setParent(self.view, Qt.WindowType.Window)
        editor.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        editor.workflow_saved.connect(self.add_workflow)
        if file_path is not None:
            editor.current_toml_document = None
            editor.load_toml(file_path=file_path)
            if editor.current_toml_document is None:
                editor.deleteLater()
                return
        editor.resize(1000, 1000)
        editor.show()

    def remove_workflow(self, path: Path, entry: WorkflowEntry) -> None:
        choice = QMessageBox.question(
            self.view,
            "Remove workflow",
            f"Remove {path.name} from this profile?\n"
            "The original file will stay on disk.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if choice != QMessageBox.StandardButton.Yes:
            return

        del self.workflows[path]
        self.view.entries.removeWidget(entry)
        entry.hide()
        entry.deleteLater()
        self.save_workflows()

    def add_workflow(self, path: Path) -> None:
        is_toml = path.suffix.lower() == ".toml"
        path = path.resolve()
        if path in self.workflows:
            return
        if is_toml and self._read_workflow_modules(path) is None:
            return
        self._display_workflow(path, enabled=False)
        self.save_workflows()

    def _display_workflow(self, path: Path, enabled: bool) -> None:
        entry = WorkflowEntry(path.name)
        entry.enabled.setChecked(enabled)
        entry.enabled.toggled.connect(self.save_workflows)
        if path.suffix.lower() == ".toml":
            entry.edit_button.clicked.connect(lambda: self.open_editor(path))
            entry.show_modules_button.clicked.connect(
                lambda: self.show_modules(path)
            )
        else:
            entry.edit_button.hide()
            entry.show_modules_button.hide()

        if not path.is_file():
            entry.enabled.setText(f"{path.name} (File not found)")
            entry.enabled.setStyleSheet("color: red;")
            entry.enabled.setEnabled(False)
            entry.edit_button.setEnabled(False)
            entry.show_modules_button.setEnabled(False)
            entry.setToolTip(str(path))

        entry.remove_button.clicked.connect(
            lambda: self.remove_workflow(path, entry)
        )
        self.view.entries.addWidget(entry)
        self.workflows[path] = entry

    def load_workflow(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self.view,
            "Load an existing workflow",
            "",
            "All Files (*);;TOML workflows (*.toml)",
        )
        if filename:
            self.add_workflow(Path(filename))

    def show_modules(self, path: Path) -> None:
        modules = self._read_workflow_modules(path)
        if modules is None:
            return

        dialog = ModulesDialog(list(modules), self.view)
        dialog.exec()
        dialog.deleteLater()

    def _read_workflow_modules(self, path: Path) -> dict[str, object] | None:
        """Read the module table or return None after warning."""
        try:
            with path.open("rb") as file:
                modules = tomllib.load(file).get("modules", {})
            if not isinstance(modules, dict):
                raise ValueError("The modules setting must be a TOML table.")
        except Exception as error:
            QMessageBox.warning(self.view, "Cannot read workflow", str(error))
            return None
        return modules
