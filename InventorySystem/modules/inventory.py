from PyQt6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QHeaderView, QPushButton, QDialog,
                             QFormLayout, QLineEdit, QComboBox, QMessageBox)
from PyQt6.QtGui import QColor
import sys
import os

# FIXED: Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from InventorySystem.store_data import store


class UpdateStockDialog(QDialog):
    def __init__(self, item_name, current_stock, parent=None):
        super().__init__(parent)
        self.item_name = item_name
        self.setWindowTitle(f"Update Stock - {item_name}")
        self.setFixedSize(400, 250)
        self.init_ui(current_stock)

    def init_ui(self, current_stock):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel(f"Update Stock: {self.item_name}")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        form = QFormLayout()

        current_label = QLabel(f"Current Stock: {current_stock}")
        current_label.setStyleSheet("font-size: 13px; color: #666;")
        layout.addWidget(current_label)

        self.new_stock_input = QLineEdit()
        self.new_stock_input.setPlaceholderText("Enter new stock quantity")
        self.new_stock_input.setFixedHeight(40)
        form.addRow("New Stock:", self.new_stock_input)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()

        update_btn = QPushButton("Update")
        update_btn.setFixedHeight(40)
        update_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(40)
        cancel_btn.setStyleSheet("background-color: #666;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(update_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_new_stock(self):
        return self.new_stock_input.text()


class AddItemDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Item")
        self.setFixedSize(500, 400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Add New Inventory Item")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0078d7;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(15)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter item name")
        self.name_input.setFixedHeight(40)
        form.addRow("Item Name:", self.name_input)

        self.stock_input = QLineEdit()
        self.stock_input.setPlaceholderText("Enter initial stock")
        self.stock_input.setFixedHeight(40)
        form.addRow("Initial Stock:", self.stock_input)

        self.threshold_input = QLineEdit()
        self.threshold_input.setPlaceholderText("Enter minimum threshold")
        self.threshold_input.setFixedHeight(40)
        form.addRow("Min Threshold:", self.threshold_input)

        self.unit_input = QLineEdit()
        self.unit_input.setPlaceholderText("e.g., pcs, bottles, rolls")
        self.unit_input.setFixedHeight(40)
        form.addRow("Unit:", self.unit_input)

        self.supplier_combo = QComboBox()
        supplier_names = [s["name"] for s in store.suppliers]
        self.supplier_combo.addItems(supplier_names)
        self.supplier_combo.setFixedHeight(40)
        form.addRow("Supplier:", self.supplier_combo)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()

        add_btn = QPushButton("Add Item")
        add_btn.setFixedHeight(45)
        add_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(45)
        cancel_btn.setStyleSheet("background-color: #666;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(add_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_data(self):
        return {
            "name": self.name_input.text(),
            "stock": self.stock_input.text(),
            "threshold": self.threshold_input.text(),
            "unit": self.unit_input.text(),
            "supplier": self.supplier_combo.currentText()
        }


class InventoryWidget(QWidget):
    def __init__(self, role):
        super().__init__()
        self.role = role
        print(f"InventoryWidget: Initializing for role {role}")
        self.initUI()

    def initUI(self):
        print("InventoryWidget: Building UI...")
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        header_layout = QHBoxLayout()

        title = QLabel("Inventory Management")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #333;")
        header_layout.addWidget(title)

        # Low stock badge
        self.badge_label = QLabel()
        self.update_badge()
        header_layout.addWidget(self.badge_label)

        header_layout.addStretch()

        # Search bar
        search_label = QLabel("Search:")
        header_layout.addWidget(search_label)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search items...")
        self.search_input.setFixedWidth(200)
        self.search_input.textChanged.connect(self.load_inventory)
        header_layout.addWidget(self.search_input)

        # Admin buttons
        if self.role == "admin":
            update_btn = QPushButton("Update Stock")
            update_btn.setFixedSize(150, 40)
            update_btn.clicked.connect(self.update_stock)
            header_layout.addWidget(update_btn)

            add_btn = QPushButton("+ Add Item")
            add_btn.setFixedSize(120, 40)
            add_btn.setStyleSheet("background-color: #27ae60;")
            add_btn.clicked.connect(self.add_item)
            header_layout.addWidget(add_btn)

            delete_btn = QPushButton("Delete Item")
            delete_btn.setFixedSize(120, 40)
            delete_btn.setStyleSheet("background-color: #d32f2f;")
            delete_btn.clicked.connect(self.delete_item)
            header_layout.addWidget(delete_btn)

        layout.addLayout(header_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Item", "Current Stock", "Min Threshold", "Unit", "Supplier"])
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Item", "Current Stock", "Min Threshold", "Unit", "Supplier"])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        header = self.table.horizontalHeader()
        if header:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.load_inventory()
        layout.addWidget(self.table)

        self.setLayout(layout)
        print("InventoryWidget: Complete!")

    def mousePressEvent(self, event):
        """Clear table selection when clicking outside the table"""
        if not self.table.geometry().contains(event.pos()):
            self.table.clearSelection()
        super().mousePressEvent(event)

    def update_badge(self):
        """Update the low stock badge"""
        low_stock_count = sum(1 for data in store.inventory.values() if data["current_stock"] < data["min_threshold"])
        self.badge_label.setText(f"({low_stock_count} Low Stock)")
        self.badge_label.setStyleSheet("font-size: 14px; color: #d32f2f; font-weight: bold; margin-left: 10px;")

    def load_inventory(self):
        print("Loading inventory...")
        search_text = self.search_input.text().lower() if hasattr(self, 'search_input') else ""

        # Filter inventory by search
        filtered_items = {k: v for k, v in store.inventory.items() if search_text in k.lower()}

        print(f"Filtered inventory count: {len(filtered_items)}")

        self.table.setRowCount(len(filtered_items))
        for row, (item_name, item_data) in enumerate(filtered_items.items()):
            self.table.setItem(row, 0, QTableWidgetItem(item_name))
            self.table.setItem(row, 1, QTableWidgetItem(str(item_data["current_stock"])))
            self.table.setItem(row, 2, QTableWidgetItem(str(item_data["min_threshold"])))
            self.table.setItem(row, 3, QTableWidgetItem(item_data["unit"]))
            self.table.setItem(row, 4, QTableWidgetItem(item_data.get("supplier", "N/A")))

            # Highlight low stock items
            if item_data["current_stock"] < item_data["min_threshold"]:
                for col in range(5):
                    item = self.table.item(row, col)
                    if item:
                        item.setBackground(QColor("#ffebee"))
                        item.setForeground(QColor("#c62828"))

        self.update_badge()
        print("Load inventory complete!")

    def update_stock(self):
        selected = self.table.currentRow()
        if selected >= 0:
            item_name = self.table.item(selected, 0).text()
            current_stock = int(self.table.item(selected, 1).text())

            dialog = UpdateStockDialog(item_name, current_stock, self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                new_stock = dialog.get_new_stock()

                # Validation
                if not new_stock.isdigit() or int(new_stock) < 0:
                    QMessageBox.warning(self, "Invalid Input", "Please enter a valid non-negative number.")
                    return

                # Update database
                try:
                    print(f"Updating {item_name} from {current_stock} to {new_stock}")
                    store.update_inventory_stock(item_name, int(new_stock))

                    # Reload table to show changes
                    self.load_inventory()

                    QMessageBox.information(self, "Success", f"{item_name} stock updated to {new_stock}!")
                except Exception as e:
                    print(f"Error updating stock: {e}")
                    QMessageBox.critical(self, "Error", f"Failed to update stock: {str(e)}")


        else:
            QMessageBox.warning(self, "No Selection", "Please select an item to update.")

    def add_item(self):
        dialog = AddItemDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()

            # Validation
            if not data["name"].strip():
                QMessageBox.warning(self, "Invalid Input", "Item name cannot be empty.")
                return

            if data["name"] in store.inventory:
                QMessageBox.warning(self, "Duplicate Item", "This item already exists in inventory.")
                return

            if not data["stock"].isdigit() or int(data["stock"]) < 0:
                QMessageBox.warning(self, "Invalid Input", "Please enter a valid stock quantity.")
                return

            if not data["threshold"].isdigit() or int(data["threshold"]) < 0:
                QMessageBox.warning(self, "Invalid Input", "Please enter a valid threshold.")
                return

            if not data["unit"].strip():
                QMessageBox.warning(self, "Invalid Input", "Unit cannot be empty.")
                return

            # FIXED: Add to database instead of just memory
            item_data = {
                "current_stock": int(data["stock"]),
                "min_threshold": int(data["threshold"]),
                "unit": data["unit"],
                "supplier": data["supplier"]
            }

            try:
                store.add_inventory_item(data["name"], item_data)
                self.load_inventory()
                QMessageBox.information(self, "Success", f"{data['name']} added to inventory!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add item: {str(e)}")

    def delete_item(self):
        """Delete selected inventory item"""
        selected = self.table.currentRow()
        if selected >= 0:
            item_name = self.table.item(selected, 0).text()

            # Confirmation dialog
            reply = QMessageBox.question(
                self,
                "Confirm Deletion",
                f"Are you sure you want to delete '{item_name}' from inventory?\n\n"
                f"This action cannot be undone and will permanently remove:\n"
                f"- The item from inventory\n"
                f"- All historical data for this item\n\n"
                f"Continue with deletion?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No  # Default to No for safety
            )

            if reply == QMessageBox.StandardButton.Yes:
                try:
                    # Delete from database
                    store.delete_inventory_item(item_name)

                    # Reload table
                    self.load_inventory()

                    QMessageBox.information(
                        self,
                        "Success",
                        f"'{item_name}' has been permanently deleted from inventory."
                    )
                except Exception as e:
                    QMessageBox.critical(
                        self,
                        "Error",
                        f"Failed to delete item: {str(e)}"
                    )
        else:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select an item to delete."
            )