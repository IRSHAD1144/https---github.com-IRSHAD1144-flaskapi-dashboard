from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import jwt
import datetime
import json
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

#which is used for creating and verifying JWT tokens. In a production environment, you should use a more secure and random key.
app.config["SECRET_KEY"] = "supersecretkey"
USERS_FILE = "users.json"


def load_users():
    if not os.path.exists(USERS_FILE):
        return {}

    with open(USERS_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return {}


def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    users = load_users()
    if email in users:
        return jsonify({"message": "User already exists"}), 400
    hashed_password = generate_password_hash(password)
    users[email] = {
        "password": hashed_password
    }
    save_users(users)
    return jsonify({"message": "Registration successful"})

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    users = load_users()
    if email not in users:
        return jsonify({"message": "User not found"}), 404
    if not check_password_hash(users[email]["password"], password):
        return jsonify({"message": "Wrong password"}), 401
    token = jwt.encode(
        {
            "email": email,
            "exp": datetime.datetime.utcnow() + 
            datetime.timedelta(minutes=30)
        },
        app.config["SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify({
        "token": token
    })


@app.route("/api/profile", methods=["GET"])
def profile():
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return jsonify({"message": "Token missing"}), 401

    try:
        token = auth_header.split(" ")[1]

        data = jwt.decode(
            token,
            app.config["SECRET_KEY"],
            algorithms=["HS256"]
        )

        return jsonify({
            "message": "Access granted",
            "email": data["email"]
        })

    except:
        return jsonify({"message": "Invalid token"}), 401


if __name__ == "__main__":
    app.run(debug=True)