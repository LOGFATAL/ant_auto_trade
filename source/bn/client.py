import os
from binance.um_futures import UMFutures
from binance.error import ClientError, ServerError

from common import logger
from trader import Order


def expections_handler(func: callable) -> callable:
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ClientError as e:
            logger.error(f'{func.__name__}: ClientError {e.status_code}, ecode: {e.error_code}, emsg: {e.error_message}')
        except ServerError as e:
            logger.error(f'{func.__name__}: ServerError {e.status_code}, eargs: {e.args}, emsg: {e.message}')
        except Exception as e:
            logger.error(f'{func.__name__}: OtherError {e}')
    return wrapper


class Client:

    def __init__(self, api_key: str, api_secret: str, **kwargs):
        self.client = UMFutures(api_key, api_secret, **kwargs)


    @expections_handler
    def GetExchangeInfo(self) -> dict:
        res = self.client.exchange_info()
        return res
    

    @expections_handler
    def GetPostionSide(self) -> int:
        """
        {
            "dualSidePosition": true // "true": 双向持仓模式；"false": 单向持仓模式
        }
        """
        res = self.client.get_position_mode()
        return int(res["dualSidePosition"])


    @expections_handler
    def ChangePostionSide(self) -> bool:
        """
        {
            "code": 200,
            "msg": "success"
        }
        """
        res = self.client.change_position_mode(dualSidePosition='false')
        return res['msg'] == 'success'


    @expections_handler
    def ChangeLeverage(self, symbol: str, leverage: int) -> int:
        """
        {
            "leverage": 21,                             // 杠杆倍数
            "maxNotionalValue": "1000000",              // 当前杠杆倍数下允许的最大名义价值
            "symbol": "BTCUSDT"                         // 交易对
        }
        """
        res = self.client.change_leverage(symbol, leverage)
        return int(res['leverage'])
    
    
    @expections_handler
    def CancelOrder(self, order: Order) -> bool:
        res = self.client.cancel_order(order.symbol, origClientOrderId=order.GetNewClientId())
        return len(res)
    

    @expections_handler
    def CancelAllOrders(self, symbol: str) -> dict:
        """
        {
            "code": 200, 
            "msg": "The operation of cancel all open order is done."
        }
        """
        res = self.client.cancel_open_orders(symbol)
        return res
    
    
    @expections_handler
    def GetTradesResult(self, symbol: str, stime: int) -> float:
        """
        [
            {
                "buyer": false,                 // 是否是买方
                "commission": "-0.07819010",    // 手续费
                "commissionAsset": "USDT",      // 手续费计价单位
                "id": 698759,                   // 交易ID
                "maker": false,                 // 是否是挂单方
                "orderId": 25851813,            // 订单编号
                "price": "7819.01",             // 成交价
                "qty": "0.002",                 // 成交量
                "quoteQty": "15.63802",         // 成交额
                "realizedPnl": "-0.91539999",   // 实现盈亏
                "side": "SELL",                 // 买卖方向
                "positionSide": "SHORT",        // 持仓方向
                "symbol": "BTCUSDT",            // 交易对
                "time": 1569514978020           // 时间
            }
        ]
        """
        res = self.client.get_account_trades(symbol, startTime=stime)
        
        tax, profit = 0.0, 0.0
        for info in res:
            tax += float(info['commission'])
            profit += float(info['realizedPnl'])
        
        return profit - tax


    @expections_handler
    def GetUserData(self) -> dict:
        """
        [
            {
                "accountAlias": "SgsR",                 // 账户唯一识别码
                "asset": "USDT",                        // 资产
                "balance": "122607.35137903",           // 总余额
                "crossWalletBalance": "23.72469206",    // 全仓余额
                "crossUnPnl": "0.00000000"              // 全仓持仓未实现盈亏
                "availableBalance": "23.72469206",      // 下单可用余额
                "maxWithdrawAmount": "23.72469206",     // 最大可转出余额
                "marginAvailable": true,                // 是否可用作联合保证金
                "updateTime": 1617939110373
            }
        ]
        """
        res = self.client.balance()
        
        for elem in res:
            if elem['asset'] != 'USDT':
                continue
            
            return elem


    @expections_handler
    def NewOrder(self, order: Order) -> dict:
        """
        {
            "clientOrderId": "testOrder",       // 用户自定义的订单号
            "cumQty": "0",
            "cumQuote": "0",                    // 成交金额
            "executedQty": "0",                 // 成交量
            "orderId": 22542179,                // 系统订单号
            "avgPrice": "0.00000",              // 平均成交价
            "origQty": "10",                    // 原始委托数量
            "price": "0",                       // 委托价格
            "reduceOnly": false,                // 仅减仓
            "side": "SELL",                     // 买卖方向
            "positionSide": "SHORT",            // 持仓方向
            "status": "NEW",                    // 订单状态
            "stopPrice": "0",                   // 触发价，对`TRAILING_STOP_MARKET`无效
            "closePosition": false,             // 是否条件全平仓
            "symbol": "BTCUSDT",                // 交易对
            "timeInForce": "GTD",               // 有效方法
            "type": "TRAILING_STOP_MARKET",     // 订单类型
            "origType": "TRAILING_STOP_MARKET", // 触发前订单类型
            "activatePrice": "9020",            // 跟踪止损激活价格, 仅`TRAILING_STOP_MARKET` 订单返回此字段
            "priceRate": "0.3",                 // 跟踪止损回调比例, 仅`TRAILING_STOP_MARKET` 订单返回此字段
            "updateTime": 1566818724722,        // 更新时间
            "workingType": "CONTRACT_PRICE",    // 条件价格触发类型
            "priceProtect": false,              // 是否开启条件单触发保护
            "priceMatch": "NONE",               // 盘口价格下单模式
            "selfTradePreventionMode": "NONE",  // 订单自成交保护模式
            "goodTillDate": 1693207680000       // 订单TIF为GTD时的自动取消时间
        }
        """
        res = self.client.new_order(order.symbol, order.side.name, order.type.name, **order.info)
        return res
    
    
    @expections_handler
    def ModifyOrder(self, order: Order) -> dict:
        res = self.client.modify_order(order.symbol, order.side.name, order.GetQuantity(), order.GetPrice(), order.id)
        return res
    
    
    @expections_handler
    def QueryOrder(self, order: Order) -> dict:
        res = self.client.query_order(order.symbol, order.id)
        return res
    
    
    @expections_handler
    def GetKlines(self, symbol: str, itv: str, **kwargs) -> list:
        res = self.client.klines(symbol, itv, limit=kwargs['limit'])

        # close time useless  delete it
        res_list = [k[:6] + k[7:9] for k in res]
        for i in range(len(res_list)):
            res_list[i] = [val if isinstance(val, int) else float(val) for val in res_list[i]]

        return res_list


if __name__ == '__main__':
    exch = Client()
