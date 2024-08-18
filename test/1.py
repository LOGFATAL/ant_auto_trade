import os

print(os.getcwd())

def extract_traceback(filename):
    with open(filename, 'r') as file:
        lines = file.readlines()
    
    # 查找包含 'Traceback' 的行
    traceback_start = None
    for i, line in enumerate(lines[::-1]):
        if 'Traceback' in line:
            traceback_start = i
            break
    
    traceback_start = abs(traceback_start - len(lines) + 1)
    # 如果找到了 'Traceback' 字符串，则提取其内容及后续内容
    if traceback_start is not None:
        traceback_content = ''.join(lines[traceback_start:])
        return traceback_content
    else:
        return "No 'Traceback' found in the file."

# 使用函数提取并打印结果
filename = 'output.log'
traceback_info = extract_traceback(filename)
print(traceback_info)
