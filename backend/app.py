import sys
from pathlib import Path

from flask import Flask, send_file
from flask_cors import CORS

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.config import Config
from backend.routes import api

project_root = Path(__file__).resolve().parent.parent
frontend_dir = project_root / "frontend"

app = Flask(__name__, static_folder=str(frontend_dir), static_url_path="/")
app.config.from_object(Config)

CORS(app, resources={r"/api/*": {"origins": "*"}})

app.register_blueprint(api, url_prefix="/api")


@app.route("/")
def home():
    return send_file(frontend_dir / "index.html")


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)