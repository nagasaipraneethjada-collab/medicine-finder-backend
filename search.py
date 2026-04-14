from flask import Blueprint, request, jsonify
from db import get_connection

search = Blueprint('search', __name__)

@search.route('/search', methods=['GET'])
def search_medicine():
    query = request.args.get('name', '')

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT m.medicine_id, m.name, m.generic_name, m.category,
                   m.manufacturer, m.price, m.stock_qty,
                   p.name as pharmacy_name, p.address as pharmacy_address,
                   p.phone as pharmacy_phone
            FROM medicines m
            JOIN pharmacies p ON m.pharmacy_id = p.pharmacy_id
            WHERE m.name LIKE %s AND m.stock_qty > 0
        """, (f'%{query}%',))
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(results), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400
