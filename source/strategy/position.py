import common.defines as df
"""
"clientOrderId": "testOrder", 			// 用户自定义的订单号
"cumQty": "0",		
"cumQuote": "0", 						// 成交金额
"executedQty": "0", 					// 成交量
"orderId": 22542179, 					// 系统订单号
"avgPrice": "0.00000",  				// 平均成交价
"origQty": "10", 						// 原始委托数量
"price": "0", 							// 委托价格
"reduceOnly": false, 					// 仅减仓
"side": "SELL", 						// 买卖方向
"positionSide": "SHORT", 				// 持仓方向
"status": "NEW", 						// 订单状态
"stopPrice": "0", 						// 触发价，对`TRAILING_STOP_MARKET`无效
"closePosition": false,   				// 是否条件全平仓
"symbol": "BTCUSDT", 					// 交易对
"timeInForce": "GTD", 					// 有效方法
"type": "TRAILING_STOP_MARKET", 		// 订单类型
"origType": "TRAILING_STOP_MARKET",  	// 触发前订单类型
"activatePrice": "9020", 				// 跟踪止损激活价格, 仅`TRAILING_STOP_MARKET` 订单返回此字段
"priceRate": "0.3", 					// 跟踪止损回调比例, 仅`TRAILING_STOP_MARKET` 订单返回此字段
"updateTime": 1566818724722, 			// 更新时间
"workingType": "CONTRACT_PRICE", 		// 条件价格触发类型
"priceProtect": false,            		// 是否开启条件单触发保护
"priceMatch": "NONE",              		// 盘口价格下单模式
"selfTradePreventionMode": "NONE", 		// 订单自成交保护模式
"goodTillDate": 1693207680000      		// 订单TIF为GTD时的自动取消时间
"""

class Position:
    
    def __init__(self, idx: int, profit: float, offset: float = 0.0, amount: float = 0.0) -> None:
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
        self.quantity: float = 0.0
        self.tquantity: float = 0.0
        self.avg_price: float = 0.0
        self.win_price: float = 0.0
        self.lose_price: float = 0.0
        
        # message value
        self.side: df.order_side = None           # 买卖方向
        self.type: df.trade_type = None           # 订单类型
        self.status: df.order_status = None     # 订单状态
        self.orig_type: df.order_type = None    # 触发前订单类型

        self.price: float = 0.0                 # 委托价格
        self.order_id: int = 0                  # 系统订单号
        self.orig_qty: float = 0.0              # 原始委托数量
        self.avg_price: float = 0.0             # 平均成交价
        self.cum_quote: float = 0.0             # 成交金额
        self.stop_price: float = 0.0            # 触发价
        self.executed_qty: float = 0.0          # 成交量

        self.update_time: int = 0               # 更新时间
        self.client_order_id: str = ''          # 用户自定义的订单号
        
        
    def Clear(self) -> None:
        self.sig = 0
        self.open = 0.0
        self.amount = 0.0
        self.quantity = 0.0
        self.tquantity = 0.0
        self.avg_price = 0.0
        self.win_price = 0.0
        self.lose_price = 0.0
        
        
    def Reset(self, sig: int, open: float, capital: float, next_open: float, tamount: float, tquantity: float) -> None:
        self.sig = sig
        
        # 开仓/挂单 = 开仓价 * (1 + 偏移比例 * 信号)
        self.open = open * (1 - self.offset * self.sig)
        # 金额 = 开仓金额 * 倍数
        self.amount = capital * self.amount_prop
        # 手续费 = 金额 * 费率
        self.tax = self.amount * (0.0004 if self.idx == 0 else 0.0002)
        # 数量 = 金额 / 挂单价
        self.quantity = self.amount / self.open
        self.tquantity = tquantity + self.quantity
        # 均价 = 总金额 / 总数量
        self.avg_price  = (tamount + self.amount) / (self.tquantity)
        # 补仓/止损价
        self.lose_price = next_open if next_open else self.avg_price * (1 - self.profit_lose * self.sig)
        # 止盈价 = 均价 * (1 + 止盈比例 * 信号)
        self.win_price = self.avg_price * (1 + self.profit_win * self.sig)
        
    
    def Update(self, msg: dict) -> None:
        self.side = msg["side"]                     # 买卖方向
        self.type = msg["type"]                     # 订单类型
        self.price = msg["price"]                   # 委托价格
        self.status = msg["status"]                 # 订单状态
        self.order_id = msg["orderId"]              # 系统订单号
        self.orig_qty = msg["origQty"]              # 原始委托数量
        self.avg_price = msg["avgPrice"]            # 平均成交价
        self.cum_quote = msg["cumQuote"]            # 成交金额
        self.orig_type = msg["origType"]            # 触发前订单类型
        self.stop_price = msg["stopPrice"]          # 触发价
        self.update_time = msg["updateTime"]        # 更新时间
        self.executed_qty = msg["executedQty"]      # 成交量
        self.client_order_id = msg["clientOrderId"] # 用户自定义的订单号
        
        
    def ToMsg(self) -> dict:
        pass