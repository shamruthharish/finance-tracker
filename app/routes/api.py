
import time

from flask import Blueprint, jsonify

api_bp = Blueprint("api", __name__)

# Record application startup time
START_TIME = time.time()


@api_bp.route("/api/health", methods=["GET"])
def health_check():
    """
    Check Finance Tracker API health.
    ---
    tags:
      - Health
    responses:
      200:
        description: Application is healthy
        schema:
          type: object
          properties:
            status:
              type: string
              example: healthy
            uptime_seconds:
              type: integer
              example: 120
    """

    uptime = int(time.time() - START_TIME)

    return jsonify({
        "status": "healthy",
        "uptime_seconds": uptime
    }), 200
