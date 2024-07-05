import os
import re
import math
import enum
from decimal import Decimal


def Clamp(n, min_n, max_n):
    """
    Clamp n to max and min bounds
    """
    return min(max_n, max(min_n, n))


def RoundUp(n, decimals = 0):
    """
    Round up a given number n to the specified number of decimal places decimals.
    """
    if decimals == -1: decimals = 0
    multiplier = Decimal(10**decimals)
    return Decimal(math.ceil(n * multiplier)) / multiplier


def Calc(val: float, step: str, min_n: str, max_n: str) -> float:
    val = Decimal(val)
    step, min_n, max_n = int(step[1::].find("1")), Decimal(min_n), Decimal(max_n)
    
    val = RoundUp(val, step)
    return float(Clamp(val, min_n, max_n))


eff_price = Calc(0.1213, '0.000010', '0.002440', '30')
            
org_qty = (949.3487 * 0.0175) / eff_price
eff_qty = Calc(org_qty, '1', '1', '30000000')
print(eff_price, eff_qty)
