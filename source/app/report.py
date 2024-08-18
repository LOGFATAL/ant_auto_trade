import os
import time
import enum
import redis
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from setproctitle import setproctitle

import common.utils as utils
from pushplat import PlatDingTalk
from common.defines import record_col as col

load_dotenv()
setproctitle(os.getenv("APP_NAME") + '.report')

@enum.unique
class rpt_col(enum.Enum):
    project             = '量化产品'
    leverage            = '杠杆倍率'
    launch_days         = '运行天数'
    profit_rate         = '总回报率'
    win_rate            = '总体胜率'
    open_times          = '总开单数'
    win_times           = '总止盈数'
    lose_times          = '总止损数'
    avg_time            = '持仓统计'


class Report:
    
    def __init__(self) -> None:
        if int(os.getenv("TEST_MODE")):
            dt_secret = os.getenv('TEST_DT_SECRET')
            dt_webhook = os.getenv('TEST_DT_WEBHOOK')
        else:
            dt_secret = 'SECbdfe5d5196ee8770425e67bec2edbe08c6b177fcbb5bcab839225e170c306d14'
            dt_webhook = 'https://oapi.dingtalk.com/robot/send?access_token=70cc65e360581cd4783774860d9a60aee21a2028dbfdade74c28362d06d91597'
        
        self.symbol = os.getenv('SYMBOL')
        self.pushplat = PlatDingTalk(dt_secret, dt_webhook)
        self.redis = redis.Redis(host='localhost', port=6379)

    
    def Run(self) -> None:
        while True:
            if self.Check():
                res = self.Analysis()
                self.pushplat.PushReportMessage(self.symbol, res)
            time.sleep(60)
        
        
    def Check(self) -> bool:
        key = 'report'
        cur_time = int(time.time())
        old_time = int(self.redis.get(key)) if self.redis.keys(key) else 0

        cur_date = datetime.fromtimestamp(cur_time)
        old_date = datetime.fromtimestamp(old_time)
        if old_date.date() == cur_date.date():
            return False
        if cur_date.hour < 8:
            return False
        
        self.redis.set(key, cur_time)
        return True
        
        
    def Analysis(self) -> dict:
        df: pd.DataFrame = pd.read_csv(f'{utils.GetRootPath()}/record/DOGEUSDT.csv')
        df[col.open_time.value] = pd.to_datetime(df[col.open_time.value])
        df[col.stop_time.value] = pd.to_datetime(df[col.stop_time.value])
        df[col.cost_time.value] = df[col.stop_time.value] - df[col.open_time.value]
        df[col.cost_time.value] = df[col.cost_time.value].dt.total_seconds()
        
        # 运行天数
        time_diff = pd.to_datetime(datetime.now()) - df.iloc[0][col.open_time.value]
        
        # 总回报
        profit_rate = df[col.profit.value].sum() / df.iloc[0][col.balance.value]
        
        # 总胜率
        total_wins = df[df[col.res.value] == '赢'].shape[0]
        total_win_rate = total_wins / df.shape[0]
        
        # 平均持仓
        avg_cost_time = df[col.cost_time.value].mean()
        
        report_dict: dict = {}
        report_dict[rpt_col.project.value]        = 'DOGEUSDT'
        report_dict[rpt_col.leverage.value]       = f'{os.getenv("LEVERAGE")}x'
        report_dict[rpt_col.launch_days.value]    = f'{time_diff.days}天(每日8点更新)'
        report_dict[rpt_col.profit_rate.value]    = f'{profit_rate * 100:.2f}%'
        report_dict[rpt_col.win_rate.value]       = f'{total_win_rate * 100:.2f}%'
        report_dict[rpt_col.open_times.value]     = f'{df.shape[0]}次'
        report_dict[rpt_col.win_times.value]      = f'{total_wins}次'
        report_dict[rpt_col.lose_times.value]     = f'{df.shape[0] - total_wins}次'
        report_dict[rpt_col.avg_time.value]       = f'平均时长({utils.ConvertTime(avg_cost_time)})'
        
        return report_dict


if __name__ == '__main__':
    app = Report()
    app.Run()