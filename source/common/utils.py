import os
import time


def GetTimeStr(time_stamp: int = None) -> str:
    if time_stamp is None:
        time_stamp = int(time.time())
        
    time_stamp = int(time_stamp)
    time_stamp = time.localtime(time_stamp)
    return time.strftime("%Y/%m/%d %H:%M:%S", time_stamp)


def GetTimeStrZh(time_stamp: int = None) -> str:
    if time_stamp is None:
        time_stamp = int(time.time())
    
    time_stamp = int(time_stamp)
    time_stamp = time.localtime(time_stamp)
    return time.strftime("%Y年%m月%d日 %H:%M:%S", time_stamp)


def GetTimeStrPure(time_stamp: int = None) -> str:
    if time_stamp is None:
        time_stamp = int(time.time())
        
    time_stamp = int(time_stamp)
    time_stamp = time.localtime(time_stamp)
    return time.strftime("%Y%m%d%H%M%S", time_stamp)


def ConvertTime(vals: int) -> str:
    # 计算小时、分钟、秒
    h, vals = divmod(vals, 3600)
    m, vals = divmod(vals, 60)
    s, vals = divmod(vals, 1)
    # 构建可读的时间格式
    if h > 0:
        return f"{int(h)}小时{int(m)}分{int(s)}秒"
    elif m > 0:
        return f"{int(m)}分{int(s)}秒"
    elif s > 0:
        return f"{int(s)}秒"


def GetRootPath() -> str:
    cur_path = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.dirname(cur_path)
    return os.path.dirname(app_path)


def WriteRecord(record: dict) -> None:
    df = pd.DataFrame(record, index=[0])
    if not os.path.exists(self.detail_file):
        df.to_csv(self.detail_file, index=False)
    else:
        df.to_csv(self.detail_file, mode='a', index=False, header=False)


def GetConfigPath(name: str) -> str:
    root_path = GetRootPath()
    return f'{root_path}/configs/tables/{name}'
