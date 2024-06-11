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
# client = UMFutures("jjHh4mWwbNPh2HYV3ghJfE5di7P8PSCZeryv7jZwunynoeGHqF2nuiwsmFsCnoqh",
#                    "rR7STuEGUQi7rEUxfGO7SOaUXqbCn8ev10cLLL1EnfWDEg3CIzUoUcNAqZCuCFgb")
# client = UMFutures(base_url="https://testnet.binancefuture.com")
# res = client.balance()
# res = client.klines('DOGEUSDT', '1d', limit=10)

# res = client.new_order_test(symbol='DOGEUSDT', side='BUY', type='MARKET', quantity=40)
# @expections_handler
# def Query() -> dict:
#     res = client.query_order(symbol='DOGEUSDT', orderId=123456789)
#     if len(res) == 0:
#         return {}
    
#     return res

# res = Query()
# print(res)

info = {}
info['quantity'] = 0.01
info['newClientOrderId'] = 1
res = client.new_order('BTCUSDT', 'SELL', 'MARKET', **info)
print(res)
print('-----------------------------------')

res = client.query_order(symbol='BTCUSDT', origClientOrderId=1)
print(res)
print('-----------------------------------')

info['newClientOrderId'] = 2
res = client.new_order('BTCUSDT', 'SELL', 'MARKET', **info)
print(res)
print('-----------------------------------')

res = client.query_order(symbol='BTCUSDT', origClientOrderId=2)
print(res)
print('-----------------------------------')

res = client.query_order(symbol='BTCUSDT', origClientOrderId=1)
print(res)
print('-----------------------------------')

res = client.get_all_orders('BTCUSDT')
print(res)