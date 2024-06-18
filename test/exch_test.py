import os
from binance.um_futures import UMFutures
from binance.error import ClientError, ServerError


def expections_handler(func: callable) -> callable:
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ClientError as e:
            print(f'{func.__name__}: ClientError {e.status_code}, ecode: {e.error_code}, emsg: {e.error_message}')
        except ServerError as e:
            print(f'{func.__name__}: ServerError {e.status_code}, eargs: {e.args}, emsg: {e.message}')
        except Exception as e:
            print(f'{func.__name__}: OtherError {e}')
    return wrapper

# proxy_host = '127.0.0.1'
# proxy_port = '9870'
# os.environ['HTTP_PROXY'] = f'http://{proxy_host}:{proxy_port}'
# os.environ['HTTPS_PROXY'] = f'http://{proxy_host}:{proxy_port}'

client = UMFutures("5501eff1e40d90d04c1d9ee3131c0fa155dec60fc03f1d89283693dd3811dee9",
                   "06a18b56141ca6e81bc3a8a4075a8d8cc9bbd2f29f7a631ae276bd430ad5acbc",
                   base_url="https://testnet.binancefuture.com")
# client = UMFutures("WVHILbXAjuoRerXozFVoiQ7cjMZTiltUtGyO0BOMUR77qbfKwWiNUASLZwCfHbKi",
#                    "PKpwia5Sp10LkSFVtsQbH5dKgQCfwgNsVyFPvBXMGWDjqbA62aZr8DKTHlJGaFsR")
# client = UMFutures(base_url="https://testnet.binancefuture.com")
# res = client.balance()
# res = client.klines('DOGEUSDT', '1d', limit=10)
import time
a = int(time.time()) * 1000
# res = client.get_account_trades('ETHUSDT', startTime=1718634740477)
res = client.get_account_trades('ETHUSDT', fromId=128062278)
a = 1
1718635915000
1718634740477
# @expections_handler
# def Query() -> dict:
#     res = client.query_order(symbol='DOGEUSDT', orderId=123456789)
#     if len(res) == 0:
#         return {}
    
#     return res

# res = Query()
# print(res)
# res = client.cancel_open_orders('BTCUSDT')
# print(res)
# info = {}
# info['price'] = 70000
# info['quantity'] = 0.075675
# info['timeInForce'] = 'GTC'
# info['newClientOrderId'] = 1
# res = client.new_order('BTCUSDT', 'SELL', 'LIMIT', **info)
# print(res)
# print('-----------------------------------')

# res = client.query_order(symbol='BTCUSDT', origClientOrderId=1)
# # res = client.exchange_info()
# print(res)
# print('-----------------------------------')

# info = {}
# info['quantity'] = 0.019
# info['price'] = 68400
# info['stopPrice'] = 68400
# info['timeInForce'] = 'GTC'
# info['newClientOrderId'] = 3
# res = client.new_order('BTCUSDT', 'BUY', 'STOP', **info)
# print(res)
# print('-----------------------------------')

# res = client.change_position_mode(dualSidePosition='false')
# print(res)
# print('-----------------------------------')


# info = {}
# info['quantity'] = 36
# info['newClientOrderId'] = 1
# res = client.new_order('DOGEUSDT', 'SELL', 'MARKET', **info)
# print(res)
# print('-----------------------------------')

res = client.query_order(symbol='DOGEUSDT', origClientOrderId=1)
print(res)
print('-----------------------------------')

# res = client.query_order(symbol='BTCUSDT', origClientOrderId=3)
# print(res)
# print('-----------------------------------')

# res = client.get_account_trades('DOGEUSDT')
# print(res)

# res = client.get_position_risk(symbol='BTCUSDT')
# print(res)