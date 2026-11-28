import tomllib
from inspect import getdoc

import gsw
from ctdam.entry.gui import MainWindow as ModuleEditor
from ctdam.proc.modules import proc_name_mapper
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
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
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)

        load_workflow_btn = QPushButton(self)
        load_workflow_btn.setText("Load an existing Workflow")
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

        def open_editor(file_path=None):
            editor = ModuleEditor()
            editor.setParent(self, Qt.WindowType.Window)
            editor.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            editor.workflow_saved.connect(add_workflow)
            if file_path is not None:
                # The new editor's startup document has no user edits.
                editor.current_toml_document = None
                editor.load_toml(file_path=file_path)
                if editor.current_toml_document is None:
                    editor.deleteLater()
                    return
            editor.resize(1000, 1000)
            editor.show()

        def add_workflow(path):
            path = path.resolve()
            if path not in displayed_workflow_paths:
                entry = WorkflowEntry(path.name)
                entry.edit_button.clicked.connect(lambda: open_editor(path))
                entry.show_modules_button.clicked.connect(
                    lambda: self.show_modules(path)
                )
                entries.addWidget(entry)
                displayed_workflow_paths.add(path)

    def show_modules(self, path):
        try:
            with path.open("rb") as file:
                modules = tomllib.load(file).get("modules", {})
            if not isinstance(modules, dict):
                raise ValueError("The modules setting must be a TOML table.")
        except Exception as error:
            QMessageBox.warning(self, "Cannot read workflow", str(error))
            return

        dialog = ModulesDialog(list(modules), self)
        dialog.exec()
        dialog.deleteLater()


class ModulesDialog(QDialog):
    # still mising custom parameters and parameters right now it shows on description.
    def __init__(self, module_names: list[str], parent=None):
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

    def show_description(self, name):
        module = proc_name_mapper.get(name.lower()) or getattr(gsw, name, None)
        text = getdoc(module) if callable(module) else None
        self.description.setPlainText(f"{name}\n\n{text}")


class WorkflowEntry(QGroupBox):
    "Represents an Entry of a proccessing workflow"

    def __init__(self, name: str, parent=None):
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
