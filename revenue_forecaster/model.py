import time, os, re, csv, sys, uuid, joblib
from datetime import date
from collections import defaultdict
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

# Import project-specific utilities
from .cslib import fetch_ts, engineer_features
from .logger import update_predict_log, update_train_log

# Global model variables
MODEL_DIR = "models"
MODEL_VERSION = 0.1
MODEL_VERSION_NOTE = "supervised learning model for time-series"
PERF_DRIFT_PATH = os.path.join("monitoring", "performance-drift.csv")

def _model_train(df, tag, test=False):
    time_start = time.time()

    X, y, dates = engineer_features(df)

    if test:
        n_samples = int(np.round(0.3 * X.shape[0]))
        subset_indices = np.random.choice(np.arange(X.shape[0]), n_samples, replace=False).astype(int)
        mask = np.in1d(np.arange(y.size), subset_indices)
        y = y[mask]
        X = X[mask]
        dates = dates[mask]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, shuffle=True, random_state=42)

    param_grid_rf = {
        'rf__criterion': ['squared_error', 'absolute_error'],
        'rf__n_estimators': [10, 15, 20, 25]
    }

    pipe_rf = Pipeline(steps=[
        ('scaler', StandardScaler()),
        ('rf', RandomForestRegressor())
    ])

    grid = GridSearchCV(pipe_rf, param_grid=param_grid_rf, cv=5, n_jobs=-1)
    grid.fit(X_train, y_train)
    y_pred = grid.predict(X_test)
    eval_rmse = round(np.sqrt(mean_squared_error(y_test, y_pred)))

    grid.fit(X, y)

    model_name = re.sub(r"\\.", "_", str(MODEL_VERSION))
    model_file = f"{'test' if test else 'sl'}-{tag}-{model_name}.joblib"
    saved_model = os.path.join(MODEL_DIR, model_file)

    print(f"... saving {'test ' if test else ''}model: {saved_model}")
    joblib.dump(grid, saved_model)

    secs = time.time() - time_start
    m, s = divmod(secs, 60)
    h, m = divmod(m, 60)
    runtime = f"{int(h):03}:{int(m):02}:{int(s):02}"

    update_train_log(tag, (str(dates[0]), str(dates[-1])), {'rmse': eval_rmse}, runtime,
                     MODEL_VERSION, MODEL_VERSION_NOTE, test=test)

def model_train(data_dir, test=False):
    if not os.path.isdir(MODEL_DIR):
        os.mkdir(MODEL_DIR)

    if test:
        print("... test flag on")
        print("...... subsetting data")
        print("...... subsetting countries")

    ts_data = fetch_ts(data_dir)

    for country, df in ts_data.items():
        if test and country not in ['all', 'united_kingdom']:
            continue
        _model_train(df, country, test=test)

def model_load(prefix='sl'):
    time_start = time.time()

    if not os.path.isdir(MODEL_DIR):
        raise Exception(f"Model directory '{MODEL_DIR}' cannot be found")

    models = [f for f in os.listdir(MODEL_DIR) if f.startswith(prefix)]

    if len(models) == 0:
        raise Exception(f"Models with prefix '{prefix}' not found. Did you train them?")

    all_models = {}
    for model in models:
        tag = re.split("-", model)[1]
        all_models[tag] = joblib.load(os.path.join(MODEL_DIR, model))

    runtime = round(time.time() - time_start, 2)
    print(f"... models loaded in {runtime}s")
    return all_models

def model_predict(country, year, month, day, all_models=None, test=False):
    time_start = time.time()

    if not all_models:
        prefix = 'test' if test else 'sl'
        all_models = model_load(prefix=prefix)

    if country not in all_models:
        raise Exception(f"Model for country '{country}' not found.")

    query_date = f"{year}-{str(month).zfill(2)}-{str(day).zfill(2)}"
    query_date = pd.to_datetime(query_date)

    DATA_DIR = os.path.join(os.path.dirname(__file__), 'data', 'cs-train')
    ts_data = fetch_ts(DATA_DIR)
    df = ts_data[country]

    if not isinstance(df.index, pd.DatetimeIndex):
        if 'invoice_date' in df.columns:
            df['invoice_date'] = pd.to_datetime(df['invoice_date'])
            df.set_index('invoice_date', inplace=True)
        else:
            raise Exception(f"Missing 'invoice_date' column and no DatetimeIndex set.")

    df = df[df.index <= query_date]
    if df.empty:
        raise Exception(f"No data available for {country} up to {query_date}")

    X, _, _ = engineer_features(df)
    X_query = X.iloc[[-1]]

    model = all_models[country]
    y_pred = model.predict(X_query)[0]

    y_proba = None
    if hasattr(model, "predict_proba") and getattr(model, "probability", False):
        y_proba = model.predict_proba(X_query)

    runtime = time.time() - time_start
    runtime = time.strftime("%H:%M:%S", time.gmtime(runtime))

    update_predict_log(y_pred, y_proba, query_date, runtime, MODEL_VERSION, test=test)

    # --- Performance Drift Logging ---
    os.makedirs(os.path.dirname(PERF_DRIFT_PATH), exist_ok=True)
    is_new = not os.path.exists(PERF_DRIFT_PATH) or os.stat(PERF_DRIFT_PATH).st_size == 0

    with open(PERF_DRIFT_PATH, 'a', newline='') as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(['date', 'country', 'model_version', 'predicted', 'actual', 'error'])
        actual = None
        error = None
        writer.writerow([date.today(), country, MODEL_VERSION, round(y_pred, 2), actual, error])

    return {'y_pred': y_pred, 'y_proba': y_proba}

if __name__ == "__main__":
    print("TRAINING MODELS")
    data_dir = os.path.join("..", "data", "cs-train")
    model_train(data_dir, test=False)

    print("LOADING MODELS")
    all_models = model_load(prefix='sl')
    print("... models loaded: ", ", ".join(all_models.keys()))

    print("RUNNING PREDICTION")
    country = 'all'
    year = '2018'
    month = '01'
    day = '05'
    result = model_predict(country, year, month, day, all_models=all_models, test=False)
    print(result)
