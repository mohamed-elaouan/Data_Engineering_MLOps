# ! dependencies import
import os
import warnings
import pickle
import numpy as np
import pandas as pd
from flask import (
    Flask,
    Response,
    render_template,
    request,
    jsonify,
    render_template_string,
)
from sklearn.preprocessing import StandardScaler
from prometheus_client import start_http_server, Counter, Gauge, generate_latest
from alibi_detect.cd import KSDrift

from src.logger import get_logger
from src.feature_store import RedisFeatureStore

logger = get_logger(__name__)

app = Flask(__name__, template_folder="templates")
# * for monitoring part => these metrics represent custom metrics that we want to track in our application.
prediction_count = Counter("prediction_count", "Number of prediction count")
drift_count = Counter("drift_count", "Number of times data drift is detected")

MODEL_PATH = "artifacts/models/random_forest_model.pkl"
with open(MODEL_PATH, "rb") as model_file:
    model = pickle.load(model_file)

FEATURE_NAMES = [
    "Age",
    "Fare",
    "Pclass",
    "Sex",
    "Embarked",
    "Familysize",
    "Isalone",
    "HasCabin",
    "Title",
    "Pclass_Fare",
    "Age_Fare",
]

feature_store = RedisFeatureStore()
scaler = StandardScaler()


def fit_scaler_on_ref_data():
    entity_ids = feature_store.get_all_entity_ids()
    all_features = feature_store.get_batch_features(entity_ids)
    all_features_df = pd.DataFrame.from_dict(all_features, orient="index")[
        FEATURE_NAMES
    ]
    scaler.fit(all_features_df)
    return scaler.transform(all_features_df)


historical_data = fit_scaler_on_ref_data()
ksd = KSDrift(x_ref=historical_data, p_val=0.05)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.form
        features = pd.DataFrame(
            [
                [
                    float(data["Age"]),
                    float(data["Fare"]),
                    int(data["Pclass"]),
                    int(data["Sex"]),
                    int(data["Embarked"]),
                    int(data["Familysize"]),
                    int(data["Isalone"]),
                    int(data["HasCabin"]),
                    int(data["Title"]),
                    float(data["Pclass_Fare"]),
                    float(data["Age_Fare"]),
                ]
            ],
            columns=FEATURE_NAMES,
        )
        # * Data Drift Detection
        features_scaled = scaler.transform(features)
        drift = ksd.predict(features_scaled)

        print("Drift result:", drift)
        drift_response = drift.get("data", {})
        is_drift = drift_response.get("is_drift", None)

        if is_drift == 1:
            logger.info("Drift Detected....")
            drift_count.inc()

        prediction = model.predict(features)[0]
        prediction_count.inc()
        result = "Survived" if prediction == 1 else "Did Not Survive"

        return render_template(
            "index.html", prediction_text=f"The prediction is: {result}"
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return jsonify({"error": str(e)})


# * old version
@app.route("/metrics")
def metrics():
    return Response(generate_latest(), content_type="text/plain")


# * NEW Version with error handling
# METRICS_TEMPLATE = """
# <!DOCTYPE html>
# <html>
# <head>
#     <title>App Metrics</title>
#     <style>
#         body { font-family: system-ui, sans-serif; max-width: 900px; margin: 40px auto; padding: 0 20px; background: #f5f6fa; }
#         h1 { color: #2c3e50; }
#         table { width: 100%; border-collapse: collapse; background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden; }
#         th { background: #2c3e50; color: white; padding: 12px; text-align: left; }
#         td { padding: 12px; border-bottom: 1px solid #ecf0f1; font-family: monospace; font-size: 13px; }
#         tr:hover { background: #f8f9fa; }
#         .badge { display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: 600; }
#         .counter { background: #e8f5e9; color: #2e7d32; }
#         .gauge { background: #e3f2fd; color: #1565c0; }
#         pre { margin: 0; white-space: pre-wrap; word-break: break-all; }
#     </style>
# </head>
# <body>
#     <h1>📊 Application Metrics</h1>
#     <table>
#         <tr><th>Name</th><th>Type</th><th>Value / Labels</th></tr>
#         {% for metric in metrics %}
#         <tr>
#             <td><strong>{{ metric.name }}</strong></td>
#             <td><span class="badge {{ metric.type }}">{{ metric.type }}</span></td>
#             <td><pre>{{ metric.value }}</pre></td>
#         </tr>
#         {% endfor %}
#     </table>
#     <p style="margin-top: 20px; color: #7f8c8d; font-size: 12px;">
#         Raw Prometheus format available at <code>/metrics?format=raw</code>
#     </p>
# </body>
# </html>
# """


# @app.route("/metrics")
# def metrics():
#     fmt = request.args.get("format", "html")

#     if fmt == "raw":
#         return Response(
#             generate_latest(), content_type="text/plain; version=0.0.4; charset=utf-8"
#         )

#     # Parse raw text into structured data for the HTML table
#     raw = generate_latest().decode("utf-8")
#     parsed = []
#     current_type = "unknown"

#     for line in raw.strip().split("\n"):
#         if line.startswith("# TYPE"):
#             current_type = line.split()[-1]
#         elif not line.startswith("#") and line:
#             # Extract name and value
#             parts = line.split(" ", 1)
#             name = parts[0].split("{")[0]  # strip labels
#             value = parts[1] if len(parts) > 1 else ""
#             parsed.append({"name": name, "type": current_type, "value": line})

#     return render_template_string(METRICS_TEMPLATE, metrics=parsed)


import os

if __name__ == "__main__":
    start_http_server(8000)
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)
j
