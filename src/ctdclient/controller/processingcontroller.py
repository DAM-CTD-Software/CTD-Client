import tomllib
from pathlib import Path

from ctdam.entry.gui import MainWindow as ModuleEditor
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QMessageBox

from ctdclient.view_qt.processing import (
    ModulesDialog,
    Processing,
    RemoveWorkflow,
    WorkflowEntry,
)


class ProcessingController:
    """Manage workflow entries and open the workflow editor."""

    def __init__(self, view: Processing) -> None:
        self.view = view
        # only unique paths to avoid duplications
        self.displayed_workflow_paths = set()
        view.load_workflow_btn.clicked.connect(self.load_workflow)
        view.new_workflow_btn.clicked.connect(lambda: self.open_editor())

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
        popup = RemoveWorkflow(path, self.view)
        choice = popup.exec()
        popup.deleteLater()

        if choice == QMessageBox.StandardButton.Yes:
            try:
                path.unlink(missing_ok=True)
            except OSError as error:
                QMessageBox.warning(
                    self.view, "Cannot delete workflow", str(error)
                )
                return
        elif choice != QMessageBox.StandardButton.No:
            return

        self.displayed_workflow_paths.remove(path)
        self.view.entries.removeWidget(entry)
        entry.hide()
        entry.deleteLater()

    def add_workflow(self, path: Path) -> None:
        is_toml = path.suffix.lower() == ".toml"
        path = path.resolve()
        if path in self.displayed_workflow_paths:
            return
        if is_toml and self._read_workflow_modules(path) is None:
            return

        entry = WorkflowEntry(path.name)
        if is_toml:
            entry.edit_button.clicked.connect(lambda: self.open_editor(path))
            entry.show_modules_button.clicked.connect(
                lambda: self.show_modules(path)
            )
        else:
            entry.edit_button.hide()
            entry.show_modules_button.hide()

        entry.remove_button.clicked.connect(
            lambda: self.remove_workflow(path, entry)
        )
        self.view.entries.addWidget(entry)
        self.displayed_workflow_paths.add(path)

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
