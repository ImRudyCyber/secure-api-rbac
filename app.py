# app.py

from flask import Flask, request, jsonify
from users import users

app = Flask(__name__)

# Simple token storage (simulates sessions)
tokens = {}

# -------- LOGIN --------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if username not in users:
        return jsonify({"error": "Invalid username or password"}), 401

    if users[username]["password"] != password:
        return jsonify({"error": "Invalid username or password"}), 401

    token = username + "_token"
    tokens[token] = users[username]["role"]

    return jsonify({
        "message": "Login successful",
        "token": token,
        "role": users[username]["role"]
    })


# -------- AUTH CHECK --------
def check_access(request, allowed_roles):
    token = request.headers.get("Authorization")

    if token not in tokens:
        return False, "Unauthorized"

    user_role = tokens[token]

    if user_role not in allowed_roles:
        return False, "Forbidden"

    return True, user_role


# -------- ROUTES --------
@app.route("/data", methods=["GET"])
def view_data():
    allowed, result = check_access(request, ["admin", "engineer", "intern"])

    if not allowed:
        return jsonify({"error": result}), 403

    return jsonify({"data": "General internal data"})


@app.route("/deploy", methods=["POST"])
def deploy():
    allowed, result = check_access(request, ["admin", "engineer"])

    if not allowed:
        return jsonify({"error": result}), 403

    return jsonify({"message": "Deployment successful"})


@app.route("/admin", methods=["GET"])
def admin_panel():
    allowed, result = check_access(request, ["admin"])

    if not allowed:
        return jsonify({"error": result}), 403

    return jsonify({"message": "Welcome to the admin panel"})


if __name__ == "__main__":
    app.run(debug=True)
