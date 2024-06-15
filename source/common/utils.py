import os
import time
import json


def GetTimeStr(time_stamp: int = None) -> str:
    if time_stamp is None:
        time_stamp = int(time.time())
        
    time_stamp = int(time_stamp // 1000)
    time_stamp = time.localtime(time_stamp)
    return time.strftime("%Y/%m/%d %H:%M:%S", time_stamp)


def GetTimeStrZh(time_stamp: int = None) -> str:
    if time_stamp is None:
        time_stamp = int(time.time())
    
    time_stamp = int(time_stamp // 1000)
    time_stamp = time.localtime(time_stamp)
    return time.strftime("%Y年%m月%d日 %H:%M:%S", time_stamp)


def GetTimeStrPure(time_stamp: int = None) -> str:
    if time_stamp is None:
        time_stamp = int(time.time())
        
    time_stamp = int(time_stamp // 1000)
    time_stamp = time.localtime(time_stamp)
    return time.strftime("%Y%m%d%H%M%S", time_stamp)


def GetRootPath() -> str:
    cur_path = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.dirname(cur_path)
    return os.path.dirname(app_path)


def GetConfigPath(name: str) -> str:
    root_path = GetRootPath()
    return f'{root_path}/configs/tables/{name}'
