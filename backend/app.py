
from flask import Flask, jsonify
from flask_cors import CORS

from config import Config

# Import bcrypt and authentication blueprint
from routes.auth_routes import auth_bp, bcrypt

# Import all existing blueprints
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

    # Enable CORS for API routes
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": Config.CORS_ORIGINS
            }
        }
    )

    # Initialize bcrypt
    bcrypt.init_app(app)

    # Register all blueprints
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
        admin_bp,
    ]

    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    # Backend health check
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "platform": "UnityGig API"
        }), 200

    # Handle 404 errors
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Endpoint not found."
        }), 404

    # Handle 500 errors
    @app.errorhandler(500)
    def server_error(error):
        response = {
            "error": "Internal server error."
        }

        if Config.DEBUG:
            response["details"] = str(error)

        return jsonify(response), 500

    return app


# Vercel needs the exported Flask application
app = create_app()


# Local development
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=Config.PORT,
        debug=Config.DEBUG
    )
