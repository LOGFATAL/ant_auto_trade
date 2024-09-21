import os
import json
import time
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

proxy_host = '127.0.0.1'
proxy_port = '9870'
os.environ['HTTP_PROXY'] = f'http://{proxy_host}:{proxy_port}'
os.environ['HTTPS_PROXY'] = f'http://{proxy_host}:{proxy_port}'

import requests

# 现在所有请求都将使用这个代理
response = requests.get('http://www.youtube.com')
print(response.text)

# client = UMFutures("5501eff1e40d90d04c1d9ee3131c0fa155dec60fc03f1d89283693dd3811dee9",
#                    "06a18b56141ca6e81bc3a8a4075a8d8cc9bbd2f29f7a631ae276bd430ad5acbc",
#                    base_url="https://testnet.binancefuture.com")
# public
client = UMFutures("njaxw8sciWt08ntO6eLpMyyv131zlR6V0EDLq3NxSvKjEehycTwTilTZSAQcCIRt",
                   "vul25cUe8HVZbUHjmosD25VhfxAkfRBGGaAV0yoFblvFo0j19AXpJeTOQ2vErM5U")
# um
# client = UMFutures("WVHILbXAjuoRerXozFVoiQ7cjMZTiltUtGyO0BOMUR77qbfKwWiNUASLZwCfHbKi",
#                    "PKpwia5Sp10LkSFVtsQbH5dKgQCfwgNsVyFPvBXMGWDjqbA62aZr8DKTHlJGaFsR")
# client = UMFutures(base_url="https://testnet.binancefuture.com")
# res = client.balance()
# res = client.klines('DOGEUSDT', '1d', limit=10)
# a = int(time.time()) * 1000
# res = client.get_account_trades('ETHUSDT', startTime=1718634740477)
# res = client.get_account_trades('ETHUSDT', fromId=128062278)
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
# res = client.exchange_info()
# file_path = 'data.json'
# with open(file_path, 'w') as f:
#     json.dump(res, f)


# res = client.query_order(symbol='ETHUSDT', origClientOrderId=2)
res = client.get_all_orders(symbol='DOGEUSDT', startTime=1726898400000)
# # res = client.exchange_info()
# print(res)
# print('-----------------------------------')
# info = {}
# info['quantity'] = 0.241
# info['newClientOrderId'] = 1
# res = client.new_order('ETHUSDT', 'BUY', 'MARKET', **info)
# print(res)
# print('-----------------------------------')

# time.sleep(5)

# info = {}
# info['quantity'] = 0.441
# info['reduceOnly'] = 'true'
# info['newClientOrderId'] = 2
# res = client.new_order('ETHUSDT', 'SELL', 'MARKET', **info)
# print(res)
# print('-----------------------------------')


# # info = {}
# # info['quantity'] = 9999
# # info['price'] = 3550.31
# # info['reduceOnly'] = 'true'
# # info['stopPrice'] = 3550.31
# # info['timeInForce'] = 'GTC'
# # info['newClientOrderId'] = 4
# # res = client.new_order('ETHUSDT', 'SELL', 'STOP', **info)
# # print(res)
# # print('-----------------------------------')

# # res = client.change_position_mode(dualSidePosition='false')
# # print(res)
# # print('-----------------------------------')


# while True:
#     res = client.query_order(symbol='ETHUSDT', origClientOrderId=4)
#     print(res)
#     print('-----------------------------------')

#     time.sleep(1)

# res = client.query_order(symbol='BTCUSDT', origClientOrderId=3)
# print(res)
# print('-----------------------------------')

# res = client.get_account_trades('DOGEUSDT')
# print(res)

# res = client.get_position_risk(symbol='BTCUSDT')
# print(res)
a = 1