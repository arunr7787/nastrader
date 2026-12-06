import os

from flask import Flask, jsonify, render_template

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    # 5000 is taken by AirPlay on macOS, so default to 5050
    # Bind all interfaces so LAN + Tailscale (http://bots:5050) work
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", 5050)),
        debug=False,
    )
