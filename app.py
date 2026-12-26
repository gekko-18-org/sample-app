from flask import Flask, request, jsonify

app = Flask(__name__)

def greet(name):
    """Return a greeting message for the given name."""
    return f"Hello, {name}!"

@app.route("/greet", methods=["GET"])
def greet_endpoint():
    """HTTP endpoint that accepts a name parameter and returns a greeting."""
    name = request.args.get("name", "World")
    greeting = greet(name)
    return jsonify({"message": greeting})

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
