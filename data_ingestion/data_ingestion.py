# data_ingestion.py
import pandas as pd
import glob
import json
import re

def load_and_aggregate_data(data_path: str, country: str = 'all') -> pd.DataFrame:
    """
    Reads all JSON files from a directory, handles common errors,
    automates ingestion, and aggregates data by day.

    Args:
        data_path (str): Path to the directory containing JSON files.
        country (str): Specific country to filter for, or 'all'.

    Returns:
        pd.DataFrame: A DataFrame with daily aggregated revenue.
    """
    all_files = glob.glob(f"{data_path}/*.json")
    all_records = []

    for filename in all_files:
        with open(filename, 'r') as f:
            try:
                data = json.load(f)
                for record in data:
                    standardized_record = {}
                    # HINT: Handle non-uniformly named features
                    for key, value in record.items():
                        if 'country' in key.lower():
                            standardized_record['country'] = value
                        elif 'invoice' in key.lower():
                            standardized_record['invoice'] = value
                        elif 'total' in key.lower() or 'price' in key.lower():
                            standardized_record['total_price'] = value
                        elif 'date' in key.lower() or 'time' in key.lower():
                            standardized_record['date'] = value
                    all_records.append(standardized_record)
            except json.JSONDecodeError:
                print(f"Warning: Could not parse {filename}. Skipping.")
    
    if not all_records:
        raise Exception("No data loaded. Check the data path and file contents.")

    df = pd.DataFrame(all_records)
    
    # --- Data Cleaning ---
    df.dropna(subset=['date', 'total_price', 'country'], inplace=True)
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['total_price'] = pd.to_numeric(df['total_price'], errors='coerce')
    
    # HINT: Clean invoice IDs
    if 'invoice' in df.columns:
        df['invoice'] = df['invoice'].astype(str).str.extract(r'(\d+)').astype(float)

    df.dropna(inplace=True)

    if country != 'all':
        df = df[df['country'] == country].copy()
        if df.empty:
            raise Exception(f"No data found for country: {country}")
    
    # HINT: Aggregate by day for time-series modeling
    df.set_index('date', inplace=True)
    daily_revenue = df.resample('D')['total_price'].sum().reset_index()
    daily_revenue.rename(columns={'date': 'report_date', 'total_price': 'revenue'}, inplace=True)
    
    return daily_revenue