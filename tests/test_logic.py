import os
import pytest
import pandas as pd

from revenue_test.model import model_train, model_load, model_predict
from revenue_test.logger import update_train_log, update_predict_log
from revenue_test.cslib import fetch_ts, fetch_all_ts

def test_model_training_and_prediction():
    """
    Tests the full train-load-predict cycle for the model.
    """
    # This path must point to the directory with the raw JSON data.
    data_dir = os.path.join("data", "cs-train")
    fetch_ts(data_dir, clean=True)

    # This path must point to the directory where the processed CSVs are saved.
    ts_data_dir = os.path.join("data", "ts-data")
    
    # The country parameter should be the clean name, not the filename.
    ts_data = fetch_all_ts(ts_data_dir, country='united_kingdom')
    df = ts_data['united_kingdom']
    
    # This assertion is now expected to pass with the corrected cslib.py
    assert not df.empty, "No UK data available for testing"
    
    # Convert and validate dates
    df['invoice_date'] = pd.to_datetime(df['invoice_date'])
    df = df.dropna(subset=['invoice_date'])
    assert not df.empty, "No valid dates in UK data"
    
    # 1. Train a test model
    model_train(data_dir, test=True)
    
    # 2. Load the test models
    models = model_load(prefix="test")
    assert "united_kingdom" in models, "UK model not found in trained models"
    
    # 3. Make a prediction on a valid date
    valid_date = df['invoice_date'].iloc[-1]  # Use last date
    result = model_predict("united_kingdom", 
                          str(valid_date.year),
                          str(valid_date.month),
                          str(valid_date.day),
                          all_models=models,
                          test=True)
    
    assert "y_pred" in result
    assert isinstance(result['y_pred'], (int, float))

def test_log_creation():
    """
    Tests that the log files from the previous test were created in the root directory.
    """
    assert os.path.exists(os.path.join("logs", "test-train-log.csv"))
    assert os.path.exists(os.path.join("logs", "test-predict-log.csv"))