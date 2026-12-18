
from flask import Blueprint, request, jsonify, session
from models.admin import login_admin
from database.db import get_db_connection

admin_bp = Blueprint("admin", __name__)


# ======================================
# ADMIN LOGIN
# ======================================

@admin_bp.route("/login", methods=["POST"])
def admin_login():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    username = data.get("username", "").strip().lower()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required."
        }), 400

    admin = login_admin(username, password)

    if admin:
        session.clear()
        session["admin_id"] = admin["admin_id"]

        return jsonify({
            "success": True,
            "message": "Admin login successful.",
            "admin": admin
        })

    return jsonify({
        "success": False,
        "message": "Invalid admin username or password."
    }), 401


# ======================================
# ADMIN LOGOUT
# ======================================

@admin_bp.route("/logout", methods=["POST"])
def admin_logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Admin logout successful."
    })


# ======================================
# ADMIN PROFILE
# ======================================

@admin_bp.route("/me", methods=["GET"])
def admin_me():

    admin_id = session.get("admin_id")

    if not admin_id:
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    return jsonify({
        "success": True,
        "admin_id": admin_id
    })


# ======================================
# ADMIN DASHBOARD STATISTICS
# ======================================

@admin_bp.route("/stats", methods=["GET"])
def admin_stats():

    if not session.get("admin_id"):
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM products")
        total_products = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM users")
        total_users = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM orders")
        total_orders = cursor.fetchone()["total"]

        return jsonify({
            "success": True,
            "total_products": total_products,
            "total_users": total_users,
            "total_orders": total_orders
        })

    except Exception as error:
        print("Admin Stats Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to load dashboard statistics."
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# ADMIN VIEW ALL ORDERS
# ======================================

@admin_bp.route("/orders", methods=["GET"])
def admin_get_orders():

    if not session.get("admin_id"):
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                o.order_id,
                o.user_id,
                u.full_name,
                u.email,
                o.total_amount,
                o.order_status,
                o.payment_method,
                o.payment_status,
                o.shipping_address,
                o.phone,
                o.created_at,
                GROUP_CONCAT(
                    CONCAT(p.product_name, ' (Qty: ', oi.quantity, ')')
                    SEPARATOR ', '
                ) AS products
            FROM orders o
            JOIN users u ON o.user_id = u.user_id
            LEFT JOIN order_items oi ON o.order_id = oi.order_id
            LEFT JOIN products p ON oi.product_id = p.product_id
            GROUP BY
                o.order_id,
                o.user_id,
                u.full_name,
                u.email,
                o.total_amount,
                o.order_status,
                o.payment_method,
                o.payment_status,
                o.shipping_address,
                o.phone,
                o.created_at
            ORDER BY o.created_at DESC
        """)

        orders = cursor.fetchall()

        for order in orders:
            if order["created_at"]:
                order["created_at"] = order["created_at"].strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

            order["total_amount"] = float(order["total_amount"])

        return jsonify({
            "success": True,
            "total_orders": len(orders),
            "orders": orders
        })

    except Exception as error:
        print("Admin Orders Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to load orders."
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# ADMIN UPDATE ORDER STATUS
# ======================================

@admin_bp.route("/orders/<int:order_id>/status", methods=["PUT"])
def admin_update_order_status(order_id):

    if not session.get("admin_id"):
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    new_status = data.get("order_status", "").strip().title()

    allowed_statuses = [
        "Pending",
        "Processing",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "message": "Invalid order status."
        }), 400

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE orders
            SET order_status = %s
            WHERE order_id = %s
        """, (new_status, order_id))

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT order_id FROM orders WHERE order_id = %s",
                (order_id,)
            )

            if not cursor.fetchone():
                return jsonify({
                    "success": False,
                    "message": "Order not found."
                }), 404

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Order status updated successfully.",
            "order_id": order_id,
            "order_status": new_status
        })

    except Exception as error:
        connection.rollback()
        print("Update Order Status Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to update order status."
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# ADMIN VIEW ALL CUSTOMERS
# ======================================

@admin_bp.route("/customers", methods=["GET"])
def admin_get_customers():

    if not session.get("admin_id"):
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                u.user_id,
                u.full_name,
                u.email,
                u.created_at,
                COUNT(o.order_id) AS total_orders,
                COALESCE(SUM(o.total_amount), 0) AS total_spent
            FROM users u
            LEFT JOIN orders o ON u.user_id = o.user_id
            GROUP BY
                u.user_id,
                u.full_name,
                u.email,
                u.created_at
            ORDER BY u.created_at DESC
        """)

        customers = cursor.fetchall()

        for customer in customers:

            if customer["created_at"]:
                customer["created_at"] = customer["created_at"].strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

            customer["total_spent"] = float(
                customer["total_spent"]
            )

        return jsonify({
            "success": True,
            "total_customers": len(customers),
            "customers": customers
        })

    except Exception as error:
        print("Admin Customers Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to load customers."
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# ADMIN VIEW ALL PRODUCTS
# ======================================

@admin_bp.route("/products", methods=["GET"])
def admin_get_products():

    if not session.get("admin_id"):
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    connection = get_db_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                p.product_id,
                p.product_name,
                p.brand,
                p.price,
                p.image_url,
                p.product_url,
                c.category_name
            FROM products p
            LEFT JOIN categories c
                ON p.category_id = c.category_id
            ORDER BY p.product_id ASC
        """)

        products = cursor.fetchall()

        for product in products:
            product["price"] = float(product["price"])

        return jsonify({
            "success": True,
            "total_products": len(products),
            "products": products
        })

    except Exception as error:
        print("Admin Products Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to load products."
        }), 500

    finally:
        if cursor:
            cursor.close()

        connection.close()
