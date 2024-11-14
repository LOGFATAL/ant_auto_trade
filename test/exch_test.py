sig = 1
cur_price = 90 * sig
avg_price = 100 * sig
if cur_price < avg_price:
    print('return')

sig = -1
cur_price = 110 * sig
avg_price = 100 * sig
if cur_price < avg_price:
    print('return')