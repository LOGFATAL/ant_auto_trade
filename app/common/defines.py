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
    boll = auto()
    rsi = auto()
    kdj = auto()
    td = auto()


if __name__ == '__main__':
    print(ekline.idx)
