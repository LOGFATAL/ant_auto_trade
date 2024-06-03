import os
from binance.um_futures import UMFutures
from binance.error import ClientError, ServerError

# proxy_host = '127.0.0.1'
# proxy_port = '9870'
# os.environ['HTTP_PROXY'] = f'http://{proxy_host}:{proxy_port}'
# os.environ['HTTPS_PROXY'] = f'http://{proxy_host}:{proxy_port}'

# client = UMFutures("5501eff1e40d90d04c1d9ee3131c0fa155dec60fc03f1d89283693dd3811dee9",
#                    "06a18b56141ca6e81bc3a8a4075a8d8cc9bbd2f29f7a631ae276bd430ad5acbc",
#                    base_url="https://testnet.binancefuture.com")
# client = UMFutures("jjHh4mWwbNPh2HYV3ghJfE5di7P8PSCZeryv7jZwunynoeGHqF2nuiwsmFsCnoqh",
#                    "rR7STuEGUQi7rEUxfGO7SOaUXqbCn8ev10cLLL1EnfWDEg3CIzUoUcNAqZCuCFgb")
client = UMFutures(base_url="https://testnet.binancefuture.com")
# res = client.balance()
res = client.klines('BTCUSDT', '1d', limit=10)



print(res)