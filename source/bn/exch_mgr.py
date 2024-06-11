from common import Singleton

"""
{
    "exchangeFilters": [],
    "rateLimits": [ // API访问的限制
        {
            "interval": "MINUTE", // 按照分钟计算
            "intervalNum": 1, // 按照1分钟计算
            "limit": 2400, // 上限次数
            "rateLimitType": "REQUEST_WEIGHT" // 按照访问权重来计算
        },
        {
            "interval": "MINUTE",
            "intervalNum": 1,
            "limit": 1200,
            "rateLimitType": "ORDERS" // 按照订单数量来计算
        }
    ],
    "serverTime": 1565613908500, // 请忽略。如果需要获取当前系统时间，请查询接口 “GET /fapi/v1/time”
    "assets": [ // 资产信息
        {
            "asset": "BUSD",
            "marginAvailable": true, // 是否可用作保证金
            "autoAssetExchange": 0 // 仅对vip 2-9用户生效
        },
        {
            "asset": "USDT",
            "marginAvailable": true, // 是否可用作保证金
            "autoAssetExchange": 0 // 仅对vip 2-9用户生效
        },
        {
            "asset": "BNB",
            "marginAvailable": false, // 是否可用作保证金
            "autoAssetExchange": null // 仅对vip 2-9用户生效
        }
    ],
}
"""
class SymbolFilter:
    """
    {
        "symbol": "BLZUSDT",  // 交易对
        "pricePrecision": 5,  // 价格小数点位数(仅作为系统精度使用，注意同tickSize 区分）
        "quantityPrecision": 0,  // 数量小数点位数(仅作为系统精度使用，注意同stepSize 区分）
        "filters": [
            {
                "filterType": "PRICE_FILTER", // 价格限制
                "maxPrice": "300", // 价格上限, 最大价格
                "minPrice": "0.0001", // 价格下限, 最小价格
                "tickSize": "0.0001" // 订单最小价格间隔
            },
            {
                "filterType": "LOT_SIZE", // 数量限制
                "maxQty": "10000000", // 数量上限, 最大数量
                "minQty": "1", // 数量下限, 最小数量
                "stepSize": "1" // 订单最小数量间隔
            },
            {
                "filterType": "MARKET_LOT_SIZE", // 市价订单数量限制
                "maxQty": "590119", // 数量上限, 最大数量
                "minQty": "1", // 数量下限, 最小数量
                "stepSize": "1" // 允许的步进值
            },
            {
                "filterType": "MAX_NUM_ORDERS", // 最多订单数限制
                "limit": 200
            },
            {
                "filterType": "MAX_NUM_ALGO_ORDERS", // 最多条件订单数限制
                "limit": 100
            },
            {
                "filterType": "MIN_NOTIONAL",  // 最小名义价值
                "notional": "5.0", 
            }
        ],
    }
    """
    def __init__(self) -> None:
        pass


class ExchangeManager(metaclass=Singleton):
    
    def __init__(self) -> None:
        pass