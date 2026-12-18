
from flask import Blueprint, request, jsonify, session
from models.order import create_order

order_bp = Blueprint("orders", __name__)


@order_bp.route("/place-order", methods=["POST"])
def place_order():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please login before placing an order."
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    shipping_address = data.get("shipping_address", "").strip()
    phone = data.get("phone", "").strip()
    items = data.get("items")

    if not shipping_address or not phone or not items:
        return jsonify({
            "success": False,
            "message": "Address, phone and products are required."
        }), 400

    if not isinstance(items, list):
        return jsonify({
            "success": False,
            "message": "Invalid products list."
        }), 400

    success, result = create_order(
        user_id,
        shipping_address,
        phone,
        items
    )

    if success:
        return jsonify({
            "success": True,
            "message": "Order placed successfully.",
            "order": result
        }), 201

    return jsonify({
        "success": False,
        "message": result
    }), 400
