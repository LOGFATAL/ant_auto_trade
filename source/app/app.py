import os
import enum
import time
import pandas as pd

from common import logger

from bn import Client
from account import User
from strategy import Strategy
from indicator import IndCalc
from config import MixSigConfig
from common.defines import ekline

from .kline import Kline
from .trader import Trader


@enum.unique
class State(enum.Enum):
    stop    = enum.auto()
    waiting = enum.auto()
    trading = enum.auto()


class AntAutoTrade:
    
    def __init__(self) -> None:
        self.symbol: str = ''
        self.cur_price: float = 0.0
        
        self.user: User = None
        self.client: Client = None
        self.trader: Trader = None
        self.status: State = State.stop
        self.klines: dict[str, Kline] = {}
        self.ind_calcs: list[IndCalc] = []
        
        
    def Init(self) -> None:
        self.symbol = os.getenv('SYMBOL')
        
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
            
        self.cur_price = self.klines[0].GetPrice()


    def ProfitCheck(self) -> None:
        if self.status == State.stop:
            return


    def SigCalc(self) -> None:
        if self.status == State.trading:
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
        
        self.status = State.trading
        self.trader.Activate(lv, sig, self.cur_price)
        
        
    def Trade(self) -> None:
        req = self.trader.GetOpenPosReq()        
        self.client.NewOrder(self.symbol, req.side, req.type, req.args)
        
        
    def ConfirmTrade(self) -> None:
        


    def Run(self) -> None:
        self.status = State.waiting
        
        while True:
            # fetch klines
            self.FetchKlines()
            if self.status == State.waiting:
                # signal calculating
                self.SigCalc()
            elif self.status == State.trading:
                # trading
                self.
                pass
            
            time.sleep(1)