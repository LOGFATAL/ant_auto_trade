from enum import Enum, auto, unique

g_kline_limit_len = 100

# normal
@unique
class ekline(Enum):
    idx    = auto()
    time   = auto()
    open   = auto()
    high   = auto()
    low    = auto()
    close  = auto()
    volume = auto()
    

@unique
class eind(Enum):
    boll = 1
    rsi  = 2
    kdj  = 3
    td   = 4
    

# trade & order
@unique
class trade_type(Enum):
    IP = auto()
    OP = auto()
    AP = auto()
    SP = auto()
    PP = auto()
    

@unique
class order_side(Enum):
    INV  = 0
    BUY  = 1
    SELL = -1


@unique
class order_type(Enum):
    LIMIT       = trade_type.AP # 限价单
    MARKET      = trade_type.OP # 市价单
    STOP        = trade_type.SP # 止损限价单
    TAKE_PROFIT = trade_type.PP # 止盈限价单
    

@unique
class order_status(Enum):
    NEW                 = auto() # 新建订单
    FILLED              = auto() # 全部成交
    EXPIRED             = auto() # 订单过期(根据timeInForce参数规则)
    CANCELED            = auto() # 已撤销
    REJECTED            = auto() # 订单被拒绝
    PARTIALLY_FILLED    = auto() # 部分成交
    EXPIRED_IN_MATCH    = auto() # 订单被STP过期
    

if __name__ == '__main__':
    print(ekline.idx)
