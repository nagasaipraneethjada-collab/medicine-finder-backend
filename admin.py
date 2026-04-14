from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from db import get_connection

admin = Blueprint('admin', __name__)

@admin.route('/admin/medicines', methods=['GET'])
def get_medicines():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT m.*, p.name as pharmacy_name 
            FROM medicines m
            JOIN pharmacies p ON m.pharmacy_id = p.pharmacy_id
        """)
        medicines = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(medicines), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@admin.route('/admin/medicines', methods=['POST'])
def add_medicine():
    data = request.get_json()
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO medicines (pharmacy_id, name, generic_name, category, manufacturer, price, stock_qty)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (data['pharmacy_id'], data['name'], data.get('generic_name', ''),
              data.get('category', ''), data.get('manufacturer', ''),
              data['price'], data.get('stock_qty', 0)))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Medicine added successfully!"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@admin.route('/admin/medicines/<int:id>', methods=['PUT'])
def update_medicine(id):
    data = request.get_json()
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE medicines SET name=%s, price=%s, stock_qty=%s WHERE medicine_id=%s
        """, (data['name'], data['price'], data['stock_qty'], id))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Medicine updated!"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@admin.route('/admin/medicines/<int:id>', methods=['DELETE'])
def delete_medicine(id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM medicines WHERE medicine_id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Medicine deleted!"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@admin.route('/admin/orders', methods=['GET'])
def get_orders():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT o.*, u.name as user_name, u.email, p.name as pharmacy_name
            FROM orders o
            JOIN users u ON o.user_id = u.user_id
            JOIN pharmacies p ON o.pharmacy_id = p.pharmacy_id
            ORDER BY o.ordered_at DESC
        """)
        orders = cursor.fetchall()
        for order in orders:
            if order.get('ordered_at'):
                order['ordered_at'] = str(order['ordered_at'])
            if order.get('updated_at'):
                order['updated_at'] = str(order['updated_at'])
        cursor.close()
        conn.close()
        return jsonify(orders), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@admin.route('/admin/users', methods=['GET'])
def get_users():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, name, email, phone, role, created_at FROM users")
        users = cursor.fetchall()
        for user in users:
            if user.get('created_at'):
                user['created_at'] = str(user['created_at'])
        cursor.close()
        conn.close()
        return jsonify(users), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@admin.route('/admin/pharmacies', methods=['GET'])
def get_pharmacies():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pharmacies")
        pharmacies = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(pharmacies), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400
