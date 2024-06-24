import pandas as pd

# 创建DataFrame，假设数据已经从CSV或其他格式导入
data = {
    'idx': [0, 1, 2, 3],
    'time': [1609430400000, 1609430460000, 1609430520000, 1609430580000],
    'open': [0.00463, 0.004627, 0.004618, 0.00462],
    'high': [0.004633, 0.004627, 0.004623, 0.00462],
    'low': [0.004623, 0.004617, 0.004617, 0.004616],
    'close': [0.004624, 0.004617, 0.00462, 0.004616],
    'volume': [1186226.0, 2283524.0, 622120.0, 435658.0]
}

df = pd.DataFrame(data)

# 将时间戳转换为datetime格式
df['time'] = pd.to_datetime(df['time'], unit='ms')

# 设置时间为索引以便重采样
df.set_index('time', inplace=True)

# 定义如何聚合数据
ohlc_dict = {
    'open': 'first',
    'high': 'max',
    'low': 'min',
    'close': 'last',
    'volume': 'sum'
}

# 重采样为10分钟K线数据
df_10m = df.resample('10T').apply(ohlc_dict).dropna()

# 重置索引并将时间转换回毫秒级时间戳
df_10m.reset_index(inplace=True)
df_10m['time'] = df_10m['time'].astype('int64') // 10**6

print(df_10m)
