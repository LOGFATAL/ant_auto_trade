import common.defines as df

class Order:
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
    def __init__(self, idx: int, symbol: str) -> None:
        # base value
        self.idx: int = idx
        self.symbol: str = symbol
        
        # message value
        self.id: int = 0                                    # 订单号
        self.cid: str = ''                                  # 用户自定义的订单号
        self.info: dict = {}                                # 请求兼计算信息
        self.side: df.order_side = None                     # 买卖方向
        self.type: df.order_type = None                     # 订单类型
        self.cls: df.order_class = None                     # 订单类别
        self.status: df.order_status = df.order_status.INIT # 订单状态
        self.callback_msg: dict = {}
        
        
    def GetSimple(self) -> str:
        return f'Order {self.idx}=> [side: {self.side.name}, type: {self.type.name}, status: {self.status.name}]'
        
        
    def GetDetail(self) -> str:
        return f'{self.GetSimple()}\n MainInfo: {self.info}\n CallbackMsg: {self.callback_msg}'
        
    
    def Update(self, msg: dict) -> None:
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
        self.id = msg['orderId']
        self.status = df.order_status(msg['status'])
        self.callback_msg = msg
        
        
    def GetType(self) -> df.order_type:
        if self.type == df.order_type.RE_MARKET:
            return df.order_type.MARKET
        elif self.type == df.order_type.PROT_STOP:
            return df.order_type.STOP
        
        return self.type


    # befor trade
    def GetPrice(self) -> float:
        if 'price' not in self.info:
            return 0.0
        return float(self.info['price'])
    
    def SetPrice(self, price: float) -> None:
        self.info['price'] = price
    
    def GetQuantity(self) -> float:
        if 'quantity' not in self.info:
            return 0.0
        return float(self.info['quantity'])
    
    def SetQuantity(self, quantity: float) -> None:
        self.info['quantity'] = quantity
    
    
    # after trade
    def GetAvgPrice(self) -> float:
        if 'avgPrice' not in self.callback_msg:
            return 0.0
        return float(self.callback_msg['avgPrice'])
    
    def GetCumQuote(self) -> float:
        if 'cumQuote' not in self.callback_msg:
            return 0.0
        return float(self.callback_msg['cumQuote'])
    
    def GetExecutedQty(self) -> float:
        if 'executedQty' not in self.callback_msg:
            return 0.0
        return float(self.callback_msg['executedQty'])