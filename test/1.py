from enum import Enum

# 定义一个枚举类型
class Numbers(Enum):
    ONE = 1
    TWO = 2
    THREE = 3

# 要判断的数
number_to_check = 2

# 判断数是否在枚举中
if number_to_check in Numbers.value:
    print(f"{number_to_check} 在枚举中")
else:
    print(f"{number_to_check} 不在枚举中")
