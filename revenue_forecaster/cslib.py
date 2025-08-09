#!/usr/bin/env python
"""
collection of functions for the final case study solution
"""

import os
import sys
import re
import shutil
import time
import pickle
from collections import defaultdict
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pandas.plotting import register_matplotlib_converters
register_matplotlib_converters()

COLORS = ["darkorange", "royalblue", "slategrey"]

def fetch_data(data_dir):
    """
    load all json formatted files into a dataframe
    """
    if not os.path.isdir(data_dir):
        raise Exception("specified data dir does not exist")
    if not len(os.listdir(data_dir)) > 0:
        raise Exception("specified data dir does not contain any files")

    file_list = [os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.endswith(".json")]
    correct_columns = ['country', 'customer_id', 'day', 'invoice', 'month',
                       'price', 'stream_id', 'times_viewed', 'year']

    all_months = {}
    for file_name in file_list:
        df = pd.read_json(file_name)
        all_months[os.path.basename(file_name)] = df

    for _, df in all_months.items():
        cols = set(df.columns.tolist())
        if 'StreamID' in cols:
            df.rename(columns={'StreamID': 'stream_id'}, inplace=True)
        if 'TimesViewed' in cols:
            df.rename(columns={'TimesViewed': 'times_viewed'}, inplace=True)
        if 'total_price' in cols:
            df.rename(columns={'total_price': 'price'}, inplace=True)

        if sorted(df.columns.tolist()) != correct_columns:
            raise Exception("columns name could not be matched to correct cols")

    df = pd.concat(list(all_months.values()), sort=True)
    dates = ["{}-{}-{}".format(y, str(m).zfill(2), str(d).zfill(2))
             for y, m, d in zip(df['year'], df['month'], df['day'])]
    df['invoice_date'] = pd.to_datetime(dates)
    df['invoice'] = [re.sub(r"\D+", "", i) for i in df['invoice'].values]

    df.sort_values(by='invoice_date', inplace=True)
    df.reset_index(drop=True, inplace=True)
    
    return df

def convert_to_ts(df_orig, country=None):
    """
    Convert transactional data to daily time-series
    """
    if country:
        if country not in df_orig['country'].unique():
            raise Exception("country not found")
        df = df_orig[df_orig['country'] == country]
    else:
        df = df_orig

    start_month = '{}-{}'.format(df['year'].values[0], str(df['month'].values[0]).zfill(2))
    stop_month = '{}-{}'.format(df['year'].values[-1], str(df['month'].values[-1]).zfill(2))
    df_dates = df['invoice_date']
    days = pd.date_range(start=start_month, end=stop_month)

    purchases = [np.sum(df_dates == day) for day in days]
    invoices = [df[df_dates == day]['invoice'].nunique() for day in days]
    streams = [df[df_dates == day]['stream_id'].nunique() for day in days]
    views = [df[df_dates == day]['times_viewed'].sum() for day in days]
    revenue = [df[df_dates == day]['price'].sum() for day in days]
    year_month = [day.strftime('%Y-%m') for day in days]

    df_time = pd.DataFrame({
        'date': days,
        'purchases': purchases,
        'unique_invoices': invoices,
        'unique_streams': streams,
        'total_views': views,
        'year_month': year_month,
        'revenue': revenue
    })
    return df_time

def fetch_ts(data_dir, clean=False):
    """
    Load or generate time-series data for all countries.
    """
    ts_data_dir = os.path.join(data_dir, "ts-data")
    
    if clean and os.path.exists(ts_data_dir):
        shutil.rmtree(ts_data_dir)

    if not os.path.exists(ts_data_dir):
        os.makedirs(ts_data_dir)

    if len(os.listdir(ts_data_dir)) > 0:
        print("... loading ts data from files")
        ts_data = {}
        for fname in os.listdir(ts_data_dir):
            path = os.path.join(ts_data_dir, fname)
            key = re.sub(r"\.csv", "", fname)[3:]  # remove ts-
            df = pd.read_csv(path)
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
            ts_data[key] = df
        return ts_data

    print("... processing data for loading")
    df = fetch_data(data_dir)

    pivot = df.pivot_table(index='country', values='price', aggfunc='sum')
    top_10 = pivot.sort_values('price', ascending=False).head(10).index

    dfs = {}
    dfs['all'] = convert_to_ts(df)
    for country in top_10:
        country_id = re.sub(r"\s+", "_", country.lower())
        dfs[country_id] = convert_to_ts(df, country=country)

    for key, df_ts in dfs.items():
        path = os.path.join(ts_data_dir, f"ts-{key}.csv")
        df_ts.to_csv(path, index=False)
        df_ts.set_index('date', inplace=True)
        dfs[key] = df_ts  # Update in-place to set index for future use

    return dfs

def engineer_features(df, training=True):
    """
    Generate features and targets from time-series data.
    """
    dates = pd.to_datetime(df.index.values)
    eng_features = defaultdict(list)
    previous = [7, 14, 28, 70]
    y = np.zeros(len(dates))

    for d, day in enumerate(dates):
        for num in previous:
            prev = day - pd.Timedelta(days=num)
            mask = (dates >= prev) & (dates < day)
            eng_features[f"previous_{num}"].append(df.loc[mask]['revenue'].sum())

        future = day + pd.Timedelta(days=30)
        mask = (dates >= day) & (dates < future)
        y[d] = df.loc[mask]['revenue'].sum()

        last_year_start = day - pd.Timedelta(days=365)
        last_year_end = future - pd.Timedelta(days=365)
        mask = (dates >= last_year_start) & (dates < last_year_end)
        eng_features['previous_year'].append(df.loc[mask]['revenue'].sum())

        minus_30 = day - pd.Timedelta(days=30)
        mask = (dates >= minus_30) & (dates < day)
        eng_features['recent_invoices'].append(df.loc[mask]['unique_invoices'].mean())
        eng_features['recent_views'].append(df.loc[mask]['total_views'].mean())

    X = pd.DataFrame(eng_features)
    X.fillna(0, inplace=True)
    mask = X.sum(axis=1) > 0
    X = X[mask]
    y = y[mask]
    dates = dates[mask]
    X.reset_index(drop=True, inplace=True)

    if training:
        if X.shape[0] > 30:
            X = X.iloc[:-30]
            y = y[:-30]
            dates = dates[:-30]

    return X, y, dates


if __name__ == "__main__":
    run_start = time.time()
    data_dir = os.path.join("..", "data", "cs-train")
    print("...fetching data")

    ts_all = fetch_ts(data_dir, clean=False)

    h, rem = divmod(time.time() - run_start, 3600)
    m, s = divmod(rem, 60)
    print("load time:", "%02d:%02d:%02d" % (h, m, s))

    for key, item in ts_all.items():
        print(key, item.shape)
