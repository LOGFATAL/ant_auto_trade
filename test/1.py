from binance.um_futures import UMFutures

client = UMFutures("njaxw8sciWt08ntO6eLpMyyv131zlR6V0EDLq3NxSvKjEehycTwTilTZSAQcCIRt",
                   "vul25cUe8HVZbUHjmosD25VhfxAkfRBGGaAV0yoFblvFo0j19AXpJeTOQ2vErM5U")
res = client.get_all_orders(symbol='DOGEUSDT', startTime=1726898400000)
print(res)