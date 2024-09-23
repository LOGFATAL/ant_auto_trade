# from binance.um_futures import UMFutures

# client = UMFutures("njaxw8sciWt08ntO6eLpMyyv131zlR6V0EDLq3NxSvKjEehycTwTilTZSAQcCIRt",
#                    "vul25cUe8HVZbUHjmosD25VhfxAkfRBGGaAV0yoFblvFo0j19AXpJeTOQ2vErM5U")
# res = client.get_all_orders(symbol='DOGEUSDT', startTime=1726898400000)
# print(res)

from datetime import datetime, timedelta
now = datetime.now()
type(now)

# Monday is 0, Sunday is 6
current_day = now.weekday()

now_1200 = datetime.combine(now, datetime.min.time())
sun_830 = now_1200 + timedelta(days=(6 - current_day), hours=10, minutes=30)
mon_830 = sun_830 + timedelta(days=1)

now = now + timedelta(days=6)
print(sun_830, mon_830)