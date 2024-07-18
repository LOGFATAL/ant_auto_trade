import os
import re
import math
import enum
from decimal import Decimal

from common import Singleton
from common.defines import correct_type as ct
from config.cfg_mix_sig import MixSigConfig


@enum.unique
class ftype(enum.Enum):
    LOT_SIZE            = enum.auto() # 数量限制
    MIN_NOTIONAL        = enum.auto() # 最小名义价值
    PRICE_FILTER        = enum.auto() # 价格限制
    PERCENT_PRICE       = enum.auto() # 价格比限制
    MAX_NUM_ORDERS      = enum.auto() # 最多订单数限制
    MARKET_LOT_SIZE     = enum.auto() # 市价订单数量限制
    MAX_NUM_ALGO_ORDERS = enum.auto() # 最多条件订单数限制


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


class Filter(metaclass=Singleton):
    
    def __init__(self, filter_list: list) -> None:
        self.filters: dict = { info['filterType']: info for info in filter_list }
        
        rules: list[str] = MixSigConfig().correct_rules.split(',')
        self.corr_rules: dict = { idx: rule for idx, rule in enumerate(rules) }
    
        
    def GetNotionalInfo(self) -> float:
        """
        {
            "filterType": "MIN_NOTIONAL",  // 最小名义价值
            "notional": "5.0", 
        }
        """
        info = self.filters.get(ftype.MIN_NOTIONAL.name)
        return info['notional']
    
    
    def GetLotInfo(self, is_market: bool = False) -> tuple[str, str, str]:
        """
        {
            "filterType": "LOT_SIZE",       // 数量限制  或者是MARKET_LOT_SIZE
            "maxQty": "10000000",           // 数量上限, 最大数量
            "minQty": "1",                  // 数量下限, 最小数量
            "stepSize": "1"                 // 订单最小数量间隔
        }
        """
        info = self.filters.get(ftype.MARKET_LOT_SIZE.name if is_market else ftype.LOT_SIZE.name)
        return info['stepSize'], info['minQty'], info['maxQty']
    
    
    def GetPriceInfo(self) -> tuple[str, str, str]:
        """
        {
            "filterType": "PRICE_FILTER",   // 价格限制
            "maxPrice": "300",              // 价格上限, 最大价格
            "minPrice": "0.0001",           // 价格下限, 最小价格
            "tickSize": "0.0001"            // 订单最小价格间隔
        }
        """
        info = self.filters.get(ftype.PRICE_FILTER.name)
        return info['tickSize'], info['minPrice'], info['maxPrice']
    
    
    @classmethod
    def _Calc(cls, val: float, step: str, min_n: str, max_n: str) -> float:
        val = Decimal(val)
        step, min_n, max_n = int(step[1::].find("1")), Decimal(min_n), Decimal(max_n)
        
        val = RoundUp(val, step)
        return float(Clamp(val, min_n, max_n))
    
    
    def CalcPrice(self, price: float, sig: int, corr_type: ct = ct.IP) -> float:
        step, min_prc, max_prc = self.GetPriceInfo()
        calc_price = self._Calc(price, step, min_prc, max_prc)
        
        if corr_type == ct.IP:
            return calc_price
        
        match = re.match(r'(前|后)(\d+)', self.corr_rules[corr_type.value])
        if not match: return calc_price

        side, corr_coef = match.groups()
        corr_coef = int(corr_coef[0])
        dcount = int(step[1::].find("1"))
        
        cmp_price = int(price * (10 ** dcount))
        temp_price = cmp_price // 10 * 10
        
        side = 1 if side == '前' else -1
        sig = sig if corr_type != ct.AP else -sig
        side = side if corr_type == ct.SP else -side
        if sig == 1:
            if side == 1:
                temp_price += corr_coef
                temp_price -= 10 if temp_price > cmp_price else 0
            elif side == -1:
                temp_price += 10 + corr_coef
                temp_price -= 10 if temp_price - 10 > cmp_price else 0
        else:
            if side == 1:
                temp_price += 10 - corr_coef
                temp_price += 10 if temp_price < cmp_price else 0
            elif side == -1:
                temp_price -= corr_coef
                temp_price += 10 if temp_price + 10 < cmp_price else 0

        return temp_price / (10.0 ** dcount)
        
        
    def CalcQuantity(self, quantity: float, is_market: bool = False) -> float:
        step, min_qty, max_qty = self.GetLotInfo(is_market)
        return self._Calc(quantity, step, min_qty, max_qty)