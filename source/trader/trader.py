import os
import time
from common import utils
from common import logger
from config import MixSigConfig

import common.defines as df
import trader.static as st
from .order import Order
from .filter import Filter


class Trader:
    
    def __init__(self, symbol: str) -> None:
        self.symbol: str = symbol
        
        self.lv: int = 0
        self.sig: int = 0
        self.time: int = 0
        self.leverage: int = 1
        self.filter: Filter = None
        self.balance: float = 0.0
        self.offset_list: list[float] = []
        self.amount_list: list[float] = []
        self.cfg: MixSigConfig.MixSigClass = None
        
        self.orders: dict[str, Order] = {}
        self.stop_order: Order = None
        self.profit_order: Order = None
        self.revese_order: Order = None
        self.protect_order: Order = None
        
        
    def Deactivate(self) -> None:
        self.lv: int = 0
        self.sig: int = 0
        self.time: int = 0
        self.leverage: int = 1
        self.balance: float = 0.0
        self.offset_list: list[float] = []
        self.amount_list: list[float] = []
        self.cfg: MixSigConfig.MixSigClass = None
        
        self.orders: dict[str, Order] = {}
        self.stop_order: Order = None
        self.profit_order: Order = None
        self.revese_order: Order = None
        self.protect_order: Order = None
        
    
    def Activate(self, lv: int, sig: int, balance: float, leverage: int, price: int) -> None:
        self.lv = lv
        self.sig = sig
        self.leverage = leverage
        self.balance = balance * leverage
        
        self.time = int(time.time())
        self.filter = Filter()
        
        self.cfg = MixSigConfig().GetItemInfo(lv)
        self.amount_list = st.GetAmountProps(self.cfg.sid)
        self.offset_list = st.GetOffsetProps(self.cfg.sid, self.cfg.offset)
        if len(self.offset_list) != len(self.amount_list):
            logger.error(f'lv: {lv}, sid: {self.cfg.sid}, profit: {self.cfg.profit}, offset size not equal to amount size')
            return
        
        self.CreateOrder(price, df.order_type.MARKET)
        
    
    def CreateOrder(self, price: float, order_type: df.order_type) -> None:
        """
        Type							强制要求的参数
        LIMIT							timeInForce, quantity, price
        MARKET							quantity
        STOP, TAKE_PROFIT				quantity, price, stopPrice
        STOP_MARKET, TAKE_PROFIT_MARKET	stopPrice
        TRAILING_STOP_MARKET			quantity,callbackRate
        """
        # key: price        -   desc: 委托价格 = 开仓价 * (1 + 偏移比例 * 信号)
        # key: quntity      -   desc: 委托数量 = 金额(本金 * 开仓比例) / 委托价格
        # key: timeInForce  -   desc: 有效方法
        price = float(price)
        idx = len(self.orders)
        
        order = Order(idx, self.symbol)
        order.side = df.order_side(self.sig)
        order.type = df.order_type(order_type)
        order.cid = self.GenClientId(order_type)
        order.info['newClientOrderId'] = order.cid
        if order.type == df.order_type.MARKET:
            # 开仓
            offset_rate = self.offset_list[idx]
            amount_rate = self.amount_list[idx]
            
            eff_price = self.filter.CalcPrice(price, self.sig)
            
            org_qty = (self.balance * amount_rate) / eff_price
            eff_qty = self.filter.CalcQuantity(org_qty, True)
            
            order.info['quantity'] = eff_qty
            self.orders[order.cid] = order
        elif order.type == df.order_type.LIMIT:
            # 补仓
            offset_rate = self.offset_list[idx]
            amount_rate = self.amount_list[idx]
            
            org_price = price * (1 - offset_rate * self.sig)
            eff_price = self.filter.CalcPrice(org_price, self.sig, df.correct_type.AP)
            
            org_qty = (self.balance * amount_rate) / eff_price
            eff_qty = self.filter.CalcQuantity(org_qty)
            
            order.info['price'] = eff_price
            order.info['quantity'] = eff_qty
            order.info['timeInForce'] = 'GTC'
            self.orders[order.cid] = order
        elif order.type == df.order_type.TAKE_PROFIT:
            # 止盈
            org_price = price * (1 + self.cfg.profit * self.sig)
            eff_price = self.filter.CalcPrice(org_price, self.sig, df.correct_type.PP)
            # logger.info(f'create profit order, avg_price: {price}, org_price: {org_price}, eff_price: {eff_price}')
            
            order.idx = 0
            order.side = df.order_side(-self.sig)
            order.info['price'] = eff_price
            order.info['stopPrice'] = eff_price
            order.info['reduceOnly'] = 'true'
            order.info['quantity'] = self.GetTotalOriginalQty()
            if self.profit_order is not None:
                # 如果已有止盈单 则此次为取消重新挂单
                order.status = df.order_status.CANCEL
            
            self.profit_order = order
        elif order.type == df.order_type.STOP or order.type == df.order_type.PROT_STOP:
            # 止损
            stop_prop = self.cfg.stop
            if order.type == df.order_type.PROT_STOP:
                stop_prop = self.cfg.prot_stop

            org_price = price * (1 - stop_prop * self.sig)
            eff_price = self.filter.CalcPrice(org_price, self.sig, df.correct_type.SP)
            
            order.idx = 0
            order.side = df.order_side(-self.sig)
            order.info['price'] = eff_price
            order.info['stopPrice'] = eff_price
            order.info['reduceOnly'] = 'true'
            order.info['quantity'] = self.GetTotalOriginalQty()
            
            if order.type == df.order_type.STOP:
                self.stop_order = order
            elif order.type == df.order_type.PROT_STOP:
                self.protect_order = order
        elif order.type == df.order_type.RE_MARKET:
            # 反向市价单 容错平仓
            # 只有出了-2021错误才会进入
            order.idx = 0
            order.side = df.order_side(-self.sig)
            order.info['reduceOnly'] = 'true'
            order.info['quantity'] = self.GetTotalOriginalQty()
            order.status = df.order_status.INIT
            self.revese_order = order

        logger.info(f'CreateOrder: \t{order.GetSimple()}')
    
    
    def ConfirmOrder(self, msg: dict) -> df.app_status:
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
        def GetTargetOrder(client_id: str) -> Order:
            nonlocal self
            if client_id in self.orders:
                return self.orders[client_id]
            elif self.stop_order and self.stop_order.cid == client_id:
                return self.stop_order
            elif self.profit_order and self.profit_order.cid == client_id:
                return self.profit_order
            elif self.revese_order and self.revese_order.cid == client_id:
                return self.revese_order
            elif self.protect_order and self.protect_order.cid == client_id:
                return self.protect_order
            else:
                logger.error(f'{client_id} not found')
                return None
        
        client_id = msg['clientOrderId']
        order = GetTargetOrder(client_id)
        if order is None:
            logger.error(f'{client_id} not found')
            return df.app_status.error
        
        if df.order_status(msg['status']) != order.status:
            logger.info(f'ConfirmOrder:\t{order.GetSimple()} turn to {msg["status"]}')
           
        order.Update(msg)
        if order.status == df.order_status.NEW or \
           order.status == df.order_status.EXPIRED or \
           order.status == df.order_status.PARTIALLY_FILLED:
            return df.app_status.trading

        state = df.app_status.trading
        if order.type == df.order_type.MARKET:
            # 开仓确认
            # 创建止盈单
            self.CreateOrder(msg['avgPrice'], df.order_type.TAKE_PROFIT)
            # 创建补仓单
            for _ in range(1, self.cfg.sid + 1):
                self.CreateOrder(msg['avgPrice'], df.order_type.LIMIT)
            # 创建保底止损单
            last_order = list(self.orders.values())[-1]
            self.CreateOrder(last_order.GetPrice(), df.order_type.PROT_STOP)
        elif order.type == df.order_type.LIMIT:
            # 补仓确认
            # 撤销止盈单 重新挂单
            self.CreateOrder(self.GetAvgPrice(), df.order_type.TAKE_PROFIT)
            # 如果是最后一仓 创建止损单
            if client_id == list(self.orders.keys())[-1]:
                self.CreateOrder(self.GetAvgPrice(), df.order_type.STOP)
        elif order.type == df.order_type.STOP or \
             order.type == df.order_type.RE_MARKET or \
             order.type == df.order_type.TAKE_PROFIT:
            # 止损/止盈/反向确认
            state = df.app_status.statement
            
        return state


    def ReverseOpenOrder(self, order: Order) -> None:
        logger.info(f'ReverseOpenOrder: {order.GetSimple()}')
        if order.type != df.order_type.STOP and order.type != df.order_type.TAKE_PROFIT:
            return
        
        self.CreateOrder(0, df.order_type.RE_MARKET)
        
        
    # def ModifyOrder(self, ap_order: Order) -> None:
    #     org_price = ap_order.GetAvgPrice() * (1 - self.offset_list[ap_order.idx] * self.sig)
    #     eff_price = self.filter.CalcPrice(org_price)
        
    #     # 目前只有止盈单需要修改
    #     order = self.profit_order
    #     order.status = df.order_status.MODIFY
    #     order.SetPrice(eff_price)
    #     order.SetQuantity(ap_order.GetExecutedQty())
    
    
    def GetActionOrders(self) -> list[Order]:
        order_list = []
        
        def AppendActivate(order: Order) -> bool:
            nonlocal order_list
            if order is None: return False
            if order.status == df.order_status.FILLED: return False
            if order.type == df.order_type.PROT_STOP and order.status == df.order_status.NEW:
                return False
            
            order_list.append(order)
            return True
            
        AppendActivate(self.revese_order)
        AppendActivate(self.profit_order)
        AppendActivate(self.stop_order)
        AppendActivate(self.protect_order)
        for order in self.orders.values():
            res = AppendActivate(order)
            # if not res: continue
            # if order.status == df.order_status.INIT: continue
            
            # break
        
        return order_list
        
        
    def GetFirstOrder(self) -> Order:
        if len(self.orders) == 0:
            return None
        
        return list(self.orders.values())[0]
    
    
    def GetNextOrderPrice(self, order_cid: str) -> float:
        order_iter = iter(self.orders.items())
        for cid, _ in order_iter:
            if cid != order_cid:
                continue
            
            next_item = next(order_iter, None)
        
        return 0.0 if not next_item else next_item[1].GetPrice()

    
    def GetStopInfo(self) -> tuple[Order, str]:
        if self.revese_order and self.revese_order.status == df.order_status.FILLED:
            close_type = '市价平仓'
            close_order = self.revese_order
        elif self.protect_order and self.protect_order.status == df.order_status.FILLED:
            close_type = '保底止损'
            close_order = self.protect_order
        elif self.profit_order and self.profit_order.status == df.order_status.FILLED:
            close_type = '限价止盈'
            close_order = self.profit_order
        elif self.stop_order and self.stop_order.status == df.order_status.FILLED:
            close_type = '限价止损'
            close_order = self.stop_order
            
        return close_order, close_type

    
    def GetAvgPrice(self) -> float:
        cum_quote = 0.0
        executed_qty = 0.0
        for order in self.orders.values():
            if order.status != df.order_status.FILLED:
                break
            
            cum_quote += order.GetCumQuote()
            executed_qty += order.GetExecutedQty()
            # logger.info(f'GetAvgPrice: befor_trade: {order.GetPrice()}, after_trade: {order.GetAvgPrice()}, Simple: {order.GetSimple()}')
        return cum_quote / executed_qty
    
    
    def GetOrderTime(self) -> int:
        return utils.ConvertTime(int(time.time()) - self.time)
    
    
    def GetFilledOrderCounts(self) -> int:
        counts = 0
        for order in self.orders.values():
            if order.status != df.order_status.FILLED:
                break
            
            counts += 1
        return counts
    
    
    def GetTotalOriginalQty(self) -> float:
        tqty = 0.0
        for order in self.orders.values():
            tqty += order.GetQuantity()
        return self.filter.CalcQuantity(tqty)
    
        
    def GetTotalExecutedQty(self) -> float:
        tqty = 0.0
        for order in self.orders.values():
            if order.status != df.order_status.FILLED:
                break
            
            tqty += order.GetExecutedQty()
        return self.filter.CalcQuantity(tqty)


    def GenClientId(self, otype: df.order_type) -> str:
        sb = self.symbol.replace('USDT', '')
        side = 'B' if self.sig == 1 else 'S'
        time_str = utils.GetTimeStrPure(self.time)
        idx = len(self.orders) if otype == df.order_type.LIMIT else 0
        return f'{sb}-{side}{idx}-{time_str}-{otype.name}'
    