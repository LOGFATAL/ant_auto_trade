import pandas as pd

from common.defines import ekline


class Order:

    def __init__(self, lv: int, profit: float, offset_list: list[float], amount_list: list[float]) -> None:
        self.lv: int = lv
        self.profit: float = profit
        self.offset_list: list[float] = offset_list

        self.idx: int = 0
        self.sig: int = 0
        self.open: float = 0.0
        self.capital: float = 0.0
        self.trig_idx: int = -1
        self.open_time: int = 0
        self.detail_file: str = ''
        self.orders: list[Order] = []

        for idx, offset in enumerate(self.offset_list):
            self.orders.append(Order(idx, offset, profit, amount_list))

    def Reset(self, detail_file: str, capital: float = 10000.0) -> None:
        self.capital = capital
        self.detail_file = detail_file
        self.Clear()

    def Clear(self) -> None:
        self.idx = 0
        self.sig = 0
        self.open = 0.0
        self.trig_idx = -1
        self.open_time = 0

        for order in self.orders:
            order.Clear()

    def Run(self, row: pd.Series) -> bool:
        if self.trig_idx == -1:
            self.Open(row)
            return False

        return self.Calc(row)

    def Open(self, row: pd.Series) -> None:
        if row[ekline.sig] == 0 or pd.isna(row[ekline.sig]): return
        if self.lv != 0 and row[ekline.lv] != self.lv: return
        if self.trig_idx != -1: return

        self.idx = row[ekline.idx]
        self.sig = row[ekline.sig]
        self.open = row[ekline.close]
        self.open_time = row[ekline.time]
        self.trig_idx = 0

        for order in self.orders:
            param = self.GetParam(order.idx)
            order.Reset(**param)

    def Close(self, res: int, time: int) -> None:
        order = self.orders[self.trig_idx]

        bprice = order.avg_price
        eprice = order.win_price if res == 1 else order.lose_price
        number = self.GetTotalNumber(self.trig_idx)

        profit = (eprice * number - bprice * number) * self.sig
        tax = sum(order.tax for order in self.orders if order.idx <= self.trig_idx)
        self.capital += (profit - tax)

        self.Clear()

    def Calc(self, row: pd.Series, repeated: bool = False) -> bool:
        low = row[ekline.low]
        high = row[ekline.high]
        ktime = row[ekline.time]

        wprice = high if self.sig == 1 else low
        lprice = low if self.sig == 1 else high

        # 先算止盈
        if not repeated:
            res = self.orders[self.trig_idx].Calc(wprice)
            if res == 1:
                self.Close(res, ktime)
                return True

        # 再算补仓/止损
        res = self.orders[self.trig_idx].Calc(lprice)
        if res == 0: return False

        if self.trig_idx + 1 >= len(self.orders):
            self.Close(res, ktime)
            return True

        self.trig_idx += 1
        return self.Calc(row, True)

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
        if idx == len(self.orders) - 1:
            return 0.0

        return self.open * (1 - self.offset_list[idx + 1] * self.sig)

    def GetTotalAmount(self, idx: int) -> float:
        return sum(order.amount for order in self.orders if order.idx <= idx)

    def GetTotalNumber(self, idx: int) -> float:
        return sum(order.number for order in self.orders if order.idx <= idx)


