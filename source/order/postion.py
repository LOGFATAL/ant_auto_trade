class Postion:
    
    def __init__(self, idx: int, profit: float, offset: float, amount: float) -> None:
        # base value
        self.idx: int = idx
        self.offset: float = offset
        self.profit_win: float = profit
        self.profit_lose: float = profit * 10
        self.amount_prop: float = amount
        
        # calculating value
        self.sig: int = 0
        self.tax: float = 0.0
        self.open: float = 0.0
        self.amount: float = 0.0
        self.number: float = 0.0
        self.avg_price: float = 0.0
        self.win_price: float = 0.0
        self.lose_price: float = 0.0
        
    def Clear(self) -> None:
        self.sig = 0
        self.open = 0.0
        self.amount = 0.0
        self.number = 0.0
        self.avg_price = 0.0
        self.win_price = 0.0
        self.lose_price = 0.0
        
    def Reset(self, sig: int, open: float, capital: float, next_open: float, tamount: float, tnumber: float) -> None:
        self.sig = sig
        
        # 开仓/挂单 = 开仓价 * (1 + 偏移比例 * 信号)
        self.open = open * (1 - self.offset * self.sig)
        # 金额 = 开仓金额 * 倍数
        self.amount = capital * self.amount_prop
        # 手续费 = 金额 * 费率
        self.tax = self.amount * (0.0004 if self.idx == 0 else 0.0002)
        # 数量 = 金额 / 挂单价
        self.number = self.amount / self.open
        # 均价 = 总金额 / 总数量
        self.avg_price  = (tamount + self.amount) / (tnumber + self.number)
        # 补仓/止损价
        self.lose_price = next_open if next_open else self.avg_price * (1 - self.profit_lose * self.sig)
        # 止盈价 = 均价 * (1 + 止盈比例 * 信号)
        self.win_price = self.avg_price * (1 + self.profit_win * self.sig)
        
    def Calc(self, price: float) -> int:
        if self.sig == 1:
            return self.CalcBullish(price)
        else:
            return self.CalcBearish(price)
            
    def CalcBullish(self, price: float) -> int:
        if price >= self.win_price:
            return 1
        if price > self.lose_price:
            return 0
        
        return -1
    
    def CalcBearish(self, price: float) -> int:
        if price <= self.win_price:
            return 1
        if price < self.lose_price:
            return 0
        
        return -1