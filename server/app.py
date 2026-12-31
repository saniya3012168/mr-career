"""Flask application entry point for Mr.Career 2.0 + Consulting Agency."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from config import Config
from db import init_sqlite_schema
from middleware.rate_limit import limiter
from routes.admin import admin_bp
from routes.advanced import advanced_bp
from routes.appointments import appointments_bp
from routes.auth import auth_bp
from routes.career import career_bp
from routes.coding import coding_bp
from routes.consultants import consultants_bp
from routes.interview import interview_bp
from routes.profile import profile_bp
from routes.quiz import quiz_bp
from routes.wallet import wallet_bp
from routes.ats import ats_bp

def create_app() -> Flask:
    dist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "client", "dist"))
    app = Flask(__name__, static_folder=dist_dir if os.path.exists(dist_dir) else None, static_url_path="")
    app.config["MAX_CONTENT_LENGTH"] = Config.MAX_UPLOAD_BYTES

    CORS(app, resources={r"/api/*": {"origins": Config.FRONTEND_ORIGIN}})
    limiter.init_app(app)

    if Config.DB_MODE == "local_sqlite":
        init_sqlite_schema()

    # Register blueprints
    for bp in [
        auth_bp, profile_bp, career_bp, quiz_bp, coding_bp, interview_bp,
        advanced_bp, consultants_bp, appointments_bp, wallet_bp, admin_bp,ats_bp,
    ]:
        app.register_blueprint(bp)

    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "app": "Mr.Career 2.0 + Consulting Agency",
            "db_mode": Config.DB_MODE,
            "supabase_connected": Config.SUPABASE_READY,
            "llm_mode": "openai" if Config.OPENAI_API_KEY else ("gemini" if Config.GEMINI_API_KEY else "smart_fallback"),
            "judge0_enabled": Config.JUDGE0_ENABLED,
            "razorpay_enabled": bool(Config.RAZORPAY_KEY_ID),
        })

    @app.errorhandler(413)
    def too_large(_e):
        return jsonify({"error": "File is too large. Maximum allowed size is 5 MB."}), 413

    @app.errorhandler(429)
    def rate_limited(_e):
        return jsonify({"error": "Too many requests. Please slow down and try again shortly."}), 429

    @app.errorhandler(404)
    def not_found(_e):
        # Serve React SPA for frontend routes if dist exists
        if app.static_folder and os.path.exists(os.path.join(app.static_folder, "index.html")):
            return send_from_directory(app.static_folder, "index.html")
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "An unexpected server error occurred.", "detail": str(e) if Config.ENV == "development" else ""}), 500

    return app


app = create_app()

if __name__ == "__main__":
    print(f"Starting Mr.Career 2.0 API on port {Config.PORT} | DB Mode: {Config.DB_MODE}")
    app.run(host="0.0.0.0", port=Config.PORT, debug=False)
