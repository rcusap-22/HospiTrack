import pymysql
import pymysql.cursors


class DataStore:
    def _get_db(self):
        """Get database connection - import delayed to avoid Qt conflict"""
        return pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="hospitrack",
            cursorclass=pymysql.cursors.DictCursor
        )

    @property
    def requests(self):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM requests")
        result = cursor.fetchall()
        cursor.close()
        db.close()
        return result

    @property
    def inventory(self):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM inventory")
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return {row['item_name']: {
            'current_stock': row['current_stock'],
            'min_threshold': row['min_threshold'],
            'unit': row['unit'],
            'supplier': row['supplier']
        } for row in rows}

    @property
    def purchase_orders(self):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("SELECT po_number, supplier, date, amount, status FROM purchase_orders")
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return [{'po': r['po_number'], 'supplier': r['supplier'], 'date': str(r['date']),
                 'amount': r['amount'], 'status': r['status']} for r in rows]

    @property
    def suppliers(self):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM suppliers")
        result = cursor.fetchall()
        cursor.close()
        db.close()
        return result

    def update_request_status(self, req_id, new_status):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE requests SET status = %s WHERE id = %s", (new_status, req_id))
        db.commit()
        cursor.close()
        db.close()

    def add_request(self, req_data):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO requests (id, item, quantity, requestor, priority, status, date) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (req_data['id'], req_data['item'], req_data['quantity'], req_data['requestor'],
             req_data['priority'], req_data['status'], req_data['date'])
        )
        db.commit()
        cursor.close()
        db.close()

    def update_inventory_stock(self, item_name, new_stock):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE inventory SET current_stock = %s WHERE item_name = %s", (new_stock, item_name))
        db.commit()
        cursor.close()
        db.close()

    def add_request_to_db(self, new_id, item, quantity, requestor, priority, date):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO requests (id, item, quantity, requestor, priority, status, date) VALUES (%s, %s, %s, %s, %s, 'Pending', %s)",
            (new_id, item, quantity, requestor, priority, date)
        )
        db.commit()
        cursor.close()
        db.close()

    def update_po_status(self, po_number, new_status):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE purchase_orders SET status = %s WHERE po_number = %s", (new_status, po_number))
        db.commit()
        cursor.close()
        db.close()

    def add_purchase_order(self, po_data):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO purchase_orders (po_number, supplier, date, amount, status) VALUES (%s, %s, %s, %s, %s)",
            (po_data['po'], po_data['supplier'], po_data['date'], po_data['amount'], po_data['status'])
        )
        db.commit()
        cursor.close()
        db.close()

    def get_next_request_id(self):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id FROM requests ORDER BY id DESC LIMIT 1")
        result = cursor.fetchone()
        cursor.close()
        db.close()

        if result:
            last_num = int(result['id'][3:])
            return f"REQ{str(last_num + 1).zfill(3)}"
        return "REQ001"

    def add_inventory_item(self, item_name, item_data):
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO inventory (item_name, current_stock, min_threshold, unit, supplier) VALUES (%s, %s, %s, %s, %s)",
            (item_name, item_data['current_stock'], item_data['min_threshold'],
             item_data['unit'], item_data['supplier'])
        )
        db.commit()
        cursor.close()
        db.close()

    def delete_inventory_item(self, item_name):
        """Delete an inventory item from database"""
        db = self._get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM inventory WHERE item_name = %s", (item_name,))
        db.commit()
        cursor.close()
        db.close()


store = DataStore()