import time
import enum
import pandas as pd

from common import logger
from common.defines import ekline
from .position import Position
import static as st


class Strategy:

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
        self.open_price: float = 0.0
        
        self.capital: float = 0.0
        self.stop_pos: Position = None
        self.add_pos_list: list[Position] = []

        for idx in range(sid):
            self.add_pos_list.append(Position(idx, profit, self.offset_list[idx], self.amount_list[idx]))


    def GetOpenPos(self, price: float) -> Position:
        param = self.GetParam(0)
   

    def Open(self, sig: int, price: float) -> None:
        self.sig = sig
        self.open_price = price

        
        # for pos in self.pos_list:
        #     param = self.GetParam(pos.idx)
        #     pos.Reset(**param)


    def Close(self, res: int, time: int) -> None:
        pos = self.pos_list[self.trig_idx]

        bprice = pos.avg_price
        eprice = pos.win_price if res == 1 else pos.lose_price
        number = self.GetTotalQuantity(self.trig_idx)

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
            'open'     : self.open_price,
            'capital'  : self.capital,
            'next_open': self.GetNextOpen(idx),
            'tamount'  : self.GetTotalAmount(idx),
            'tnumber'  : self.GetTotalQuantity(idx)
            }
        return param


    def GetNextOpen(self, idx: int) -> float:
        if idx == len(self.pos_list) - 1:
            return 0.0

        return self.open_price * (1 - self.offset_list[idx + 1] * self.sig)


    def GetTotalAmount(self, idx: int) -> float:
        return sum(pos.amount for pos in self.pos_list if pos.idx <= idx)


    def GetTotalQuantity(self, idx: int) -> float:
        return sum(pos.quantity for pos in self.pos_list if pos.idx <= idx)
