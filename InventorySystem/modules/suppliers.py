from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QFormLayout, QLineEdit, QPushButton, QMessageBox
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem import store_data as store


class SuppliersWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Suppliers Module")
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Contact", "Phone", "Email", "Status"])
        layout.addWidget(self.table)
        self.load_suppliers()

        form = QFormLayout()
        self.name_input = QLineEdit()
        self.contact_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.status_input = QLineEdit()
        form.addRow("Name:", self.name_input)
        form.addRow("Contact:", self.contact_input)
        form.addRow("Phone:", self.phone_input)
        form.addRow("Email:", self.email_input)
        form.addRow("Status:", self.status_input)
        layout.addLayout(form)

        add_btn = QPushButton("Add Supplier")
        add_btn.clicked.connect(self.add_supplier)
        layout.addWidget(add_btn)

        self.setLayout(layout)

    def load_suppliers(self):
        self.table.setRowCount(len(store.suppliers))
        for row, supplier in enumerate(store.suppliers):
            self.table.setItem(row, 0, QTableWidgetItem(supplier["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(supplier["contact"]))
            self.table.setItem(row, 2, QTableWidgetItem(supplier["phone"]))
            self.table.setItem(row, 3, QTableWidgetItem(supplier["email"]))
            self.table.setItem(row, 4, QTableWidgetItem(supplier["status"]))

    def add_supplier(self):
        new_supplier = {
            "name": self.name_input.text(),
            "contact": self.contact_input.text(),
            "phone": self.phone_input.text(),
            "email": self.email_input.text(),
            "status": self.status_input.text()
        }
        store.suppliers.append(new_supplier)
        self.load_suppliers()
        QMessageBox.information(self, "Success", "Supplier added successfully!")
