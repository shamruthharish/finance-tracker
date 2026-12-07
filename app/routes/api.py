
import time

from flask import Blueprint, jsonify
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db

api_bp = Blueprint("api", __name__)

# Record application startup time
START_TIME = time.time()


@api_bp.route("/api/health", methods=["GET"])
def health_check():
    """
    Check Finance Tracker application and database health.
    ---
    tags:
      - Health
    responses:
      200:
        description: Application and database are healthy
      503:
        description: Database is unavailable
    """

    uptime = int(time.time() - START_TIME)

    try:
        db.session.execute(text("SELECT 1"))
        db.session.remove()

        return jsonify({
            "status": "healthy",
            "database": "connected",
            "uptime_seconds": uptime
        }), 200

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "status": "unhealthy",
            "database": "disconnected",
            "uptime_seconds": uptime
        }), 503
