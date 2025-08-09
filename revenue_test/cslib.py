import pandas as pd
import numpy as np
import os, re, json, shutil

def fetch_data(data_dir):
    """
    Load and concatenate JSON data from all files in the provided directory.
    """
    files = [f for f in os.listdir(data_dir) if f.endswith('.json')]
    df_list = []
    if not files:
        print(f"WARNING: No JSON files found in '{data_dir}'. Please check your data directory.")
    for f in files:
        with open(os.path.join(data_dir, f), "r") as file:
            data = json.load(file)
            df = pd.json_normalize(data)
            df["invoice_date"] = pd.to_datetime(
                df[["year", "month", "day"]].astype(str).agg("-".join, axis=1)
            )
            df_list.append(df)
    return pd.concat(df_list, ignore_index=True)

def convert_to_ts(df, country=None):
    """
    Extracts time series data, saves it, and returns the grouped DataFrame.
    """
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    df["revenue"] = df["price"] * df["times_viewed"]

    if country:
        # Robust cleaning for consistency
        country_clean = re.sub(r"\s+", "_", country.lower())
        df["country"] = df["country"].str.strip().str.lower().str.replace(r"\s+", "_", regex=True)
        df_country = df[df["country"] == country_clean].copy()

    else:
        country_clean = "all"
        df_country = df.copy()

    # Gracefully handle empty dataframes for countries with no data
    if df_country.empty:
        print(f"WARNING: No data found for country '{country}'. Skipping time series generation.")
        return pd.DataFrame(columns=['invoice_date', 'revenue'])
    
    df_grouped = df_country.groupby("invoice_date").agg({"revenue": "sum"}).reset_index()
    
    ts_data_dir = os.path.join("data", "ts-data")
    file_name = os.path.join(ts_data_dir, f"ts-{country_clean}.csv")
    df_grouped.to_csv(file_name, index=False)
    return df_grouped

def engineer_features(df, country=None, n_lags=3, target="revenue"):
    """
    Create lag features from time series data for supervised learning.
    This version is robust to short input DataFrames.
    """
    X_cols = [f"{target}_lag{l}" for l in range(1, n_lags + 1)]
    final_cols = ["date", "country", "y"] + X_cols
    
    date_col = 'invoice_date'
    if date_col not in df.columns:
        date_col = 'date'
        if date_col not in df.columns:
            raise KeyError(f"DataFrame must contain a 'date' or 'invoice_date' column.")

    df = df.sort_values(date_col).reset_index(drop=True)
    all_data = []

    for i in range(n_lags, df.shape[0]):
        row_data = {
            'date': df[date_col].iloc[i],
            'country': country,
            'y': df[target].iloc[i]
        }
        for j in range(1, n_lags + 1):
            row_data[f"{target}_lag{j}"] = df[target].iloc[i-j]
        all_data.append(row_data)

    if not all_data:
        df_lagged = pd.DataFrame(columns=final_cols)
    else:
        df_lagged = pd.DataFrame(all_data)

    df_lagged = df_lagged[final_cols]

    processed_dir = os.path.join("data", "processed")
    os.makedirs(processed_dir, exist_ok=True)
    file_name = os.path.join(processed_dir, f"train-{country}.csv")
    df_lagged.to_csv(file_name, index=False)

    return df_lagged, df_lagged['y'], df_lagged['date']

def fetch_ts(data_dir, clean=False):
    """
    Read raw transaction JSONs, convert to time series CSVs for all countries.
    """
    ts_data_dir = os.path.join("data", "ts-data")
    if clean and os.path.exists(ts_data_dir):
        shutil.rmtree(ts_data_dir)
    os.makedirs(ts_data_dir, exist_ok=True)

    df = fetch_data(data_dir)
    
    # CRITICAL FIX: The country names must be consistently cleaned at the start
    df['country'] = df['country'].str.lower().str.replace(r'\s+', '_', regex=True)

    convert_to_ts(df.copy(), country="all")
    print("✅ Processing 'all' countries data...")

    top_countries = df["country"].value_counts().head(5).index.tolist()

    if 'united_kingdom' not in top_countries:
        top_countries.append('united_kingdom')

    for country in top_countries:
        print(f"✅ Processing data for country: '{country}'")
        convert_to_ts(df.copy(), country=country)

def fetch_all_ts(ts_data_dir, country=None):
    """
    Loads all available time series CSVs from `ts-data` folder.
    """
    if not os.path.exists(ts_data_dir):
        raise FileNotFoundError(f"Time series data directory not found: {ts_data_dir}")
        
    all_months = {}
    ts_files = os.listdir(ts_data_dir)

    if country:
        country_clean = re.sub(r"\s+", "_", country.lower())
        file_name = f"ts-{country_clean}.csv"
        if file_name not in ts_files:
            raise Exception(f"Country '{country}' not found in {ts_data_dir}")
        ts_files = [file_name]

    for cf in ts_files:
        if cf.endswith('.csv'):
            cname = cf.replace('ts-', '').replace('.csv', '')
            df = pd.read_csv(os.path.join(ts_data_dir, cf))
            all_months[cname] = df

    return all_months

if __name__ == "__main__":
    data_dir = os.path.join("..", "data", "cs-train")
    fetch_ts(data_dir, clean=True)
    print(f"✅ Time series data prepared in data/ts-data")