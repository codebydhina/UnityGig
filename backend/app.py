from flask import Flask, jsonify
from flask_cors import CORS

from config import Config

# Authentication and bcrypt
from routes.auth_routes import auth_bp, bcrypt

# Existing UnityGig blueprints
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

    # Load configuration
    app.config.from_object(Config)

    # Configure CORS for deployed frontend and API
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": Config.CORS_ORIGINS
            }
        },
        methods=[
            "GET",
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
            "OPTIONS"
        ],
        allow_headers=[
            "Content-Type",
            "Authorization"
        ],
        max_age=600,
        supports_credentials=False
    )

    # Initialize bcrypt
    bcrypt.init_app(app)

    # Register all existing blueprints
    blueprints = [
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
        admin_bp
    ]

    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    # API health check
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "platform": "UnityGig API"
        }), 200

    # 404 handler
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Endpoint not found."
        }), 404

    # 500 handler
    @app.errorhandler(500)
    def server_error(error):
        response = {
            "error": "Internal server error."
        }

        if Config.DEBUG:
            response["details"] = str(error)

        return jsonify(response), 500

    return app

# Export Flask application for Vercel
app = create_app()

# Local development
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=Config.PORT,
        debug=Config.DEBUG
    )