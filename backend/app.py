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

    CORS(app, resources={r"/api/*": {"origins": "*"}})
    bcrypt.init_app(app)

    for bp in (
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
    ):
        app.register_blueprint(bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "platform": "UnityGig API"}), 200

    @app.errorhandler(404)
    def not_found(_e):
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error.", "details": str(e) if Config.DEBUG else None}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=Config.PORT, debug=Config.DEBUG)
