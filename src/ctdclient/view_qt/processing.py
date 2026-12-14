import tomllib
from inspect import getdoc
from pathlib import Path

import gsw
from ctdam.entry.gui import MainWindow as ModuleEditor
from ctdam.proc.modules import proc_name_mapper
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QListWidget,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)


class Processing(QWidget):
    """Manage workflow entries and open the workflow editor."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)

        load_workflow_btn = QPushButton(self)
        load_workflow_btn.setText("Load an existing Workflow")
        load_workflow_btn.clicked.connect(lambda: load_workflow())
        new_workflow_btn = QPushButton(self)
        new_workflow_btn.setText("Create a new Workflow")
        new_workflow_btn.clicked.connect(lambda: open_editor())
        scrollable_area = QScrollArea()
        scrollable_area.setWidgetResizable(True)
        container = QWidget()
        entries = QVBoxLayout(container)
        entries.setAlignment(Qt.AlignmentFlag.AlignTop)

        scrollable_area.setWidget(container)

        layout.addWidget(load_workflow_btn)
        layout.addWidget(new_workflow_btn)
        layout.addWidget(scrollable_area)

        # only unique paths to avoid duplications
        displayed_workflow_paths = set()

        def open_editor(file_path: Path | None = None) -> None:
            editor = ModuleEditor()
            editor.setParent(self, Qt.WindowType.Window)
            editor.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            editor.workflow_saved.connect(add_workflow)
            if file_path is not None:
                editor.current_toml_document = None
                editor.load_toml(file_path=file_path)
                if editor.current_toml_document is None:
                    editor.deleteLater()
                    return
            editor.resize(1000, 1000)
            editor.show()

        def remove_workflow(path: Path, entry: WorkflowEntry) -> None:
            popup = RemoveWorkflow(path, self)
            choice = popup.exec()
            popup.deleteLater()

            if choice == QMessageBox.StandardButton.Yes:
                try:
                    path.unlink(missing_ok=True)
                except OSError as error:
                    QMessageBox.warning(
                        self, "Cannot delete workflow", str(error)
                    )
                    return
            elif choice != QMessageBox.StandardButton.No:
                return

            displayed_workflow_paths.remove(path)
            entries.removeWidget(entry)
            entry.hide()
            entry.deleteLater()

        def add_workflow(path: Path) -> None:
            is_toml = path.suffix.lower() == ".toml"
            path = path.resolve()
            if path in displayed_workflow_paths:
                return
            if is_toml and self._read_workflow_modules(path) is None:
                return

            entry = WorkflowEntry(path.name)
            if is_toml:
                entry.edit_button.clicked.connect(lambda: open_editor(path))
                entry.show_modules_button.clicked.connect(
                    lambda: self.show_modules(path)
                )
            else:
                entry.edit_button.hide()
                entry.show_modules_button.hide()

            entry.remove_button.clicked.connect(
                lambda: remove_workflow(path, entry)
            )
            entries.addWidget(entry)
            displayed_workflow_paths.add(path)

        def load_workflow() -> None:
            filename, _ = QFileDialog.getOpenFileName(
                self,
                "Load an existing workflow",
                "",
                "All Files (*);;TOML workflows (*.toml)",
            )
            if filename:
                add_workflow(Path(filename))

    def show_modules(self, path: Path) -> None:
        modules = self._read_workflow_modules(path)
        if modules is None:
            return

        dialog = ModulesDialog(list(modules), self)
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
            QMessageBox.warning(self, "Cannot read workflow", str(error))
            return None
        return modules


class RemoveWorkflow(QMessageBox):
    """Ask whether removing a workflow should also delete its file."""

    def __init__(self, path: Path, parent=None) -> None:
        super().__init__(parent)
        self.setIcon(QMessageBox.Icon.Question)
        self.setText("Do you want to delete the source file too?")
        self.setInformativeText(path.name)
        self.setStandardButtons(
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
            | QMessageBox.StandardButton.Cancel
        )
        self.setDefaultButton(QMessageBox.StandardButton.Cancel)


class ModulesDialog(QDialog):
    """List workflow modules and describe the selected module."""

    def __init__(self, module_names: list[str], parent=None) -> None:
        super().__init__(parent)
        self.resize(800, 500)
        layout = QVBoxLayout(self)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)

        module_list = QListWidget()
        module_list.setAccessibleName("Workflow modules")
        module_list.addItems(module_names)
        self.description = QTextBrowser()
        self.description.setAccessibleName("Module description")
        splitter.addWidget(module_list)
        splitter.addWidget(self.description)
        splitter.setSizes([220, 580])

        module_list.currentTextChanged.connect(self.show_description)

    def show_description(self, name: str) -> None:
        module = proc_name_mapper.get(name.lower()) or getattr(gsw, name, None)
        text = getdoc(module) if callable(module) else None
        self.description.setPlainText(f"{name}\n\n{text}")


class WorkflowEntry(QGroupBox):
    """Display the controls for one workflow in the Processing tab."""

    def __init__(self, name: str, parent=None) -> None:
        super().__init__(parent)

        self.enabled = QCheckBox(name)
        self.edit_button = QPushButton("Edit")
        self.show_modules_button = QPushButton("Show Modules")
        self.remove_button = QPushButton("Remove")

        layout = QHBoxLayout(self)
        layout.addWidget(self.enabled, 1)
        layout.addWidget(self.edit_button)
        layout.addWidget(self.show_modules_button)
        layout.addWidget(self.remove_button)
