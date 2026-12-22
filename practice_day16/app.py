"""Day 16: Runnable Flask starter app with hello route and GET/POST JSON endpoints."""

from __future__ import annotations

from flask import Flask, Response, jsonify, request

app = Flask(__name__)

ITEMS: list[dict[str, object]] = [
    {"id": 1, "name": "Notebook", "price": 45.0},
    {"id": 2, "name": "Pen", "price": 15.0},
]
_next_id = 3


@app.route("/", methods=["GET"])
def hello() -> tuple[Response, int]:
    return jsonify({"message": "Hello from Day 16 Flask Starter!"}), 200


@app.route("/api/items", methods=["GET"])
def list_items() -> tuple[Response, int]:
    return jsonify({"status": "success", "data": ITEMS}), 200


@app.route("/api/items/<int:item_id>", methods=["GET"])
def get_item(item_id: int) -> tuple[Response, int]:
    item = next((i for i in ITEMS if i["id"] == item_id), None)
    if item is None:
        return jsonify({"status": "error", "message": "Item not found"}), 404
    return jsonify({"status": "success", "data": item}), 200


@app.route("/api/items", methods=["POST"])
def create_item() -> tuple[Response, int]:
    global _next_id
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data.get("name") or "price" not in data:
        return (
            jsonify({"status": "error", "message": "name and price are required"}),
            400,
        )
    new_item = {"id": _next_id, "name": str(data["name"]), "price": float(data["price"])}
    ITEMS.append(new_item)
    _next_id += 1
    return jsonify({"status": "success", "data": new_item}), 201


if __name__ == "__main__":
    app.run(debug=True)
