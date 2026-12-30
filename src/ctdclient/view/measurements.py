from PySide6.QtCore import QElapsedTimer, Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)


class Measurements(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        content = QHBoxLayout()
        layout.addLayout(content, 1)
        left = QVBoxLayout()
        content.addLayout(left, 3)

        self.alerts = Alerts(self)
        self.live_view = LiveView(self)
        self.bottle_depths = BottleDepths()
        left.addWidget(self.alerts)
        left.addWidget(self.live_view, 1)
        content.addWidget(self.bottle_depths, 2)

        self.measurement_group = QGroupBox("Measurement", self)
        controls = QGridLayout(self.measurement_group)
        left.addWidget(self.measurement_group)

        self.current_filename = QLabel("--")
        self.last_filename = QLabel("--")
        controls.addWidget(QLabel("Current file"), 0, 0)
        controls.addWidget(self.current_filename, 0, 1)
        controls.addWidget(QLabel("Last file name"), 1, 0)
        controls.addWidget(self.last_filename, 1, 1)

        self.operator = QComboBox()
        controls.addWidget(QLabel("Operator"), 2, 0)
        controls.addWidget(self.operator, 2, 1)

        controls.setColumnStretch(1, 1)

        self.stopwatch = Stopwatch(self)
        stopwatch = QHBoxLayout()
        stopwatch.setAlignment(Qt.AlignmentFlag.AlignCenter)
        stopwatch.addWidget(self.stopwatch)
        stopwatch.addStretch()
        layout.addLayout(stopwatch)

        self.autostart = QCheckBox("Autostart")
        self.autostart.setChecked(False)
        self.autostart.setToolTip(
            "Automatically start real-time data acquisition in Seasave when you click Start Seasave."
        )
        self.autoproccess = QCheckBox("Auto Proccess")
        self.autoproccess.setToolTip(
            "Automatically process the data after each measurement."
        )
        options = QHBoxLayout()
        options.addWidget(self.autostart)
        options.addWidget(
            self.autoproccess, alignment=Qt.AlignmentFlag.AlignRight
        )
        layout.addLayout(options)

        self.measurement_button = QPushButton("Start Seasave")
        self.processing_button = QPushButton("Run Processing")
        self.measurement_button.setEnabled(False)
        self.processing_button.setEnabled(False)
        actions = QHBoxLayout()
        actions.addWidget(self.measurement_button)
        actions.addStretch()
        actions.addWidget(self.processing_button)
        layout.addLayout(actions)


class Alerts(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Alerts", parent)
        layout = QVBoxLayout(self)
        self.alerts_label = QLabel("No alerts")
        layout.addWidget(self.alerts_label)


class Stopwatch(QPushButton):
    def __init__(self, parent=None):
        super().__init__("00:00:00", parent)
        self.setMinimumSize(220, 70)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Click to reset stopwatch")
        self.setAccessibleName("Stopwatch: click to reset")

        self._elapsed = QElapsedTimer()
        self._elapsed.start()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.update_time)
        self._timer.start(250)
        self.clicked.connect(self.reset)

    def reset(self):
        self._elapsed.restart()
        self.update_time()

    def update_time(self):
        hours, remainder = divmod(self._elapsed.elapsed() // 1000, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.setText(f"{hours:02}:{minutes:02}:{seconds:02}")


class LiveView(QGroupBox):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("Live View", parent)
        layout = QVBoxLayout(self)
        self.parameter_names = ([], [])
        self.value_labels = []
        self.rows = QGridLayout()
        self.rows.setColumnStretch(1, 1)
        self.rows.setColumnStretch(3, 1)
        layout.addLayout(self.rows)
        layout.addStretch()

    def show_values(
        self,
        injected: list[tuple[str, str]],
        additional: list[tuple[str, str]],
    ) -> None:
        names = (
            [name for name, _ in injected],
            [name for name, _ in additional],
        )
        if names != self.parameter_names:
            self.parameter_names = names
            self.build_rows(*names)
        for label, (_, value) in zip(self.value_labels, injected + additional):
            label.setText(value or "--")

    def build_rows(self, injected: list[str], additional: list[str]) -> None:
        self.value_labels.clear()
        while self.rows.count():
            self.rows.takeAt(0).widget().deleteLater()

        self.add_parameters(injected, 0)
        if additional:
            row = (len(injected) + 1) // 2
            self.rows.addWidget(
                QLabel("<b>Additional parameters</b>"), row, 0, 1, 4
            )
            self.add_parameters(additional, row + 1)

    def add_parameters(self, names: list[str], start_row: int) -> None:
        for index, name in enumerate(names):
            row = start_row + index // 2
            column = (index % 2) * 2
            value_label = QLabel("--")
            self.value_labels.append(value_label)
            self.rows.addWidget(QLabel(name), row, column)
            self.rows.addWidget(value_label, row, column + 1)


class BottleDepths(QGroupBox):
    def __init__(self):
        super().__init__("Bottle depths (m)")
        layout = QVBoxLayout(self)
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Bottle", "Depth (m)"])
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.CurrentChanged
        )
        self.table.setStyleSheet("""
    QLineEdit {
        qproperty-alignment: AlignCenter;
    }
""")

        layout.addWidget(self.table)

        self.reset_button = QPushButton("Reset bottles")
        layout.addWidget(self.reset_button)
