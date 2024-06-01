import pandas as pd
from .postion import Postion
from .recorder import Recorder


class Orders:
    
    def __init__(self, lv: int, profit: float, offset_list: float, amount_list: list[float]) -> None:
        self.lv: int = lv
        self.profit: float = profit
        self.offset_list: list[float] = offset_list
        
        self.capital: float = 10000.0
        
        self.idx: int = 0
        self.sig: int = 0
        self.open: float = 0.0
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
        if row[colk.sig.name] == 0 or pd.isna(row[colk.sig.name]): return
        if self.lv != 0 and row[colk.lv.name] != self.lv: return
        if self.trig_idx != -1: return
        
        self.idx = row[colk.idx.name]
        self.sig = row[colk.sig.name]
        self.open = row[colk.close.name]
        self.open_time = row[colk.time.name]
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
        
        row = {
            cold.lv_group.value     : self.lv,
            cold.offset_group.value : f'{self.offset_list[1] * 100:.2f}%',
            cold.profit_group.value : f'{self.profit * 100:.2f}%',
            cold.order_type.value   : '多' if self.sig == 1 else '空',
            cold.res.value          : '赢' if res == 1 else '输',
            cold.profit.value       : f'{profit:.4f}',
            cold.tax.value          : f'{tax:.4f}',
            cold.capital.value      : f'{self.capital:.4f}',
            cold.open_price.value   : f'{bprice:.6f}',
            cold.close_price.value  : f'{eprice:.6f}',
            cold.trig_times.value   : self.trig_idx,
            cold.cost_time.value    : f'{int((time - self.open_time) / 1000)}',
            cold.open_time.value    : self.GetTimeStr(self.open_time),
            cold.close_time.value   : self.GetTimeStr(time),
            cold.idx.value          : self.idx,
        }
        
        self.WriteRes(row)
        self.Clear()

    def Calc(self, row: pd.Series, repeated: bool = False) -> bool:
        low = row[colk.low.name]
        high = row[colk.high.name]
        ktime = row[colk.time.name]
        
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
            'sig' : self.sig,
            'open': self.open,
            'capital' : self.capital,
            'next_open' : self.GetNextOpen(idx),
            'tamount' : self.GetTotalAmount(idx),
            'tnumber' : self.GetTotalNumber(idx)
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
    
    def WriteRes(self, res: dict) -> None:
        # print(res)
        df = pd.DataFrame(res, index=[0])
        if not os.path.exists(self.detail_file):
            df.to_csv(self.detail_file, index=False)
        else:
            df.to_csv(self.detail_file, mode='a', index=False, header=False)
    
    @classmethod    
    def GetTimeStr(cls, time_stamp: int) -> str:
        time_stamp = int(time_stamp // 1000)
        time_stamp = time.localtime(time_stamp)
        return time.strftime("%Y/%m/%d %H:%M:%S", time_stamp)