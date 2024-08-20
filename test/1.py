import pandas as pd

# 假设 df 是一个已有的 DataFrame
df = pd.DataFrame({
    'A': [1, 2, 3],
    'B': [4, 5, 6]
})

# 清空 DataFrame
df.drop(df.index, inplace=True)
df.loc[0] = [1, 2]
print(df)
