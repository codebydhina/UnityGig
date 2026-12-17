from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
# Keep all your existing blueprint imports


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": Config.CORS_ORIGINS
            }
        }
    )

    bcrypt.init_app(app)

    # Keep all your existing blueprint registrations here.

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "platform": "UnityGig API"
        }), 200

    @app.errorhandler(404)
    def not_found(_e):
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(500)
    def server_error(e):
        response = {"error": "Internal server error."}

        if Config.DEBUG:
            response["details"] = str(e)

        return jsonify(response), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=Config.PORT,
        debug=Config.DEBUG
    )