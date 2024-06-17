import os
import re
import json
from collections import ChainMap

import xmltodict

g_path = r'F:\PUG\GAC\ant_auto_trade\configs'

# 基础类型判断
def BasicTypeCheck(data):
    if isinstance(data, list):
        data = data[0]

    if not isinstance(data, dict):
        return 0

    for v in data.values():
        if isinstance(v, dict):
            if not BasicTypeCheck(v):
                return 0
        elif isinstance(v, (list, set, tuple)):
            return 0
        elif not isinstance(v, (int, float, str, bool)):
            return 0
    return len(set(data.keys()))


def GetTypeStr(value):
    if bool(re.match(r'^[+\-]?\d+$', value)):
        type_str = 'int'
    elif bool(re.match(r'^[+\-]?\d*\.\d+$', value)):
        type_str = 'float'
    else:
        type_str = 'str'

    return type_str


# 递归函数，用于生成类的定义
def Generate(name, class_name, data, depth):
    temp_data = {}
    class_string = ''
    base_intent = ' ' * 4 * depth
    member_intent = base_intent + (' ' * 4)
    if depth == 1:
        class_string += f"from .cfg_base import *\n\n\n"
        class_string += f"class {name}(BaseConfig):"
        class_string += f"\n{base_intent}def __init__(self):"
        class_string += f"\n{base_intent * 2}super().__init__('{name.replace('Config', '')}.xml')"

        class_string += f"\n{member_intent}self.Load()"

        class_string += f"\n{base_intent}def Load(self):"
        class_string += f"\n{member_intent}cfg = self.GetConfigData()"
        class_string += f"\n{member_intent}self.item_info_dict.clear()"
    else:
        class_string += f"\n{base_intent}def __init__(self, cfg: dict):"

    for base_key, value in data.items():
        key = base_key.replace('@', '')
        if isinstance(value, list) or '@' not in base_key:
            # 如果对象是obj 展开以并集其所有字段
            if isinstance(value, list): value = dict(ChainMap(*value))

            res_type = BasicTypeCheck(value)
            if res_type == 1:
                class_string += f"\n{member_intent}self.{key}_list: list = GenerateList(cfg.get('{key}', []))"
            elif res_type == 2:
                class_string += f"\n{member_intent}self.{key}_dict: dict = GenerateDict(cfg.get('{key}', []))"
            else:
                member_key = 'item_info_dict' if depth == 1 else f'{key.lower()}_cls: dict[int, {class_name}.{key}Class]'
                class_string += f"\n{member_intent}self.{member_key} = GenerateClass(self.{key}Class, cfg.get('{key}', []))"
                temp_data[key] = value
        else:
            class_string += f"\n{member_intent}self.{key}: {GetTypeStr(value)} = GetVal(cfg.get('{base_key}'))"

    for base_key, value in temp_data.items():
        class_string += f"\n\n{base_intent}class {base_key}Class:"
        class_string += f"{base_intent * 2}{Generate(base_key, f'{name}.{base_key}Class', value, depth + 1)}"

    return class_string


def Parse(file_name: str, target_path: str):
    # 从文件加载 XML 数据并转换为字典
    with open(f'{g_path}/tables/{file_name}.xml', encoding='utf-8') as f:
        data = xmltodict.parse(f.read())

    # 生成类的定义
    data = data[list(data.keys())[0]]
    class_definition = Generate(f"{file_name}Config", '', data, 1)

    # 打印生成的类定义
    print(f'{file_name}.xml解析成功')
    file_name = re.sub(r'([A-Z])', r'_\1', file_name)
    with open(f'{target_path}/cfg{file_name.lower()}.py', 'w') as f:
        f.write(class_definition)


def GetFileList(file_path):
    temp_list = []
    for filename in os.listdir(file_path):
        if os.path.isfile(os.path.join(file_path, filename)):
            temp_list += [filename]

    return temp_list


def Run():
    file = open(f"{g_path}/parse_cfg.json", "r")
    parse_cfg = json.load(file)

    path = parse_cfg['target_path']
    if path == '':
        print("未设置目标路径")
        os.system('pause')

    if parse_cfg['parse_all']:
        parse_list = GetFileList(f'{g_path}/tables')
    else:
        parse_list = parse_cfg['parse_list']

    for name in parse_list:
        if 'xml' not in name:
            print(f'{name}不是xml文件')
            continue

        Parse(name.split('.')[0], path)

    file.close()


if __name__ == '__main__':
    Run()
    # os.system('pause')
