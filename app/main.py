import os
from flask import Flask, jsonify

app = Flask(__name__)

ENV = os.getenv("APP_ENV", "dev")


@app.route("/")
def index():
    return jsonify({
        "status": "ok",
        "environment": ENV,
        "message": f"Running in {ENV.upper()} environment"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy", "environment": ENV})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
