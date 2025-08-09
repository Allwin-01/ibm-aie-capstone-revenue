import os
import sys
import pandas as pd
from flask import Flask, request, jsonify, render_template

# --- Define Project Root ---
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# --- Flask App Initialization ---
app = Flask(__name__,
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))

# --- Add Project Root to Python Path ---
sys.path.append(BASE_DIR)

# --- Import Model & Utilities ---
try:
    from .model import model_load, model_predict, model_train
    print("✅ Successfully imported model functions from 'revenue_forecaster'")
except ImportError as e:
    print(f"❌ FATAL: Error importing model code: {e}")
    sys.exit(1)

# --- Load Models on Startup ---
try:
    print("🔄 Loading initial models with prefix 'test'...")
    all_models = model_load(prefix='test')
    print("✅ Models loaded:", list(all_models.keys()))
except Exception as e:
    print(f"⚠️ WARNING: Could not load models at startup: {e}")
    all_models = None

# ------------------- ROUTES -------------------

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/train', methods=['POST'])
def train():
    data_dir = os.path.join(BASE_DIR, 'revenue_forecaster', 'data', 'cs-train')
    try:
        print("🚀 Training started...")
        model_train(data_dir, test=False)
        global all_models
        all_models = model_load(prefix='sl')
        print("✅ Training completed and models reloaded.")
        return jsonify({"status": "Training complete", "models_reloaded": True}), 200
    except Exception as e:
        print(f"❌ Training error: {e}")
        return jsonify({"error": "Training failed", "details": str(e)}), 500


@app.route('/predict', methods=['POST'])
def predict():
    if not all_models:
        return jsonify({"error": "Models not loaded. Please train them first."}), 500

    json_data = request.get_json()
    required_keys = ['country', 'year', 'month', 'day']
    if not json_data or not all(k in json_data for k in required_keys):
        return jsonify({"error": f"Missing keys. Required: {required_keys}"}), 400

    country = json_data['country'].strip().lower()
    country_key = country.replace(" ", "_") # Correctly standardize country name
    year, month, day = json_data['year'], json_data['month'], json_data['day']

    try:
        # Use the standardized 'country_key' here
        result = model_predict(country_key, year, month, day, all_models=all_models)
        return jsonify(result), 200
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        return jsonify({"error": "Prediction failed", "details": str(e)}), 500


@app.route('/logs', methods=['GET'])
def get_logs():
    log_file_name = request.args.get('file')
    if not log_file_name:
        return "Please specify a log file with ?file=<filename>", 400

    log_file_path = os.path.join(BASE_DIR, 'revenue_forecaster', 'logs', log_file_name)
    try:
        with open(log_file_path, 'r') as f:
            return f.read(), 200, {'Content-Type': 'text/plain; charset=utf-8'}
    except FileNotFoundError:
        return f"Error: Log file '{log_file_name}' not found.", 404


@app.route('/learning-curve')
def learning_curve():
    try:
        img_path = os.path.join(BASE_DIR, 'static', 'images', 'learning_curve.png')
        if not os.path.exists(img_path):
            return "Learning curve not generated yet. Please train the model.", 404
        return render_template('learning_curve.html', img_path='images/learning_curve.png')
    except Exception as e:
        return f"Error loading learning curve: {e}", 500


@app.route('/performance-drift-data')
def performance_drift_data():
    try:
        drift_file = os.path.join(BASE_DIR, 'monitoring', 'performance-drift.csv')
        if not os.path.exists(drift_file):
            return jsonify({"error": "Drift data not found."}), 404
        df = pd.read_csv(drift_file)
        return jsonify({
            "date": df["date"].tolist(),
            "r2_score": df["r2_score"].tolist()
        })
    except Exception as e:
        return jsonify({"error": "Could not load drift data", "details": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)