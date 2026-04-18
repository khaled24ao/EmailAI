from flask import Flask, render_template, jsonify
from backend.routes.generate import generate_bp
import os


def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.register_blueprint(generate_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/api/health")
    def health():
        api_key = os.getenv("GROQ_API_KEY")
        return jsonify({
            "status": "healthy",
            "api_configured": bool(api_key)
        })

    return app