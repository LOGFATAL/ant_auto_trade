my_dict = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}

# 获取键值对的迭代器
iterator = iter(my_dict.items())

for key, value in iterator:
    if key == 'b':
        # 返回 'b' 后面的迭代器
        next_item = next(iterator, None)
        if next_item is not None:
            print(next_item[1])  # 输出：('c', 3)
        break
