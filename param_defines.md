订单种类 (orderTypes, type):
    LIMIT 限价单
    MARKET 市价单
    STOP 止损限价单
    STOP_MARKET 止损市价单
    TAKE_PROFIT 止盈限价单
    TAKE_PROFIT_MARKET 止盈市价单
    TRAILING_STOP_MARKET 跟踪止损单

订单状态 (status):
    NEW 新建订单
    PARTIALLY_FILLED 部分成交
    FILLED 全部成交
    CANCELED 已撤销
    REJECTED 订单被拒绝
    EXPIRED 订单过期(根据timeInForce参数规则)
    EXPIRED_IN_MATCH 订单被STP过期

有效方式 (timeInForce):
    "GTC", // 成交为止, 一直有效
    "IOC", // 无法立即成交(吃单)的部分就撤销
    "FOK", // 无法全部立即成交就撤销
    "GTX" // 无法成为挂单方就撤销