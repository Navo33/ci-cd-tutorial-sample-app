from flask import json, jsonify
from app import app
from app import db
from app.models import Menu
from sqlalchemy import text
import os
from datetime import datetime, timezone

@app.route('/')
def home():
	return jsonify({ "status": "ok" })

@app.route('/menu')
def menu():
    today = Menu.query.first()
    if today:
        body = { "today_special": today.name }
        status = 200
    else:
        body = { "error": "Sorry, the service is not available today." }
        status = 404
    return jsonify(body), status

@app.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({
            "status": "ok",
            "version": os.environ.get("APP_VERSION", "dev"),
            "database": "connected",
            "environment": os.environ.get("FLASK_ENV", "development"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }), 200
    except Exception as exc:
        return jsonify({
            "status": "error",
            "database": str(exc),
        }), 503