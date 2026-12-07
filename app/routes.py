from flask import json, jsonify, request
from app import app
from app import db
from app.models import Menu
from sqlalchemy import text
import os
from datetime import datetime, timezone

@app.route('/')
def home():
	return jsonify({ "status": "ok" })

@app.route('/menu', methods=['GET', 'POST'])
def menu():
    if request.method == 'POST':
        data = request.get_json(silent=True) or {}
        name = (data.get('name') or '').strip()

        if not name:
            return jsonify({"error": "Menu item 'name' is required."}), 400
        if len(name) > 64:
            return jsonify({"error": "Menu item 'name' must be 64 characters or fewer."}), 400

        new_item = Menu(name=name)
        db.session.add(new_item)
        db.session.commit()

        return jsonify({
            "message": "Menu item added.",
            "id": new_item.id,
            "name": new_item.name
        }), 201

    today = Menu.query.first()
    if today:
        body = {"today_special": today.name}
        status = 200
    else:
        body = {"error": "Sorry, the service is not available today."}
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