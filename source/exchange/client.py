import os
from binance.um_futures import UMFutures
from binance.error import ClientError, ServerError

from common import logger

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
        self.client = UMFutures(api_key, api_secret, kwargs)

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
    def GetKlines(self, symbol: str, **kwargs) -> list:
        res = self.client.klines(symbol, kwargs['interval'], startTime=kwargs['stime'], endTime=kwargs['etime'])
        if len(res) == 0: return []

        res_list = [k[:8] for k in res]
        for i in range(len(res_list)):
            res_list[i] = [val if isinstance(val, int) else float(val) for val in res_list[i]]

        return res_list


if __name__ == '__main__':
    exch = Client()
