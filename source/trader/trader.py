import os
import time
from typing import Union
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
        
        self.ins_count: int = -1
        self.ins_price: float = 0.0
        self.ins_distance: float = 0.0
        
        self.pos_orders: dict[str, Order] = {}
        self.fun_orders: dict[str, Order] = {}
        self.order_class_mark: dict[df.order_class, str] = {}

        
    def Deactivate(self) -> None:
        self.lv: int = 0
        self.sig: int = 0
        self.time: int = 0
        self.leverage: int = 1
        self.balance: float = 0.0
        self.offset_list: list[float] = []
        self.amount_list: list[float] = []
        self.cfg: MixSigConfig.MixSigClass = None
        
        self.ins_count: int = -1
        self.ins_price: float = 0.0
        self.ins_distance: float = 0.0
        
        self.pos_orders: dict[str, Order] = {}
        self.fun_orders: dict[str, Order] = {}
        self.order_class_mark: dict[df.order_class, str] = {}
        
    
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
        
        self.CreateOrder(price, df.order_class.OPEN)
        
    
    def CreateOrder(self, price: float, order_class: df.order_class) -> None:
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
        idx = len(self.pos_orders)
        
        order = Order(idx, self.symbol)
        order.side = df.order_side(self.sig)
        order.cls = df.order_class(order_class)
        order.cid = self.GenClientId(order_class)
        order.info['newClientOrderId'] = order.cid
        if order.cls == df.order_class.OPEN:
            # 开仓
            offset_rate = self.offset_list[idx]
            amount_rate = self.amount_list[idx]
            
            eff_price = self.filter.CalcPrice(price, self.sig)
            
            org_qty = (self.balance * amount_rate) / eff_price
            eff_qty = self.filter.CalcQuantity(org_qty, True)
            
            order.type = df.order_type.MARKET
            order.info['quantity'] = eff_qty
        elif order.cls == df.order_class.POS:
            # 补仓
            idx = idx + 1
            offset_rate = self.offset_list[idx]
            amount_rate = self.amount_list[idx]
            
            org_price = price * (1 - offset_rate * self.sig)
            eff_price = self.filter.CalcPrice(org_price, self.sig, df.correct_type.AP)
            
            org_qty = (self.balance * amount_rate) / eff_price
            eff_qty = self.filter.CalcQuantity(org_qty)
            
            order.type = df.order_type.LIMIT
            order.info['price'] = eff_price
            order.info['quantity'] = eff_qty
            order.info['timeInForce'] = 'GTC'
        elif order.cls == df.order_class.INS:
            # 推保
            self.ins_price = float(price)
            self.ins_distance = abs((self.ins_price - self.GetAvgPrice()) / self.GetAvgPrice())
            self.ins_count = self.ins_count + 1
            
            order.idx = 0
            order.side = df.order_side(-self.sig)
            order.type = df.order_type.STOP_MARKET
            order.info['stopPrice'] = price
            order.info['timeInForce'] = 'GTC'
            order.info['closePosition'] = 'true'
            if order.cls in self.order_class_mark:
                # 如果已有止盈单 则此次为取消重新挂单
                order.status = df.order_status.CANCEL
        elif order.cls == df.order_class.PROFIT:
            # 止盈/推保
            if MixSigConfig().ins_flag:
                # 开启推保的时候不止盈
                return
            
            org_price = price * (1 + self.cfg.profit * self.sig)
            eff_price = self.filter.CalcPrice(org_price, self.sig, df.correct_type.PP)
            
            order.idx = 0
            order.side = df.order_side(-self.sig)
            order.type = df.order_type.TAKE_PROFIT
            order.info['price'] = eff_price
            order.info['stopPrice'] = eff_price
            order.info['reduceOnly'] = 'true'
            order.info['quantity'] = self.GetTotalExecutedQty()
            if order.cls in self.order_class_mark:
                # 如果已有止盈单 则此次为取消重新挂单
                order.status = df.order_status.CANCEL
        elif order.cls == df.order_class.STOP or order.cls == df.order_class.PROTECT:
            # 止损
            stop_prop = self.cfg.stop if order.cls == df.order_class.STOP else self.cfg.prot_stop

            org_price = price * (1 - stop_prop * self.sig)
            eff_price = self.filter.CalcPrice(org_price, self.sig, df.correct_type.SP)
            
            order.idx = 0
            order.side = df.order_side(-self.sig)
            order.type = df.order_type.STOP
            order.info['price'] = eff_price
            order.info['stopPrice'] = eff_price
            order.info['reduceOnly'] = 'true'
            order.info['quantity'] = self.GetTotalExecutedQty()
            
            if order.cls == df.order_class.PROTECT:
                order.info['quantity'] = self.GetTotalOriginalQty()
        elif order.cls == df.order_class.REVESE:
            # 反向市价单 容错平仓
            # 只有出了-2021错误才会进入
            order.idx = 0
            order.side = df.order_side(-self.sig)
            order.type = df.order_type.MARKET
            order.info['reduceOnly'] = 'true'
            order.info['timeInForce'] = 'GTC'
            order.info['quantity'] = self.GetTotalExecutedQty()
        else:
            logger.error('CreateOrder: \torder class not found')

        if order.cls != df.order_class.POS:
            self.fun_orders[order.cid] = order
            self.order_class_mark[order.cls] = order.cid
        else:
            self.pos_orders[order.cid] = order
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
        order: Order = None
        cid = msg['clientOrderId']
        if cid in self.pos_orders:
            order = self.pos_orders[cid]
        elif cid in self.fun_orders:
            order = self.fun_orders[cid]
        
        if order is None:
            logger.error(f'{cid} not found')
            return df.app_status.error
           
        if df.order_status(msg['status']) != order.status:
            logger.info(f'ConfirmOrder:\t{order.GetSimple()} turn to {msg["status"]}\n MainInfo: {order.info}\n CallbackMsg: {msg}')
        
        order.Update(msg)
        if order.status == df.order_status.NEW or \
           order.status == df.order_status.EXPIRED or \
           order.status == df.order_status.PARTIALLY_FILLED:
            return df.app_status.trading

        state = df.app_status.trading
        if order.cls == df.order_class.OPEN:
            # 开仓确认
            self.ins_price = float(msg['avgPrice'])
            
            # 创建止盈单
            self.CreateOrder(msg['avgPrice'], df.order_class.PROFIT)
            # 创建补仓单
            for _ in range(1, self.cfg.sid + 1):
                self.CreateOrder(msg['avgPrice'], df.order_class.POS)
            # 创建保底止损单
            last_order = list(self.pos_orders.values())[-1]
            self.CreateOrder(last_order.GetPrice(), df.order_class.PROTECT)
        elif order.cls == df.order_class.POS:
            # 补仓确认
            self.ins_price = self.GetAvgPrice()
            
            # 撤销止盈单 重新挂单
            self.CreateOrder(self.GetAvgPrice(), df.order_class.PROFIT)
            # 如果是最后一仓 创建止损单
            if cid == list(self.pos_orders.keys())[-1]:
                self.CreateOrder(self.GetAvgPrice(), df.order_class.STOP)
        elif order.cls == df.order_class.INS or \
             order.cls == df.order_class.STOP or \
             order.cls == df.order_class.PROFIT or \
             order.cls == df.order_class.REVESE or \
             order.cls == df.order_class.PROTECT:
            # 止损/止盈/反向/推保/保损确认
            state = df.app_status.statement
            
        return state
    
    
    def InsuranceCheck(self, cur_price: float) -> bool:
        if not MixSigConfig().ins_flag: return False
        
        cfg = MixSigConfig()
        avg_price = self.GetAvgPrice()
        if cur_price * self.sig < self.ins_price * self.sig:
            return False
        
        cur_distance = abs((cur_price - avg_price) / avg_price)
        logger.error('--------------------------------------------')
        logger.error(f'计算后[现价：{cur_price} 现距：{cur_distance:.2%} 现保价: {self.ins_price} 现保距: {self.ins_distance:.2%}]')
        if cur_distance < self.cfg.profit:
            return False
        
        res_distance = (cur_distance - self.cfg.profit) / 2 + self.cfg.profit - cfg.ins_offset
        if res_distance < self.ins_distance:
            return False
        
        new_ins_price = avg_price * (1 + res_distance * self.sig)
        new_ins_price = self.filter.CalcPrice(new_ins_price, self.sig, df.correct_type.PP)

        diff_distance = abs((new_ins_price - float(self.ins_price)) / float(self.ins_price))
        logger.error(f'计算后[新保价：{new_ins_price} 新保距：{res_distance:.2%} 新距差: {res_distance - self.ins_distance:.2%}]')
        if abs(diff_distance) < 0.0001: 
            return False

        self.CreateOrder(new_ins_price, df.order_class.INS)
        return self.ins_count % 2 == 0


    def ReverseOpenOrder(self, order: Order) -> None:
        if df.order_class.REVESE in self.order_class_mark:
            return
        
        logger.info(f'ReverseOpenOrder: {order.GetSimple()}')
        if order.cls != df.order_class.INS and \
           order.cls != df.order_class.STOP and \
           order.cls != df.order_class.PROFIT:
            return
        
        self.CreateOrder(0, df.order_class.REVESE)
    
    
    def GetActionOrders(self) -> list[Order]:
        order_list = []
        
        def AppendActivate(order: Order) -> bool:
            nonlocal order_list
            if order is None: return
            if order.status == df.order_status.FILLED: return
            if order.cls == df.order_class.PROTECT and order.status == df.order_status.NEW:
                return
            
            order_list.append(order)
            return

        if df.order_class.INS not in self.order_class_mark:
            for order in self.fun_orders.values():
                AppendActivate(order)
            for order in self.pos_orders.values():
                AppendActivate(order)
        else:
            revse_order = self.GetFuncOrder(df.order_class.REVESE)
            if revse_order is not None:
                AppendActivate(revse_order)
            else:    
                AppendActivate(self.GetFuncOrder(df.order_class.INS))
        
        return order_list
    
    
    def GetFuncOrder(self, order_cls: df.order_class) -> Order:
        if order_cls not in self.order_class_mark:
            return None
        
        cid = self.order_class_mark[order_cls]
        return self.fun_orders[cid]
        
        
    def GetFirstOrder(self) -> Order:
        if len(self.pos_orders) == 0:
            return None
        
        return list(self.pos_orders.values())[0]
    
    
    def GetNextOrderPrice(self, order_cid: str) -> float:
        order_iter = iter(self.pos_orders.items())
        
        if order_cid not in self.pos_orders:
            next_order = next(order_iter, None)
            return next_order[1].GetPrice()
        
        for cid, _ in order_iter:
            if cid != order_cid:
                continue
            
            next_order = next(order_iter, None)
        return 0.0 if not next_order else next_order[1].GetPrice()

    
    def GetStopInfo(self) -> tuple[Order, str]:
        for order in self.fun_orders.values():
            if order.cls == df.order_class.OPEN:
                continue
            if order.status != df.order_status.FILLED:
                continue
            
            close_order = order
            if order.cls == df.order_class.INS:
                close_type = f'推保止盈 {self.ins_count + 1}次'
            elif order.cls == df.order_class.STOP:
                close_type = '限价止损'
            elif order.cls == df.order_class.REVESE:
                close_type = '市价平仓'
            elif order.cls == df.order_class.PROFIT:
                close_type = '限价止盈'
            elif order.cls == df.order_class.PROTECT:
                close_type = '保底止损'
            break
        else:
            return None, ''
        
        return close_order, close_type

    
    def GetAvgPrice(self) -> float:
        open_order = self.GetFuncOrder(df.order_class.OPEN)
        if open_order is None: return 0.0
        
        cum_quote = open_order.GetCumQuote()
        executed_qty = open_order.GetExecutedQty()
        for order in self.pos_orders.values():
            if order.status != df.order_status.FILLED:
                break
            
            cum_quote += order.GetCumQuote()
            executed_qty += order.GetExecutedQty()
        
        return cum_quote / executed_qty
        
        
    def GetTargetInsPirce(self) -> float:
        # ins_offset = MixSigConfig().ins_offset
        # ex_rate = self.cfg.profit if df.order_class.INS not in self.order_class_mark else 0
        # price = float(self.ins_price) * (1 + (ins_offset + ex_rate) * self.sig)
        
        # if ex_rate == 0:
        #     price = price * (1 + ins_offset * self.sig)
        
        price = float(self.ins_price) * (1 + self.cfg.profit * self.sig)
        return price
    
    
    def GetOrderTime(self) -> int:
        return utils.ConvertTime(int(time.time()) - self.time)
    
    
    def GetFilledOrderCounts(self) -> int:
        counts = 0
        for order in self.pos_orders.values():
            if order.status != df.order_status.FILLED:
                break
            
            counts += 1
        return counts
    
    
    def GetTotalOriginalQty(self) -> float:
        tqty = 0.0
        open_order = self.GetFuncOrder(df.order_class.OPEN)
        if open_order:
            tqty += open_order.GetQuantity()
        
        for order in self.pos_orders.values():
            tqty += order.GetQuantity()
        return self.filter.CalcQuantity(tqty)
    
        
    def GetTotalExecutedQty(self) -> float:
        open_order = self.GetFuncOrder(df.order_class.OPEN)
        if open_order is None: return 0.0
        
        tqty = open_order.GetExecutedQty()
        for order in self.pos_orders.values():
            if order.status != df.order_status.FILLED:
                break
            
            tqty += order.GetExecutedQty()
        return tqty
        # return self.filter.CalcQuantity(tqty)


    def GenClientId(self, ecls: df.order_class) -> str:
        sb = self.symbol.replace('USDT', '')
        side = 'B' if self.sig == 1 else 'S'
        time_str = utils.GetTimeStrPure(self.time)
        idx = len(self.pos_orders) if ecls == df.order_class.POS else 0
        return f'{sb}-{side}{idx}-{time_str}-{ecls.name}'
    