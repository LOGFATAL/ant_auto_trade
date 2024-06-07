import re
import math
from decimal import Decimal

# 创建 Decimal 对象
# x = Decimal('10.51')
# y = Decimal('3')

# # 进行精确的十进制数值计算
# result = x / y

# print(result)  # 输出为 3.5

# val = '0.00100000'
# num = val[1::].find('1')
# multiplier = Decimal(10**num)
# a = Decimal(math.ceil(result * multiplier)) / multiplier
# print(a)

restr = '^[\.A-Z\:/a-z0-9_-]{1,36}$'
client_id = 'OP_DOGE_202406071414_0'
res = re.match(restr, client_id)
print(res)