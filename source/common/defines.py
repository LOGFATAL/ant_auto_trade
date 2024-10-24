from enum import Enum, auto, unique

g_kline_limit_len = 150


# app
@unique
class app_status(Enum):
    stop      = auto()
    error     = auto()
    suspend   = auto()
    prepare   = auto()
    sigcalc   = auto()
    trading   = auto()
    statement = auto()


# ding talk
@unique
class dt_bot(Enum):
    order       = 1
    report      = 2
    signal      = 3
    public      = 4
    private     = 5
    test1       = 6
    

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
class correct_type(Enum):
    IP = -1
    PP = 0
    AP = 1
    SP = 2
    
    
@unique
class order_side(Enum):
    INV  = 0
    BUY  = 1
    SELL = -1


@unique
class order_type(Enum):
    # system
    LIMIT               = 'LIMIT'               # 限价单
    MARKET              = 'MARKET'              # 市价单
    STOP                = 'STOP'                # 止损限价单
    TAKE_PROFIT         = 'TAKE_PROFIT'         # 止盈限价单
    
    # custom
    RE_MARKET           = 'REE_MARKET'          # 反向市价单
    INS_PROFIT          = 'INS_PROFIT'          # 推保止盈
    PROT_STOP           = 'PROT_STOP'           # 保底止损限价单
    

@unique
class order_class(Enum):
    OPEN                = auto()                # 开仓
    POS                 = auto()                # 持仓
    PROFIT              = auto()                # 止盈
    STOP                = auto()                # 止损
    PROTECT             = auto()                # 保底
    INS                 = auto()                # 推保
    REVESE              = auto()                # 反转
    

@unique
class order_status(Enum):
    # system
    NEW                 = 'NEW'                 # 新建订单
    FILLED              = 'FILLED'              # 全部成交
    EXPIRED             = 'EXPIRED'             # 订单过期(根据timeInForce参数规则)
    CANCELED            = 'CANCELED'            # 已撤销
    REJECTED            = 'REJECTED'            # 订单被拒绝
    PARTIALLY_FILLED    = 'PARTIALLY_FILLED'    # 部分成交
    EXPIRED_IN_MATCH    = 'EXPIRED_IN_MATCH'    # 订单被STP过期
    
    # custom
    INIT                = 'INIT'                # 初始化
    CANCEL              = 'CANCEL'              # 撤销



@unique
class record_col(Enum):
    lv                  = '信号等级'
    tax                 = '手续费用'
    res                 = '输赢结果'
    side                = '多空类型'
    profit              = '盈亏收益'
    balance             = '持有本金'
    leverage            = '杠杆倍率'
    cost_time           = '持仓时间'
    open_time           = '开仓时间'
    stop_time           = '平仓时间'
    stop_type           = '平仓类型'
    open_price          = '开仓价格'
    stop_price          = '平仓价格'
    add_counts          = '补仓次数'
    

if __name__ == '__main__':
    print(order_status('A'))
