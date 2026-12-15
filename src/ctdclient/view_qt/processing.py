from inspect import getdoc
from pathlib import Path

import gsw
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
    """Display the workflow controls and entries."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)

        self.load_workflow_btn = QPushButton(self)
        self.load_workflow_btn.setText("Load an existing Workflow")
        self.new_workflow_btn = QPushButton(self)
        self.new_workflow_btn.setText("Create a new Workflow")
        scrollable_area = QScrollArea()
        scrollable_area.setWidgetResizable(True)
        container = QWidget()
        self.entries = QVBoxLayout(container)
        self.entries.setAlignment(Qt.AlignmentFlag.AlignTop)

        scrollable_area.setWidget(container)

        layout.addWidget(self.load_workflow_btn)
        layout.addWidget(self.new_workflow_btn)
        layout.addWidget(scrollable_area)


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
        self.button(QMessageBox.StandardButton.Yes).setToolTip(
            "Remove the workflow and permanently delete its source file."
        )
        self.button(QMessageBox.StandardButton.No).setToolTip(
            "Remove the workflow from the list but keep its source file."
        )
        self.button(QMessageBox.StandardButton.Cancel).setToolTip(
            "Cancel without making any changes."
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
