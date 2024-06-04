from enum import Enum, auto, unique

g_kline_limit_len = 100
@unique
class ekline(Enum):
    idx    = auto()
    time   = auto()
    open   = auto()
    high   = auto()
    low    = auto()
    close  = auto()
    volume = auto()

@unique
class estate(Enum):
    stop    = auto()
    waiting = auto()
    trading = auto()
    

@unique
class eind(Enum):
    boll = 1
    rsi  = 2
    kdj  = 3
    td   = 4
    

if __name__ == '__main__':
    print(ekline.idx)
