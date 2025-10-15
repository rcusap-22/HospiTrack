from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem import store_data as store


class PerformanceWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Supplier Performance Module")
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Supplier", "Performance Score"])
        layout.addWidget(self.table)

        self.load_performance()
        self.setLayout(layout)

    def load_performance(self):
        self.table.setRowCount(len(store.supplier_performance))
        for row, (supplier, score) in enumerate(store.supplier_performance.items()):
            self.table.setItem(row, 0, QTableWidgetItem(supplier))
            self.table.setItem(row, 1, QTableWidgetItem(str(score)))
