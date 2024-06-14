from enum import Enum, auto, unique

g_kline_limit_len = 150


# app
@unique
class app_status(Enum):
    stop      = auto()
    error     = auto()
    sigcalc   = auto()
    trading   = auto()
    statement = auto()


# normal
@unique
class ekline(Enum):
    time   = auto()     # 开盘时间
    open   = auto()     # 开盘价
    high   = auto()     # 最高价
    low    = auto()     # 最低价
    close  = auto()     # 收盘价
    volume = auto()     # 成交量
    quote  = auto()     # 成交额
    trades = auto()     # 成交笔数
    

@unique
class eind(Enum):
    boll = 1
    rsi  = 2
    kdj  = 3
    td   = 4
    

# trade & order
@unique
class order_side(Enum):
    INV  = 0
    BUY  = 1
    SELL = -1


@unique
class order_type(Enum):
    LIMIT       = auto() # 限价单
    MARKET      = auto() # 市价单
    STOP        = auto() # 止损限价单
    TAKE_PROFIT = auto() # 止盈限价单
    

@unique
class order_status(Enum):
    # custom
    INIT                = auto() # 初始化
    MODIFY              = auto() # 修改订单
    
    # system
    NEW                 = auto() # 新建订单
    FILLED              = auto() # 全部成交
    EXPIRED             = auto() # 订单过期(根据timeInForce参数规则)
    CANCELED            = auto() # 已撤销
    REJECTED            = auto() # 订单被拒绝
    PARTIALLY_FILLED    = auto() # 部分成交
    EXPIRED_IN_MATCH    = auto() # 订单被STP过期
    

if __name__ == '__main__':
    print(ekline.idx)
