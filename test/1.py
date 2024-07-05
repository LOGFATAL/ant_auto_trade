import pandas as pd

res = {'Alice': 25, 'Bob': 30, 'Charlie': 35}

df = pd.DataFrame(res, index=[0])

print(df)
