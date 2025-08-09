import os
from flask import Flask, request, jsonify
# CORRECTED IMPORT
from revenue_test.model import model_load, model_predict, model_train

app = Flask(__name__)

# Load models on startup, but don't crash if they don't exist
try:
    all_models = model_load(prefix='sl')
except Exception as e:
    print(f"WARNING: Could not load initial models: {e}. Use /train endpoint to create them.")
    all_models = None

@app.route('/predict', methods=['POST'])
def predict():
    if not all_models:
        return jsonify({"error": "Models are not loaded. Please call the /train endpoint first."}), 500
    json_data = request.get_json()
    country = json_data['country']
    year = json_data['year']
    month = json_data['month']
    day = json_data['day']
    prediction = model_predict(country, year, month, day, all_models)
    return jsonify(prediction)

@app.route('/train', methods=['POST'])
def train():
    # THIS IS THE FIX: Tell Python to modify the global 'all_models' variable
    global all_models
    
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'cs-train')
    model_train(data_dir, test=False)
    
    # This will now update the global variable that /predict uses
    all_models = model_load(prefix='sl') 
    
    return jsonify({"status": "Training complete", "models_reloaded": True})