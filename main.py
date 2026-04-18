import os
from functools import wraps

from flask import Flask, jsonify, request, Response

AUTH_USER = os.environ.get("API_USER", "user")
AUTH_PASSWORD = os.environ.get("API_PASSWORD", "pass")

app = Flask(__name__)


def require_basic_auth(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        auth = request.authorization
        if (
            not auth
            or auth.username != AUTH_USER
            or auth.password != AUTH_PASSWORD
        ):
            return Response(
                "Unauthorized",
                401,
                {"WWW-Authenticate": 'Basic realm="API"'},
            )
        return view(*args, **kwargs)

    return wrapped


@app.get("/")
def health():
    return jsonify(
        service="api",
        auth="basic",
        chat="POST /api/chat",
        body='{"message": "<string>"}',
    )


@app.post("/api/chat")
@require_basic_auth
def chat():
    if not request.is_json:
        return jsonify(error="Use Content-Type: application/json"), 415

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="JSON body must be an object"), 400

    text = data.get("message")
    if text is None:
        return jsonify(error="Missing string field 'message'"), 400
    if not isinstance(text, str):
        return jsonify(error="Field 'message' must be a string"), 400

    return jsonify(ok=True, length=len(text))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
