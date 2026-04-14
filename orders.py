from flask import Blueprint, request, jsonify
from db import get_connection

orders = Blueprint('orders', __name__)

@orders.route('/order', methods=['POST'])
def place_order():
    data = request.get_json()
    user_id = data['user_id']
    pharmacy_id = data['pharmacy_id']
    order_type = data.get('order_type', 'delivery')
    delivery_address = data.get('delivery_address', '')
    items = data['items']

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Calculate total
        total = 0
        for item in items:
            cursor.execute("SELECT price, stock_qty FROM medicines WHERE medicine_id = %s", (item['medicine_id'],))
            medicine = cursor.fetchone()
            if not medicine:
                return jsonify({"error": f"Medicine {item['medicine_id']} not found"}), 404
            if medicine['stock_qty'] < item['quantity']:
                return jsonify({"error": "Insufficient stock"}), 400
            total += float(medicine['price']) * item['quantity']

        # Create order
        cursor.execute(
            "INSERT INTO orders (user_id, pharmacy_id, order_type, delivery_address, total_amount) VALUES (%s, %s, %s, %s, %s)",
            (user_id, pharmacy_id, order_type, delivery_address, total)
        )
        order_id = cursor.lastrowid

        # Insert order items and update stock
        for item in items:
            cursor.execute("SELECT price FROM medicines WHERE medicine_id = %s", (item['medicine_id'],))
            medicine = cursor.fetchone()
            cursor.execute(
                "INSERT INTO order_items (order_id, medicine_id, quantity, unit_price) VALUES (%s, %s, %s, %s)",
                (order_id, item['medicine_id'], item['quantity'], medicine['price'])
            )
            cursor.execute(
                "UPDATE medicines SET stock_qty = stock_qty - %s WHERE medicine_id = %s",
                (item['quantity'], item['medicine_id'])
            )

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Order placed successfully!", "order_id": order_id, "total": total}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400
