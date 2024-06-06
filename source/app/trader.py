from common import logger
from config import MixSigConfig
from strategy import Strategy, Position

import common.defines as df


class TradeReq:
    """
    名称			 描述
    !symbol			 交易对
    !side			 买卖方向 SELL, BUY
    !type			 订单类型 LIMIT, MARKET, STOP, TAKE_PROFIT, STOP_MARKET, TAKE_PROFIT_MARKET, TRAILING_STOP_MARKET
    quantity		 下单数量,使用closePosition不支持此参数。
    price			 委托价格
    newClientOrderId 用户自定义的订单号，不可以重复出现在挂单中。如空缺系统会自动赋值。必须满足正则规则 ^[\.A-Z\:/a-z0-9_-]{1,36}$
    stopPrice		 触发价, 仅 STOP, STOP_MARKET, TAKE_PROFIT, TAKE_PROFIT_MARKET 需要此参数
    """
    def __init__(self, sig: int, ptype: df.trade_type, pos: Position) -> None:
        self.side: str = df.order_side(sig).name
        self.type: str = df.order_type(ptype).name
        self.args: dict = {}
        
        if ptype == df.trade_type.OP:
            # 开仓
            self.args['quantity'] = pos.quantity
        elif ptype == df.trade_type.AP:
            # 补仓
            self.args['price'] = pos.open
            self.args['quantity'] = pos.quantity
        elif ptype == df.trade_type.PP:
            # 止盈
            self.args['stopPrice'] = pos.win_price
            self.args['quantity'] = pos.tquantity
        elif ptype == df.trade_type.SP:
            # 止损
            self.args['stopPrice'] = pos.lose_price
            self.args['quantity'] = pos.tquantity
    
    def __str__(self) -> str:
        return f'side: {self.side}, type: {self.type}, args: {self.args}'


class Trader:
    
    def __init__(self) -> None:
        self.sig: int = 0
        self.balance: float = 0.0
        self.strategy: Strategy = None
    
    
    def Activate(self, lv: int, sig: int, price: int, balance: float) -> None:
        self.sig = sig
        self.balance = balance
        
        obj_cfg: MixSigConfig.MixSigClass = MixSigConfig().GetItemInfo(lv)
        self.strategy = Strategy(obj_cfg.lv, obj_cfg.sid, obj_cfg.profit)

        
    def Disable(self) -> None:
        self.sig = 0
        self.strategy = None
    
    
    def ConfirmOrder(self, res: dict) -> None:
        if self.strategy is None:
            return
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
        order_type = df.order_type(res['type'])
        if order_type == df.order_type.MARKET:
            # 开仓确认
            # 止盈单
            act_order.
        return
        
    
    def GetOpenPosReq(self) -> TradeReq:
        if self.strategy is None:
            return
        
        return TradeReq(self.sig, df.trade_type.OP, act_order.pos_list[0])
    

    def GetProfitPosReq(self) -> TradeReq:
        if self.strategy is None:
            return
        
        return TradeReq(self.sig, df.trade_type.PP, act_order.pos_list[-1])
    
    
    def GetStopPosReq(self) -> TradeReq:
        if self.strategy is None:
            return
        
        return TradeReq(self.sig, df.trade_type.SP, act_order.pos_list[-1])
        
    
    def GetAddPosReq(self) -> list[TradeReq]:
        if self.strategy is None:
            return
        
        req_list = []
        for pos in act_order.pos_list[1:]:
            req_list.append(TradeReq(self.sig, df.trade_type.AP, pos))
            