import time, os, re, joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from revenue_test.cslib import fetch_all_ts, engineer_features
from revenue_test.logger import update_predict_log, update_train_log

MODEL_DIR = "models"
MODEL_VERSION = 0.1
MODEL_VERSION_NOTE = "supervised learning model for time-series"

def _model_train(df, tag, test=False):
    time_start = time.time()
    X_all, y, dates = engineer_features(df)

    # If engineer_features returns no data, we cannot proceed.
    if X_all.empty:
        print(f"WARNING: No features generated for tag '{tag}'. Skipping training.")
        return

    X = X_all[[col for col in X_all.columns if 'lag' in col]]

    # THIS IS THE CRITICAL FIX: Ensure at least 2 samples for train_test_split.
    if test and not X.empty:
        # Ensure we take at least two samples to avoid ValueError in train_test_split.
        n_samples = max(2, int(np.round(0.3 * X.shape[0])))
        if n_samples < X.shape[0]:
            subset_indices = np.random.choice(np.arange(X.shape[0]), n_samples, replace=False).astype(int)
            mask = np.isin(np.arange(y.size), subset_indices)
            y = y.iloc[mask]
            X = X.iloc[mask]
            dates = dates.iloc[mask]

    # Another critical fix: If after all subsetting we have no data, we cannot train.
    if X.empty or X.shape[0] < 2:
        print(f"WARNING: After subsetting, not enough data remains for tag '{tag}'. Skipping training.")
        return
        
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, shuffle=True, random_state=42)
    
    param_grid_rf = {'rf__criterion': ['squared_error', 'absolute_error'],'rf__n_estimators': [10, 15, 20, 25]}
    pipe_rf = Pipeline([('scaler', StandardScaler()),('rf', RandomForestRegressor())])
    grid = GridSearchCV(pipe_rf, param_grid=param_grid_rf, cv=5, n_jobs=-1)
    grid.fit(X_train, y_train)
    y_pred = grid.predict(X_test)
    eval_rmse = round(np.sqrt(mean_squared_error(y_test, y_pred)))
    grid.fit(X, y)
    model_name = re.sub(r"\.", "_", str(MODEL_VERSION))
    filename = f"test-{tag}-{model_name}.joblib" if test else f"sl-{tag}-{model_name}.joblib"
    saved_model = os.path.join(MODEL_DIR, filename)
    print(f"... saving {'test ' if test else ''}version of model: {saved_model}")
    joblib.dump(grid, saved_model)
    runtime = time.strftime("%H:%M:%S", time.gmtime(time.time() - time_start))
    update_train_log(tag, (str(dates.iloc[0]), str(dates.iloc[-1])), {'rmse': eval_rmse}, runtime, MODEL_VERSION, MODEL_VERSION_NOTE, test=test)

def model_train(data_dir, test=False):
    if not os.path.isdir(MODEL_DIR): os.mkdir(MODEL_DIR)
    if test: print("... test flag on")
    
    ts_data_dir = os.path.join("data", "ts-data")
    if not os.path.exists(ts_data_dir):
        print("... Pre-processed data not found, running initial data preparation...")
        from revenue_test.cslib import fetch_ts
        fetch_ts(data_dir, clean=True)
        
    ts_data = fetch_all_ts(ts_data_dir)
    
    for country, df in ts_data.items():
        if test and country not in ['all', 'united_kingdom']: continue
        _model_train(df, country, test=test)

def model_load(prefix='sl'):
    if not os.path.isdir(MODEL_DIR): raise Exception(f"Model directory '{MODEL_DIR}' not found")
    models = [f for f in os.listdir(MODEL_DIR) if re.search(prefix, f)]
    if not models: raise Exception(f"No models found with prefix '{prefix}'")
    all_models = {}
    for model_file in models:
        try:
            key = model_file.split('-')[1]
            all_models[key] = joblib.load(os.path.join(MODEL_DIR, model_file))
        except IndexError:
            # FIX: Skip files that don't have the correct naming convention
            print(f"WARNING: Skipping file '{model_file}' due to incorrect naming format.")
            continue
    return all_models

def model_predict(country, year, month, day, all_models=None, test=False):
    time_start = time.time()
    if not all_models:
        prefix = 'test' if test else 'sl'
        all_models = model_load(prefix=prefix)
    if country not in all_models: raise Exception(f"Model for country '{country}' not found.")
    query_date = pd.to_datetime(f"{year}-{str(month).zfill(2)}-{str(day).zfill(2)}")
    
    ts_data_dir = os.path.join("data", "ts-data")
    ts_data = fetch_all_ts(ts_data_dir, country=country)
    df = ts_data[country]
    
    if not isinstance(df.index, pd.DatetimeIndex):
        if 'invoice_date' in df.columns:
            df['invoice_date'] = pd.to_datetime(df['invoice_date'], errors='coerce')
            df.set_index('invoice_date', inplace=True)
        else: raise Exception("DataFrame missing 'invoice_date' column or DatetimeIndex.")
        
    df = df[df.index <= query_date]
    if df.empty: raise Exception(f"No data available for {country} up to {query_date}")
    df.reset_index(inplace=True)
    
    X_all, _, _ = engineer_features(df)
    
    # THE FIX: Also select ONLY the numeric 'lag' columns for prediction
    X_query_all = X_all.iloc[[-1]]
    X_query = X_query_all[[col for col in X_query_all.columns if 'lag' in col]]
    
    model = all_models[country]
    y_pred = model.predict(X_query)[0]
    y_proba = None
    if hasattr(model, "predict_proba"): y_proba = model.predict_proba(X_query)
    runtime = time.strftime("%H:%M:%S", time.gmtime(time.time() - time_start))
    update_predict_log(y_pred, y_proba, query_date, runtime, MODEL_VERSION, test=test)
    return {"y_pred": y_pred, "y_proba": y_proba}

if __name__ == '__main__':
    data_dir = os.path.join("..", "data", "cs-train")
    from revenue_test.cslib import fetch_ts
    fetch_ts(data_dir, clean=True)
    
    model_train(data_dir, test=True)
    all_models = model_load(prefix='test')
    result = model_predict('all', '2018', '01', '05', all_models=all_models, test=True)
    print(result)