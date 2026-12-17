from PySide6.QtCore import Qt
from PySide6.QtWidgets import QSpinBox, QTableWidgetItem

from ctdclient.view_qt.measurements import BottleDepths


class BottleController:
    """Keep the temporary bottle table in sync with the configured count."""

    def __init__(self, view: BottleDepths, count: QSpinBox) -> None:
        self.table = view.table
        self.set_bottle_count(count.value())
        count.valueChanged.connect(self.set_bottle_count)
        view.reset_button.clicked.connect(self.reset_bottles)

    def reset_bottles(self) -> None:
        for row in range(self.table.rowCount()):
            self.table.item(row, 1).setText("")

    def set_bottle_count(self, bottle_count: int) -> None:
        first_new_row = self.table.rowCount()
        self.table.setRowCount(bottle_count)
        for row in range(first_new_row, bottle_count):
            bottle = QTableWidgetItem(f"{row + 1}")
            bottle.setFlags(Qt.ItemFlag.NoItemFlags)
            bottle.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, bottle)
            empty_entry = QTableWidgetItem("")
            empty_entry.setFlags(
                Qt.ItemFlag.ItemIsEditable
                | Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsSelectable
            )
            empty_entry.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 1, empty_entry)
