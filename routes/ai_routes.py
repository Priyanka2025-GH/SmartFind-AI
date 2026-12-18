from flask import Blueprint, jsonify, request
from services.ai_assistant import ask_ai_assistant

ai_bp = Blueprint("ai", __name__)


@ai_bp.route("/chat", methods=["POST"])
def chat_with_ai():

    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({
            "success": False,
            "message": "Please provide a message."
        }), 400

    user_message = data["message"]

    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({
            "success": False,
            "message": "Message cannot be empty."
        }), 400

    response = ask_ai_assistant(user_message)

    return jsonify({
        "success": True,
        "user_message": user_message,
        "ai_response": response
    }), 200