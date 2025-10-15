from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem import store_data as store


class ApprovalsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Approvals Module")
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Item", "Quantity", "Requestor", "Status"])
        layout.addWidget(self.table)
        self.load_requests()

        approve_btn = QPushButton("Approve Selected")
        approve_btn.clicked.connect(self.approve_request)
        layout.addWidget(approve_btn)

        self.setLayout(layout)

    def load_requests(self):
        self.table.setRowCount(len(store.requests))
        for row, req in enumerate(store.requests):
            self.table.setItem(row, 0, QTableWidgetItem(req["id"]))
            self.table.setItem(row, 1, QTableWidgetItem(req["item"]))
            self.table.setItem(row, 2, QTableWidgetItem(str(req["quantity"])))
            self.table.setItem(row, 3, QTableWidgetItem(req["requestor"]))
            self.table.setItem(row, 4, QTableWidgetItem(req["status"]))

    def approve_request(self):
        selected = self.table.currentRow()
        if selected >= 0:
            store.requests[selected]["status"] = "Approved"
            self.load_requests()
            QMessageBox.information(self, "Approved", "Request approved successfully!")
