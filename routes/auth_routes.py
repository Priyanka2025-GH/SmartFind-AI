
from flask import Blueprint, request, jsonify, session

from models.user import register_user, login_user
from models.admin import login_admin

auth_bp = Blueprint("auth", __name__)


# ======================================
# USER REGISTRATION
# ======================================

@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not full_name or not email or not password:
        return jsonify({
            "success": False,
            "message": "All fields are required."
        }), 400

    if len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must be at least 8 characters."
        }), 400

    success, message = register_user(
        full_name,
        email,
        password
    )

    return jsonify({
        "success": success,
        "message": message
    }), 201 if success else 400


# ======================================
# COMMON LOGIN - ADMIN + USER
# ======================================

@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    # CHECK ADMIN LOGIN

    admin = login_admin(email, password)

    if admin:

        session.clear()
        session["admin_id"] = admin["admin_id"]

        return jsonify({
            "success": True,
            "role": "admin",
            "message": "Admin login successful.",
            "admin": admin
        })

    # CHECK CUSTOMER LOGIN

    user = login_user(email, password)

    if user:

        session.clear()
        session["user_id"] = user["user_id"]
        session["full_name"] = user["full_name"]

        return jsonify({
            "success": True,
            "role": "user",
            "message": "Login successful.",
            "user": user
        })

    return jsonify({
        "success": False,
        "message": "Invalid email or password."
    }), 401


# ======================================
# LOGOUT
# ======================================

@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logout successful."
    })


# ======================================
# CURRENT LOGGED-IN USER
# ======================================

@auth_bp.route("/me", methods=["GET"])
def current_user():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please login first."
        }), 401

    return jsonify({
        "success": True,
        "user_id": user_id,
        "full_name": session.get("full_name", "User")
    })
