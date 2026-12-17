import os

from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from routes.auth_routes import auth_bp, bcrypt
from routes.customer_routes import customer_bp
from routes.worker_routes import worker_bp
from routes.service_routes import service_bp
from routes.booking_routes import booking_bp
from routes.pooling_routes import pooling_bp
from routes.earnings_routes import earnings_bp
from routes.review_routes import review_bp
from routes.training_routes import training_bp
from routes.notification_routes import notification_bp
from routes.admin_routes import admin_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Configure allowed frontend domains.
    frontend_origins = os.getenv(
        "FRONTEND_ORIGINS",
        "http://127.0.0.1:5500,http://localhost:5500"
    )

    allowed_origins = [
        origin.strip()
        for origin in frontend_origins.split(",")
        if origin.strip()
    ]

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": allowed_origins
            }
        }
    )

    bcrypt.init_app(app)

    # Register all existing UnityGig blueprints.
    blueprints = (
        auth_bp,
        customer_bp,
        worker_bp,
        service_bp,
        booking_bp,
        pooling_bp,
        earnings_bp,
        review_bp,
        training_bp,
        notification_bp,
        admin_bp,
    )

    for bp in blueprints:
        app.register_blueprint(bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "platform": "UnityGig API"
        }), 200

    @app.errorhandler(404)
    def not_found(_e):
        return jsonify({
            "error": "Endpoint not found."
        }), 404

    @app.errorhandler(500)
    def server_error(e):
        response = {
            "error": "Internal server error."
        }

        if Config.DEBUG:
            response["details"] = str(e)

        return jsonify(response), 500

    return app


# Vercel detects this Flask application.
app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=Config.PORT,
        debug=Config.DEBUG
    )
