from enum import Enum, auto, unique


@unique
class ekline(Enum):
    # idx,time,open,high,low,close,volume
    idx = 'idx'
    time = 'time'
    open = 'open'
    high = 'high'
    low = 'low'
    close = 'close'
    volume = 'volume'


@unique
class eind(Enum):
    boll = 1
    rsi = 2
    kdj = 3
    td = 4


if __name__ == '__main__':
    print(ekline.idx)
