import time
import enum
import pandas as pd

from common import logger
from common.defines import ekline
from .postion import Postion
import static as st


@enum.unique
class epos_type(enum.Enum):
    IP = enum.auto()
    OP = enum.auto()
    AP = enum.auto()
    SP = enum.auto()
    PP = enum.auto()

class OrderParam:
    """
    名称			 描述
    symbol			 交易对
    side			 买卖方向 SELL, BUY
    type			 订单类型 LIMIT, MARKET, STOP, TAKE_PROFIT, STOP_MARKET, TAKE_PROFIT_MARKET, TRAILING_STOP_MARKET
    quantity		 下单数量,使用closePosition不支持此参数。
    price			 委托价格
    newClientOrderId 用户自定义的订单号，不可以重复出现在挂单中。如空缺系统会自动赋值。必须满足正则规则 ^[\.A-Z\:/a-z0-9_-]{1,36}$
    stopPrice		 触发价, 仅 STOP, STOP_MARKET, TAKE_PROFIT, TAKE_PROFIT_MARKET 需要此参数
    closePosition	 true, false；触发后全部平仓，仅支持STOP_MARKET和TAKE_PROFIT_MARKET；不与quantity合用；自带只平仓效果，不与reduceOnly 合用
    """
    def __init__(self, pos: Postion) -> None:
        
        self.side: str = 

class Order:

    def __init__(self, lv: int, sid: int, profit: float) -> None:
        # base value
        self.lv: int = lv
        self.sid: int = sid
        self.profit: float = profit
        self.offset_list: list[float] = st.GetOffsetProps(sid)
        self.amount_list: list[float] = st.GetAmountProps(sid)
        if len(self.offset_list) != len(self.amount_list):
            logger.error(f'lv: {lv}, sid: {sid}, profit: {profit}, offset size not equal to amount size')
            return

        # calculating value
        self.sig: int = 0
        self.open: float = 0.0
        self.capital: float = 0.0
        self.trig_idx: int = -1
        self.open_time: int = 0
        self.detail_file: str = ''
        self.pos_list: list[Postion] = []

        for idx in range(sid):
            self.pos_list.append(Postion(idx, profit, self.offset_list[idx], self.amount_list[idx]))

    def Reset(self, detail_file: str, capital: float = 10000.0) -> None:
        self.capital = capital
        self.detail_file = detail_file
        self.Clear()

    def Clear(self) -> None:
        self.sig = 0
        self.open = 0.0
        self.trig_idx = -1
        self.open_time = 0

        for pos in self.pos_list:
            pos.Clear()

    def Open(self, sig: int, price: float) -> None:
        if self.trig_idx != -1: return

        self.sig = sig
        self.open = price
        self.open_time = time.time()
        self.trig_idx = 0

        for pos in self.pos_list:
            param = self.GetParam(pos.idx)
            pos.Reset(**param)

    def Close(self, res: int, time: int) -> None:
        pos = self.pos_list[self.trig_idx]

        bprice = pos.avg_price
        eprice = pos.win_price if res == 1 else pos.lose_price
        number = self.GetTotalNumber(self.trig_idx)

        profit = (eprice * number - bprice * number) * self.sig
        tax = sum(pos.tax for pos in self.pos_list if pos.idx <= self.trig_idx)
        self.capital += (profit - tax)

        self.Clear()

    def Trading(self, row: pd.Series) -> bool:
        low = row[ekline.low.name]
        high = row[ekline.high.name]
        ktime = row[ekline.time.name]

        wprice = high if self.sig == 1 else low
        lprice = low if self.sig == 1 else high

        # 先算止盈
        if not repeated:
            res = self.pos_list[self.trig_idx].Calc(wprice)
            if res == 1:
                self.Close(res, ktime)
                return True

        # 再算补仓/止损
        res = self.pos_list[self.trig_idx].Calc(lprice)
        if res == 0: return False

        if self.trig_idx + 1 >= len(self.pos_list):
            self.Close(res, ktime)
            return True

        self.trig_idx += 1
        return self.Trading(row, True)

    def GetParam(self, idx: int) -> dict:
        param = {
            'sig'      : self.sig,
            'open'     : self.open,
            'capital'  : self.capital,
            'next_open': self.GetNextOpen(idx),
            'tamount'  : self.GetTotalAmount(idx),
            'tnumber'  : self.GetTotalNumber(idx)
            }
        return param

    def GetNextOpen(self, idx: int) -> float:
        if idx == len(self.pos_list) - 1:
            return 0.0

        return self.open * (1 - self.offset_list[idx + 1] * self.sig)

    def GetTotalAmount(self, idx: int) -> float:
        return sum(pos.amount for pos in self.pos_list if pos.idx <= idx)

    def GetTotalNumber(self, idx: int) -> float:
        return sum(pos.number for pos in self.pos_list if pos.idx <= idx)


