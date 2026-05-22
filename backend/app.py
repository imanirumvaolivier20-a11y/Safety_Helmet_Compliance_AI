import cv2
import base64
import time
import os
import threading
from flask import Flask, jsonify, request
from flask_socketio import SocketIO
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)
import bcrypt
from detector import HelmetDetector
from email_alert import send_alert
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app, origins="*")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "super-secret-key")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = False

jwt = JWTManager(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
detector = HelmetDetector(os.path.join(BASE_DIR, "models", "best.pt"))

# Admin credentials from .env
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@company.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

state = {
    "running": False,
    "last_alert_time": 0,
    "total_violations": 0,
    "alert_interval": int(os.getenv("ALERT_INTERVAL", 30))
}

cap = None

def stream_frames():
    global cap
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    while state["running"]:
        ret, frame = cap.read()
        if not ret:
            break

        annotated, helmet_count, no_helmet_count = detector.detect(frame)

        _, buffer = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_b64 = base64.b64encode(buffer).decode("utf-8")

        socketio.emit("frame", {
            "image": frame_b64,
            "helmet_count": helmet_count,
            "no_helmet_count": no_helmet_count,
            "total_violations": state["total_violations"]
        })

        if no_helmet_count > 0:
            state["total_violations"] += no_helmet_count
            now = time.time()
            if now - state["last_alert_time"] > state["alert_interval"]:
                state["last_alert_time"] = now
                snapshot = buffer.tobytes()
                socketio.emit("email_sent", {
                    "count": no_helmet_count,
                    "time": time.strftime("%H:%M:%S")
                })
                threading.Thread(
                    target=send_alert,
                    args=(no_helmet_count, snapshot),
                    daemon=True
                ).start()

        time.sleep(0.05)

    if cap:
        cap.release()

# ─── Auth Routes ────────────────────────────────────────────

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    if email != ADMIN_EMAIL or password != ADMIN_PASSWORD:
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_access_token(identity=email)
    return jsonify({
        "token": token,
        "email": email,
        "message": "Login successful"
    }), 200

@app.route("/verify-token", methods=["GET"])
@jwt_required()
def verify_token():
    email = get_jwt_identity()
    return jsonify({"email": email, "valid": True}), 200

# ─── Detection Routes ────────────────────────────────────────

@app.route("/start", methods=["POST"])
@jwt_required()
def start():
    if not state["running"]:
        state["running"] = True
        state["total_violations"] = 0
        threading.Thread(target=stream_frames, daemon=True).start()
    return jsonify({"status": "started"})

@app.route("/stop", methods=["POST"])
@jwt_required()
def stop():
    state["running"] = False
    return jsonify({"status": "stopped"})

@app.route("/status", methods=["GET"])
@jwt_required()
def status():
    return jsonify({
        "running": state["running"],
        "total_violations": state["total_violations"]
    })

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)