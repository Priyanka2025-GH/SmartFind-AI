
import os
from flask import Flask, render_template, session, redirect, url_for
from dotenv import load_dotenv

from routes.product_routes import product_bp
from routes.ai_routes import ai_bp
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.order_routes import order_bp

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")


# Register Blueprints
app.register_blueprint(product_bp, url_prefix="/api")
app.register_blueprint(ai_bp, url_prefix="/api/ai")
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(admin_bp, url_prefix="/api/admin")
app.register_blueprint(order_bp, url_prefix="/api/orders")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/auth")
def auth_page():
    return render_template("auth.html")


@app.route("/admin/login")
def admin_login_page():
    return render_template("admin.html")


@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_id"):
        return redirect(url_for("admin_login_page"))

    return render_template("admin_dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)
