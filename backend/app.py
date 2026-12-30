from flask import Flask
from backend.config import Config
from backend.routes.auth import auth_bp
from backend.routes.accounts import accounts_bp
from backend.routes.transactions import transaction_bp
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(
    __name__,
    static_folder="../frontend",
    static_url_path=""
    )
app.config.from_object(Config)

metrics = PrometheusMetrics(app)

app.register_blueprint(auth_bp)
app.register_blueprint(accounts_bp)
app.register_blueprint(transaction_bp)

@app.route("/")
def home():
    return app.send_static_file("index.html")



if __name__ == "__main__":
    app.run(debug=True)