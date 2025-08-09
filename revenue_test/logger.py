import os
import datetime
import pandas as pd

def update_train_log(tag, dates, metrics, runtime, model_version, model_version_note, test=False):
    """
    Logs training run details.

    Args:
        tag (str): Country or dataset tag.
        dates (tuple): Start and end date of training data.
        metrics (dict): Dictionary of evaluation metrics.
        runtime (str): Total training runtime.
        model_version (float): Model version number.
        model_version_note (str): Description or changelog.
        test (bool): If True, write to test log file.
    """
    log_file = "logs/test-train-log.csv" if test else "logs/train-log.csv"
    os.makedirs("logs", exist_ok=True)

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    log_entry = {
        "timestamp": now,
        "tag": tag,
        "date_range": f"{dates[0]} to {dates[1]}",
        "metrics": str(metrics),
        "runtime": runtime,
        "model_version": model_version,
        "model_version_note": model_version_note
    }

    df = pd.DataFrame([log_entry])
    if not os.path.exists(log_file):
        df.to_csv(log_file, index=False)
    else:
        df.to_csv(log_file, mode='a', header=False, index=False)

def update_predict_log(y_pred, y_proba, query, runtime_duration, model_version, test=False):
    log_file = "logs/test-predict-log.csv" if test else "logs/predict-log.csv"
    os.makedirs("logs", exist_ok=True)

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = {
        "timestamp": now,
        "y_pred": str(y_pred),
        "y_proba": str(y_proba),
        "query": str(query),
        "runtime_duration": runtime_duration,
        "model_version": model_version
    }

    df = pd.DataFrame([log_entry])
    if not os.path.exists(log_file):
        df.to_csv(log_file, index=False)
    else:
        df.to_csv(log_file, mode='a', header=False, index=False)
