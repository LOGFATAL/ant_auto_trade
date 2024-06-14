import os
import enum
import time
import pandas as pd

from common import logger
from config import MixSigConfig
import common.defines as df

from bn import Client
from account import User
from trader import Filter
from trader import Trader
from indicator import IndCalc

from .kline import Kline


class AntAutoTrade:
    
    def __init__(self) -> None:
        self.symbol: str = ''
        self.cur_price: float = 0.0
        
        self.user: User = None
        self.filter: Filter = None
        self.client: Client = None
        self.trader: Trader = None
        self.status: df.app_status = df.app_status.stop
        
        self.klines: dict[str, Kline] = {}
        self.ind_calcs: list[IndCalc] = []
        
        
    def Init(self) -> None:
        self.symbol = os.getenv('SYMBOL')
        self.status = df.app_status.waiting
        
        # trader
        self.trader = Trader()
        
        # user
        api_key: str = os.getenv('API_KEY')
        api_secret: str = os.getenv('API_SECRET')
        self.user = User(api_key, api_secret)
        
        # client
        kwargs: dict = {}
        if os.getenv("TEST_MODE"): kwargs["base_url"] = os.getenv("TEST_URL")
        self.client = Client(api_key, api_secret, **kwargs)
        
        # klines
        itvs = MixSigConfig().itv.split(',')
        for itv in itvs:
            self.klines[itv] = Kline(itv)
        
        # ind_calcs
        mix_sig_cfg: dict[int, MixSigConfig.MixSigClass] = MixSigConfig().GetItemDict()
        for cfg in mix_sig_cfg.values():
            self.ind_calcs.append(IndCalc(cfg.lv, cfg.ind_cls))

        self.ind_calcs = self.ind_calcs[::-1]
        
        
    def ChangePositionSide(self) -> None:
        side = self.client.GetPostionSide()
        if side == -1:
            logger.error('Get position side error')
            exit(0)
            
        if side == 0: return
        
        res = self.client.ChangePostionSide()
        if not res:
            logger.error('Change position side error')
            exit(0)


    def FetchData(self) -> None:
        # fetch exchange info
        self.FetchExchangeInfo()
        
        # fetch klines
        self.FetchKlines()
            
        # fetch user data
        res_data = self.client.GetUserData()
        self.user.SetData(res_data)
        
    
    def FetchExchangeInfo(self) -> None:
        res = self.client.GetExchangeInfo()
        if res is None or 'symbols' not in res:
            logger.error('Get exchange info error')
            exit(0)
            
        for info in res['symbols']:
            if info['symbol'] != self.symbol:
                continue
            
            self.filter = Filter(info['filters'])
            break
            
        if self.filter is None:
            logger.error(f'Cant find {self.symbol} in filter info')
            exit(0)


    def FetchKlines(self) -> None:
        for kline in self.klines.values():
            args = kline.GetArgs()
            res_list = self.client.GetKlines(self.symbol, **args)
            kline.AddKlines(res_list)
            
        self.cur_price = self.klines[0].GetPrice()


    def ProfitCheck(self) -> None:
        if self.status == df.app_status.stop:
            return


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
        else:
            return
        
        self.status = df.app_status.trading
        self.trader.Activate(lv, sig, self.cur_price)
        
        
    def Trading(self) -> None:
        if self.trader is None:
            logger.error('Trader is None')
            return
        
        res = {}
        for order in self.trader.GetActionOrders():
            if order.status == df.order_status.INIT:
                res = self.client.NewOrder(order)
            elif order.status == df.order_status.NEW:
                res = self.client.QueryOrder(order)
            elif order.status == df.order_status.MODIFY:
                res = self.client.ModifyOrder(order)

            self.status = self.trader.ConfirmOrder(res)
        
        
    def Statement(self) -> None:
        res = self.client.CancelAllOrders(self.symbol)
        logger.info(res)
        
        self.trader = None
        self.status = df.app_status.waiting


    def Run(self) -> None:
        while True:
            # fetch klines
            self.FetchKlines()
            
            if self.status == df.app_status.error:
                # error
                pass
            elif self.status == df.app_status.waiting:
                # signal calculating
                self.SigCalc()
            elif self.status == df.app_status.trading:
                # trading
                self.Trading()
            elif self.status == df.app_status.statement:
                # statement
                self.Statement()
            
            
            time.sleep(1)