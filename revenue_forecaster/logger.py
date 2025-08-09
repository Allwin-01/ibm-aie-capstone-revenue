#!/usr/bin/env python
"""
module with functions to enable logging
"""

import time,os,re,csv,sys,uuid,joblib
from datetime import date

# This path logic ensures the 'logs' folder is created inside 'revenue_forecaster'
log_dir = os.path.join(os.path.dirname(__file__), "logs")
if not os.path.exists(log_dir):
    os.mkdir(log_dir)

def update_train_log(tag, date_range, eval_test, runtime, model_version, model_version_note, test=False):
    """
    update train log file with new, more descriptive parameters.
    """
    today = date.today()
    if test:
        logfile = os.path.join(log_dir,"train-test.log")
    else:
        logfile = os.path.join(log_dir,"train-{}-{}.log".format(today.year, today.month))

    header = ['unique_id','timestamp','tag','date_range','eval_test','model_version',
              'model_version_note','runtime']
    write_header = False
    if not os.path.exists(logfile):
        write_header = True
    with open(logfile,'a', newline='') as csvfile:
        writer = csv.writer(csvfile, delimiter=',')
        if write_header:
            writer.writerow(header)
        to_write = map(str,[uuid.uuid4(), time.time(), tag, date_range, eval_test,
                            model_version, model_version_note, runtime])
        writer.writerow(to_write)
        
def update_predict_log(y_pred,y_proba,query,runtime,model_version,test=False):
    """
    update predict log file
    """
    today = date.today()
    if test:
        logfile = os.path.join(log_dir,"predict-test.log")
    else:
        logfile = os.path.join(log_dir,"predict-{}-{}.log".format(today.year, today.month))

    header = ['unique_id','timestamp','y_pred','y_proba','query','model_version','runtime']
    write_header = False
    if not os.path.exists(logfile):
        write_header = True
    with open(logfile,'a', newline='') as csvfile:
        writer = csv.writer(csvfile, delimiter=',')
        if write_header:
            writer.writerow(header)
        to_write = map(str,[uuid.uuid4(),time.time(),y_pred,y_proba,query,
                            model_version,runtime])
        writer.writerow(to_write)

if __name__ == "__main__":
    """
    basic test procedure for logger.py
    """
    
    # THIS IS THE FIX: The circular import is removed.
    # We define dummy variables here because this test block is not part of the main application.
    DUMMY_MODEL_VERSION = "0.0.0"
    DUMMY_MODEL_VERSION_NOTE = "test logger"
    
    ## train logger
    update_train_log("test_tag", str((100,10)),"{'rmse':0.5}","00:00:01",
                     DUMMY_MODEL_VERSION, DUMMY_MODEL_VERSION_NOTE, test=True)
    ## predict logger
    update_predict_log("[0]","[0.6,0.4]","['united_states', 24, 'aavail_basic', 8]",
                       "00:00:01", DUMMY_MODEL_VERSION, test=True)

    print("Logger test functions executed successfully.")