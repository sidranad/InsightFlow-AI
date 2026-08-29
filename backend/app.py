from flask import Flask
from config import Config
from routes import api

app = Flask(__name__)
app.config.from_object(Config)

app.register_blueprint(api, url_prefix="/api")


@app.route("/")
def home():
    return {
        "message": "InsightFlow-AI is running!"
    }


if __name__ == "__main__":
    app.run(debug=True)