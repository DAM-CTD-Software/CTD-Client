from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class Settings(QWidget):
    """Group the settings controls."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        measurement_settings = Measurement()
        proccessing_settings = Proccessing()

        layout.addWidget(measurement_settings)
        layout.addWidget(proccessing_settings)
        layout.addStretch()


class Measurement(QGroupBox):
    """Provide fields for cast number, position alias, and bottle count."""

    def __init__(self, parent=None) -> None:
        super().__init__("Measurement settings", parent)
        layout = QGridLayout(self)

        self.seasave_psa_label = QLabel("Select Seasave psa file")
        self.seasave_psa_edit = QLineEdit(
            placeholderText="Select a SeaSave PSA file…"
        )
        self.seasave_psa_path = QPushButton("Browse")
        self.seasave_psa_path.clicked.connect(
            lambda: browse_files(
                self.seasave_psa_edit,
                False,
                "Seasave psa",
                "SeaSave PSA files (*.psa)",
            )
        )

        self.output_dir_label = QLabel("Select output directory")
        self.output_dir_edit = QLineEdit(placeholderText="Select a directory…")
        self.output_dir_path = QPushButton("Browse")
        self.output_dir_path.clicked.connect(
            lambda: browse_files(self.output_dir_edit, True, "Output", "")
        )

        self.xmlcon_label = QLabel("Select XMLCON file")
        self.xmlcon_edit = QLineEdit(placeholderText="Select a XMLCON file…")
        self.xmlcon_path = QPushButton("Browse")
        self.xmlcon_path.clicked.connect(
            lambda: browse_files(
                self.xmlcon_edit, False, "XMLCON", "XMLCON file (*.XMLCON)"
            )
        )

        self.cast_number_label = QLabel("Cast Number")
        self.cast_number = QSpinBox()
        self.cast_number.setRange(1, 999999)

        self.override_pos_alias_label = QLabel("Override position alias")
        self.pos_alias_override = QLineEdit()

        self.bottles_label = QLabel("Set Bottles count")
        self.bottles_edit = QLineEdit()

        layout.addWidget(self.seasave_psa_label, 0, 0)
        layout.addWidget(self.seasave_psa_edit, 0, 1)
        layout.addWidget(self.seasave_psa_path, 0, 2)
        layout.addWidget(self.output_dir_label, 1, 0)
        layout.addWidget(self.output_dir_edit, 1, 1)
        layout.addWidget(self.output_dir_path, 1, 2)
        layout.addWidget(self.xmlcon_label, 2, 0)
        layout.addWidget(self.xmlcon_edit, 2, 1)
        layout.addWidget(self.xmlcon_path, 2, 2)
        layout.addWidget(self.bottles_label, 3, 0)
        layout.addWidget(self.bottles_edit, 3, 1)
        layout.addWidget(self.cast_number_label, 4, 0)
        layout.addWidget(self.cast_number, 4, 1)
        layout.addWidget(self.override_pos_alias_label, 5, 0)
        layout.addWidget(self.pos_alias_override, 5, 1)

        def browse_files(
            edit_QLineEdit: QLineEdit, dir: bool, name: str, suffix: str
        ) -> None:
            if dir:
                path = QFileDialog.getExistingDirectory(
                    self, f"Select {name} directory"
                )
                edit_QLineEdit.setText(path)
            else:
                path, _ = QFileDialog.getOpenFileName(
                    self, f"Select {name} file", "", suffix
                )
                edit_QLineEdit.setText(path)


class Proccessing(QGroupBox):
    """Provide a section for processing preferences."""

    def __init__(self, parent=None) -> None:
        super().__init__("Proccessing settings", parent)
        layout = QGridLayout(self)


class Expert(QGroupBox):
    """Provide a section for expert preferences."""

    def __init__(self, parent=None) -> None:
        super().__init__("Expert settings", parent)
        dship_label = QLabel
        layout = QGridLayout(self)
