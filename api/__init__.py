from flask import Flask, request, jsonify

app = Flask(__name__)

__init__.py (variable: app)
  hisai_gateway.py (variable: handler)

@app.get("/")
def read_root():
  return jsonify({
      "system": "HISAI",
      "cadence": "Invent it and it will come.",
      "status": "Gateway online. Send POST to /api/command.",
  })


@app.route("/api/command", methods=["POST"])
def handle_command():
  data = request.get_json(silent=True) or {}
  prompt = data.get("prompt", "")

  return (
      jsonify({
          "status": "Command received",
          "posture_stance": "ACTIVE",
          "reply": f'Received: "{prompt}" — logged into active stream',
          "echo": data,
      }),
      200,
  )


@app.errorhandler(404)
def not_found(e):
  return jsonify({"status": "Error", "error": "Route not found (404)"}), 404


@app.errorhandler(405)
def method_not_allowed(e):
  return jsonify({"status": "Error", "error": "Method not allowed (405)"}), 405


@app.errorhandler(500)
def server_error(e):
  return jsonify({"status": "Error", "error": str(e)}), 500
  
