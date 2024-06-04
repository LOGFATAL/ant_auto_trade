import os
import time
import pandas as pd

from common import logger

from order import Order
from account import User
from exchange import Client
from indicator import IndCalc
from config import MixSigConfig
from common.defines import ekline, estate

from .kline import Kline


class AntAutoTrade:
    
    def __init__(self) -> None:
        self.symbol: str = ''
        
        self.user: User = None
        self.client: Client = None
        self.status: estate = estate.stop
        self.klines: dict[str, Kline] = {}
        self.orders: dict[int, Order] = {}
        self.ind_calcs: list[IndCalc] = []
        
        self.trade_handler: Order = None
        
    def Init(self) -> None:
        self.symbol = os.getenv('SYMBOL')
        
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
        
        # ind_calcs & orders
        mix_sig_cfg: dict[int, MixSigConfig.MixSigClass] = MixSigConfig().GetItemDict()
        for cfg in mix_sig_cfg.values():
            self.ind_calcs.append(IndCalc(cfg.lv, cfg.ind_cls))
            self.orders[cfg.lv] = Order(cfg.lv, cfg.sid, cfg.profit)
            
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
        # fetch klines
        self.FetchKlines()
            
        # fetch user data
        res_data = self.client.GetUserData()
        self.user.SetData(res_data)
        
    def FetchKlines(self) -> None:
        for kline in self.klines.values():
            args = kline.GetArgs()
            res_list = self.client.GetKlines(self.symbol, **args)
            kline.AddKlines(res_list)
            
    def Trade(self, lv: int, sig: int, row: pd.Series) -> None:
        if not lv or not sig: return
        if lv not in self.orders.keys(): return
        
        self.status = estate.trading
        
        self.trade_handler = self.orders[lv]
        self.trade_handler.Open(sig, row[ekline.close.name])
        
    def ProfitCheck(self) -> None:
        if self.status == estate.stop:
            return
            
    def SigCalc(self) -> None:
        if self.status == estate.trading:
            return
        
        df_list: list[pd.DataFrame] = []
        for kline in self.klines.values():
            df_list.append(kline.GetKlines())
        
        lv, sig = 0, 0
        for calc in self.ind_calcs:
            lv, sig = calc.Calc(df_list)
            if not lv or not sig: continue
            break
        
        self.Trade(lv, sig, df_list[0].iloc[-1].copy())
    
    def Run(self) -> None:
        while True:
            # fetch klines
            self.FetchKlines()
            
            # signal calculating
            self.SigCalc()
            
            # trading
            self.Trade()
            
            
            time.sleep(1)