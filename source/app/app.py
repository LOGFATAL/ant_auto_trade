import os
import time
import pandas as pd
from datetime import datetime, timedelta

from common import logger
from config import MixSigConfig
import common.defines as df
import common.utils as utils

from bn import Client
from account import User
from trader import Filter
from trader import Trader
from pushplat import PlatDingTalk
from indicator import IndCalc

from .kline import Kline


class AntAutoTrade:
    
    def __init__(self) -> None:
        self.symbol: str = ''
        self.leverage: int = 1
        self.cur_price: float = 0.0
        self.loop_delay: float = 0.0
        self.tarde_suspend: int = 0
        # record
        self.record_file: str = ''
        self.record_counts: int = 0
        # launch
        self.launch_delay: int = 0
        self.launch_time: int = int(time.time())
        # suspend
        self.sus_stime: datetime = None
        self.sus_etime: datetime = None
                
        self.user: User = None
        self.client: Client = None
        self.trader: Trader = None
        self.pushplat: PlatDingTalk = None
        self.status: df.app_status = df.app_status.stop
        
        self.klines: dict[str, Kline] = {}
        self.ind_calcs: list[IndCalc] = []
        
        
    def Init(self) -> None:
        self.symbol = os.getenv('SYMBOL')
        self.leverage = int(os.getenv('LEVERAGE', 1))
        self.loop_delay = float(os.getenv('LOOP_DELAY', 0.5))
        self.launch_delay = int(os.getenv('LAUNCH_DELAY', 60))
        self.tarde_suspend = int(os.getenv('TRADE_SUSPEND', 0))
        
        self.record_file = f'{utils.GetRootPath()}/record/{self.symbol}.csv'
        self.record_counts = len(pd.read_csv(self.record_file)) if os.path.exists(self.record_file) else 0
        
        kwargs = {}
        kwargs["timeout"] = 5
        api_key, api_secret, dt_secret, dt_webhook = '', '', '', ''
        if int(os.getenv("TEST_MODE")): 
            kwargs["base_url"] = os.getenv("TEST_URL")
            api_key = os.getenv('TEST_API_KEY')
            api_secret = os.getenv('TEST_API_SECRET')
            
            dt_secret = os.getenv('TEST_DT_SECRET')
            dt_webhook = os.getenv('TEST_DT_WEBHOOK')
        else:
            api_key = os.getenv('API_KEY')
            api_secret = os.getenv('API_SECRET')
            
            dt_secret = os.getenv('DT_SECRET')
            dt_webhook = os.getenv('DT_WEBHOOK')
        
        # user & client
        self.user = User(api_key, api_secret)
        self.client = Client(api_key, api_secret, **kwargs)
        
        # dingtalk
        self.pushplat = PlatDingTalk(dt_secret, dt_webhook)
        
        # trader
        self.trader = Trader(self.symbol)
        
        # error handler
        from bn import ErrorHandler
        ErrorHandler(self)
        
        # klines
        itvs = MixSigConfig().itv.split(',')
        for itv in itvs:
            self.klines[itv] = Kline(itv)
        
        # ind_calcs
        mix_sig_cfg: dict[int, MixSigConfig.MixSigClass] = MixSigConfig().GetItemDict()
        for cfg in mix_sig_cfg.values():
            self.ind_calcs.append(IndCalc(cfg.lv, cfg.ind_cls))

        self.ind_calcs = self.ind_calcs[::-1]
        logger.info(f'Init {self.symbol} done...')
        
        self.status = df.app_status.prepare
        
    
    def Setup(self) -> None:
        def SetLeverage() -> None:
            nonlocal self
            leverage = self.client.ChangeLeverage(self.symbol, self.leverage)
            if leverage is None or leverage != self.leverage:
                logger.error('Set leverage error')
                exit(0)
        
        def SetPositionSide() -> None:
            nonlocal self
            side = self.client.GetPostionSide()
            if side is None or side == -1:
                logger.error('Get position side error')
                exit(0)
            if side == 0: return
            
            res = self.client.ChangePostionSide()
            if res is None:
                logger.error('Set position side error')
                exit(0)

        SetPositionSide()
        SetLeverage()
        logger.info(f'Setup {self.symbol} done...')
        

    def FetchData(self) -> None:
        # fetch klines
        self.FetchKlines()
        # fetch user data
        self.FetchUserData()
        # fetch exchange info
        self.FetchExchangeInfo()
        logger.info(f'Fetch {self.symbol} data done...')
        
    
    def FetchExchangeInfo(self) -> None:
        res = self.client.GetExchangeInfo()
        if res is None or 'symbols' not in res:
            logger.error('Get exchange info error')
            exit(0)

        filters = []
        for info in res['symbols']:
            if info['symbol'] != self.symbol:
                continue
            filters = info['filters']
            break
            
        if len(filters) == 0:
            logger.error(f'Cant find {self.symbol} in filter info')
            exit(0)
            
        Filter(filters)


    def FetchKlines(self) -> None:
        for kline in self.klines.values():
            args = kline.GetArgs()
            res_list = self.client.GetKlines(self.symbol, kline.itv, **args)
            if res_list is None:
                logger.error(f'Get {kline.itv} klines error: {args}')
                continue
            
            kline.AddKlines(res_list)
            
        self.cur_price = list(self.klines.values())[0].GetPrice()
        
    
    def FetchUserData(self) -> None:
        res = self.client.GetUserData()
        if res is None:
            logger.error('Get user data error')
            exit(0)
        self.user.SetData(res)
        
        
    def Prepare(self) -> None:
        time_now = int(time.time())
        if time_now - self.launch_time < self.launch_delay:
            return
        
        self.status = df.app_status.sigcalc
        self.Suspend()


    def Suspend(self) -> None:
        if not self.tarde_suspend:
            return
        
        now = datetime.now()
        
        # Monday is 0, Sunday is 6
        current_day = now.weekday()
        if self.sus_stime is None or self.sus_etime is None:
            now_1200 = datetime.combine(now, datetime.min.time())
            self.sus_stime = now_1200 + timedelta(days=(6 - current_day), hours=8, minutes=30)
            self.sus_etime = self.sus_stime + timedelta(days=1)

        # 在时间内
        if self.sus_stime <= now <= self.sus_etime:
            if self.status == df.app_status.suspend:
                return
            
            self.status = df.app_status.suspend
            self.loop_delay = self.launch_delay
            
            from .daemon import dae_col
            status = '暂停'
            msg: dict = {
                dae_col.app_name.value  : os.getenv('APP_NAME', 'no_name'),
                dae_col.status.value    : status,
                dae_col.loop_delay.value: f'修正为 {self.loop_delay} 秒',
                dae_col.reason.value    : '周日8:30 ~ 周一8:30 不开单',
            }
            self.pushplat.PushDaemonMessage(status, msg)
        else:
            if self.status != df.app_status.suspend:
                return
            
            self.sus_stime = None
            self.sus_etime = None
            self.status = df.app_status.sigcalc
            self.loop_delay = float(os.getenv('LOOP_DELAY', 0.5))
            for kline in self.klines.values():
                kline.Reset()
                
            from .daemon import dae_col
            status = '恢复'
            msg: dict = {
                dae_col.app_name.value  : os.getenv('APP_NAME', 'no_name'),
                dae_col.status.value    : status,
                dae_col.loop_delay.value: f'修正为 {self.loop_delay} 秒',
                dae_col.reason.value    : '不开单状态结束',
            }
            self.pushplat.PushDaemonMessage(status, msg)


    def SigCalc(self) -> None:
        if self.status == df.app_status.trading:
            return
        
        df_list: list[pd.DataFrame] = []
        for kline in self.klines.values():
            df_list.append(kline.GetKlines())
        
        lv, sig = 0, 0
        for calc in self.ind_calcs:
            lv, sig = calc.Calc(df_list)
            if not lv and not sig:
                break
        
        if not lv or not sig: return
        
        self.Suspend()
        if self.status == df.app_status.suspend:
            return
        
        temp_cfg = MixSigConfig().GetItemInfo(lv)
        while temp_cfg is None and lv > 0:
            logger.error(f'Get config error: {lv}')
            lv -= 1
            temp_cfg = MixSigConfig().GetItemInfo(lv)
        if temp_cfg is None:
            return
        
        self.status = df.app_status.trading
        self.trader.Activate(lv, sig, self.user.balance, self.leverage, self.cur_price)
        
        
    def Trading(self) -> None:
        if self.trader is None:
            logger.error('Trader is None')
            return
        
        res = {}
        for order in self.trader.GetActionOrders():
            if order.status == df.order_status.INIT:
                opt = 'New'
                res = self.client.NewOrder(order)
            elif order.status == df.order_status.NEW or \
                 order.status == df.order_status.EXPIRED or \
                 order.status == df.order_status.PARTIALLY_FILLED:
                opt = 'Query'
                res = self.client.QueryOrder(order)
            elif order.status == df.order_status.CANCEL:
                opt = 'Cancel & New'
                res = self.client.CancelOrder(order)
                if res is None or not res:
                    logger.error(f'Cancel order error: {order.idx}')
                    continue
                
                time.sleep(1)
                res = self.client.NewOrder(order)

            cmp_status = order.status
            if res is None:
                logger.error(f'Trading error: {order.GetSimple()}')
                continue
            
            self.status = self.trader.ConfirmOrder(res)
            # if cmp_status != order.status:
            logger.info(f'Trading {opt}: \t{order.GetSimple()}')
                
            if self.status == df.app_status.error or self.status == df.app_status.statement:
                break
            
            if order.status == df.order_status.FILLED:
                self.pushplat.PushPositionMessage(self.trader, order)
            
            # 临时提醒 确认完毕后可删除
            if order.status == df.order_status.EXPIRED:
                status = '过期'
                msg: dict = {
                    "类型"  : "订单状态为过期 平仓数量修正中",
                    "说明"  : "如果此提醒出现后紧接着出现平仓提醒 则证实成功",
                    "备注"  : "为验证想法加的临时提醒 验证后可删除",
                    "时间"  : utils.GetTimeStrZh()
                }
                self.pushplat.PushDaemonMessage(status, msg)

            # 如果补仓持续确认到没有完全成交 则跳出循环 加速止盈单修改
            if order.cls == df.order_class.POS and \
               opt != 'New' and order.status != df.order_status.FILLED:
                break
        
        self.trader.InsuranceCheck()
        
        
    def Statement(self) -> None:
        res = self.client.CancelAllOrders(self.symbol)
        if res is None:
            logger.error('Cancel all orders error')
            return
        
        res = self.RecordResult()
        self.FetchUserData()
        self.trader.Deactivate()
        
        self.status = df.app_status.sigcalc
        if res: return
        if MixSigConfig().lose_delay == 0: return
        
        self.status = df.app_status.prepare
        self.launch_time = int(time.time())
        self.launch_delay = MixSigConfig().lose_delay * 60
        
    
    def RecordResult(self) -> bool:
        res = self.client.GetTradesResult(self.symbol, self.trader.time * 1000)
        if res is None:
            logger.error('Get trades result error')
            return False
        
        tax, profit = 0.0, 0.0
        for info in res:
            tax += float(info['commission'])
            profit += float(info['realizedPnl'])

        self.WriteResult(profit, tax)
        self.pushplat.PushSettlementMessage(self.trader, profit - tax)
        return profit > 0


    def WriteResult(self, profit: float, tax: float) -> None:
        self.record_counts += 1

        from common.defines import record_col as rec
        close_order, close_type = self.trader.GetStopInfo()
        record = {
            rec.lv.value 		    : self.trader.lv,                                       # '信号等级'
            rec.side.value 		    : '多' if self.trader.sig == 1 else '空',               # '多空类型'
            rec.res.value 		    : '赢' if profit > 0 else '输',                         # '输赢结果'
            rec.profit.value 	    : f'{profit:.4f}',                                      # '盈亏收益'
            rec.balance.value 	    : f'{self.user.balance + profit:.6f}',                  # '持有本金'
            rec.tax.value 		    : f'{tax:.4f}',                                         # '手续费用'
            rec.add_counts.value    : f'{self.trader.GetFilledOrderCounts() - 1}',          # '补仓次数'
            rec.cost_time.value 	: self.trader.GetOrderTime(),                           # '持仓时间'
            rec.open_price.value    : f'{self.trader.GetFirstOrder().GetAvgPrice():.4f}',   # '开仓价格'
            rec.stop_price.value    : f'{close_order.GetAvgPrice():.4f}',                   # '平仓价格'
            rec.open_time.value 	: utils.GetTimeStr(self.trader.time),                   # '开仓时间'
            rec.stop_time.value 	: utils.GetTimeStr(),                                   # '平仓时间'
            rec.stop_type.value 	: close_type,                                           # '平仓类型'
            rec.leverage.value 	    : f'{self.leverage}',                                   # '杠杆倍率'
        }
        df = pd.DataFrame(record, index=[0])
        if not os.path.exists(self.record_file):
            df.to_csv(self.record_file, index=False)
        else:
            df.to_csv(self.record_file, mode='a', index=False, header=False)
            

    def Run(self) -> None:
        logger.info('Ant Automate Trading System Starting...')
        self.pushplat.PushStartMessage(self)
        
        while True:
            if self.status != df.app_status.suspend:
                # fetch klines
                self.FetchKlines()
            
            if self.status == df.app_status.error:
                # error
                pass
            elif self.status == df.app_status.prepare:
                # prepare to launch
                self.Prepare()
            elif self.status == df.app_status.suspend:
                # tarde suspend
                self.Suspend()
            elif self.status == df.app_status.sigcalc:
                # signal calculating
                self.SigCalc()
            elif self.status == df.app_status.trading:
                # trading
                self.Trading()
            elif self.status == df.app_status.statement:
                # statement
                self.Statement()
            
            time.sleep(self.loop_delay)