from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem import store_data as store


class PurchaseOrdersWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Purchase Orders Module")
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["PO", "Supplier", "Date", "Status"])
        layout.addWidget(self.table)
        self.load_orders()

        mark_delivered_btn = QPushButton("Mark as Delivered")
        mark_delivered_btn.clicked.connect(self.mark_delivered)
        layout.addWidget(mark_delivered_btn)

        self.setLayout(layout)

    def load_orders(self):
        self.table.setRowCount(len(store.purchase_orders))
        for row, order in enumerate(store.purchase_orders):
            self.table.setItem(row, 0, QTableWidgetItem(order["po"]))
            self.table.setItem(row, 1, QTableWidgetItem(order["supplier"]))
            self.table.setItem(row, 2, QTableWidgetItem(order["date"]))
            self.table.setItem(row, 3, QTableWidgetItem(order["status"]))

    def mark_delivered(self):
        selected = self.table.currentRow()
        if selected >= 0:
            store.purchase_orders[selected]["status"] = "Delivered"
            self.load_orders()
            QMessageBox.information(self, "Updated", "Order marked as delivered!")
