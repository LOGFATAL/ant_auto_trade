import os
import time
from common import utils
from common import logger
from config import MixSigConfig

import common.defines as df
import strategy.static as st
from strategy import Strategy, Position
from .order import Order


class Trader:
    
    def __init__(self) -> None:
        self.lv: int = 0
        self.sig: int = 0
        self.time: int = 0
        self.balance: float = 0.0
        self.offset_list: list[float] = []
        self.amount_list: list[float] = []
        self.cfg: MixSigConfig.MixSigClass = None
        
        self.orders: dict[str, Order] = []
        self.stop_order: Order = None
        self.profit_order: Order = None
        
        self.confirm_list: list[str] = []
    
    
    def Activate(self, lv: int, sig: int, balance: float, price: int) -> None:
        self.sig = sig
        self.time = time.time()
        self.balance = balance
        
        self.cfg = MixSigConfig().GetItemInfo(lv)
        self.offset_list = st.GetOffsetProps(self.cfg.sid)
        self.amount_list = st.GetAmountProps(self.cfg.sid)
        if len(self.offset_list) != len(self.amount_list):
            logger.error(f'lv: {lv}, sid: {self.cfg.sid}, profit: {self.cfg.profit}, offset size not equal to amount size')
            return
        
        self.CreateOrder(price, df.trade_type.OP)
        
    
    def CreateOrder(self, avg_price: float, trade_type: df.trade_type) -> None:
        # key: price        -   desc: 委托价格 = 开仓价 * (1 + 偏移比例 * 信号)
        # key: quntity      -   desc: 委托数量 = 金额(本金 * 开仓比例) / 委托价格
        # key: timeInForce  -   desc: 有效方法
        idx = len(self.orders)
        side = df.order_side(self.sig)
        type = df.order_type(trade_type)
        
        offset_rate = self.offset_list[idx]
        amount_rate = self.amount_list[idx]
        order_price = avg_price * (1 - offset_rate * self.sig)
        
        info = {}
        client_id = self.GenClientId(trade_type)
        info['newClientOrderId'] = client_id
        if trade_type == df.trade_type.AP:
            # 补仓
            info['price'] = order_price
            info['quantity'] = (self.balance * amount_rate) / info['price']
            info['timeInForce'] = 'GTC'
        elif trade_type == df.trade_type.OP:
            # 开仓
            info['quantity'] = (self.balance * amount_rate) / info['price']
        elif trade_type == df.trade_type.PP:
            # 止盈
            side = df.order_side(-self.sig)
            info['stopPrice'] = avg_price * (1 + self.cfg.profit * self.sig)
        elif trade_type == df.trade_type.SP:
            # 止损
            side = df.order_side(-self.sig)
            info['stopPrice'] = avg_price * (1 + self.cfg.profit * 10 * self.sig)
            
        order = Order(idx, self.sig, side, type, info)
        if trade_type == df.trade_type.PP:
            self.profit_order = order
        elif trade_type == df.trade_type.SP:
            self.stop_order = order
        else:
            self.confirm_list.append(client_id)
            self.orders[client_id] = Order(idx, self.sig, side, type, info)
            
        
    def Disable(self) -> None:
        self.sig = 0
    
    
    def ConfirmOrder(self, msg: dict) -> None:
        """
        "clientOrderId": "testOrder",       // 用户自定义的订单号
        "cumQuote": "0",                    // 成交金额
        "executedQty": "0",                 // 成交量
        "orderId": 22542179,                // 系统订单号
        "avgPrice": "0.00000",              // 平均成交价
        "origQty": "10",                    // 原始委托数量
        "price": "0",                       // 委托价格
        "side": "SELL",                     // 买卖方向
        "positionSide": "SHORT",            // 持仓方向
        "status": "NEW",                    // 订单状态
        "stopPrice": "0",                   // 触发价，对`TRAILING_STOP_MARKET`无效
        "symbol": "BTCUSDT",                // 交易对
        "type": "TRAILING_STOP_MARKET",     // 订单类型
        "origType": "TRAILING_STOP_MARKET", // 触发前订单类型
        "updateTime": 1566818724722,        // 更新时间
        """
        client_id = msg['clientOrderId']
        if client_id not in self.orders or client_id not in self.confirm_list:
            logger.error(f'{client_id} not in orders')
            return
        
        order = self.orders[client_id]
        order.Update(msg)
        
        order_type = df.order_type(msg['type'])
        if order_type == df.order_type.MARKET:
            # 开仓确认
            # 创建止盈单
            self.CreateOrder(msg['avgPrice'], df.trade_type.PP)
            # 创建补仓单
            for _ in range(1, self.cfg.sid):
                self.CreateOrder()
        elif order_type == df.order_type.LIMIT:
            # 补仓确认
            # 止盈单
            order.Update(msg)
        elif order_type == df.order_type.STOP:
            # 止损确认
            order.Update(msg)
        elif order_type == df.order_type.TAKE_PROFIT:
            # 止盈确认
            order.Update(msg)
            
        del self.confirm_list[client_id]
        return
        
    
    def GetConfirmList(self) -> list:
        cflist = []
        
        
        
        
    def GenClientId(self, ttype: df.trade_type) -> str:
        sb = os.getenv('SYMBOL').replace('USDT', '')
        side = 'L' if self.sig == 1 else 'S'
        time_str = utils.GetTimeStrPure(self.time)
        idx = len(self.orders) if ttype == df.trade_type.AP else 0
        return f'{sb}-{side}={ttype}-{time_str}-{idx}'