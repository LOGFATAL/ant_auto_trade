import os
import time
import enum
import redis
import pandas as pd
from datetime import datetime

client = redis.Redis(host='localhost', port=6379)
cur_time = int(time.time())
old_time = int(client.get('report')) if client.keys('report') else 0

cur_date = datetime.fromtimestamp(cur_time)
old_date = datetime.fromtimestamp(old_time)

if old_date.date() == cur_date.date():
    return False