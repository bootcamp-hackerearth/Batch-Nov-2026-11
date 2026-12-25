from flask import Flask, jsonify, request

app = Flask(__name__)

@app.get("/")
def hello():
    return jsonify(message="Hello from the Sprint 2 guided Flask API"), 200

@app.get("/api/echo")
def echo_get():
    return jsonify(method="GET", hint="POST a JSON object to /api/echo"), 200

@app.post("/api/echo")
def echo_post():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error={"message": "Request body must be a JSON object"}), 400
    return jsonify(received=payload), 201