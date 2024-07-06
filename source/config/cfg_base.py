import os
import re

import xmltodict

from common.logger import logger
from common.utils import GetConfigPath
from common.singleton import Singleton


def GetVal(val: str):
    if val is None: val = ''
    
    if bool(re.match(r'^[\+\-]?\d+$', val)):
        return int(val)
    elif bool(re.match(r'^[\+\-]?\d*\.\d+$', val)):
        return float(val)
    else:
        return val


def GenerateList(cfg_data):
    temp_list = []
    if isinstance(cfg_data, dict):
        for elem in cfg_data.values():
            elem = GetVal(elem)
            temp_list.append(elem)
    else:
        for elem in cfg_data:
            elem = GetVal(list(elem.values())[0])
            temp_list.append(elem)

    return temp_list


def GenerateDict(cfg_data):
    temp_dict = {}
    if isinstance(cfg_data, dict):
        for elem in cfg_data:
            elem = GetVal(elem)
            temp_dict[elem] = cfg_data[elem]
    else:
        for elem in cfg_data:
            key1 = list(elem.keys())[0]
            key2 = list(elem.keys())[1]
            temp_dict[GetVal(elem[key1])] = GetVal(elem[key2])

    return temp_dict


def GenerateClass(class_instance, cfg_data):
    temp_dict = {}
    temp_list = [cfg_data] if isinstance(cfg_data, dict) else cfg_data
    for elem in temp_list:
        temp_instance = class_instance(elem)
        temp_dict[temp_instance.id] = temp_instance

    return temp_dict


class BaseConfig(metaclass=Singleton):

    def __init__(self, name: str):
        self.name = name
        self.item_info_dict = {}

        self.cfg_path = GetConfigPath(name)
        self.modify_time = os.path.getmtime(self.cfg_path)
        logger.debug(f'Load Config {name}')

    def GetConfigData(self) -> dict:
        data = xmltodict.parse(open(self.cfg_path, 'r', encoding='utf-8').read())
        return data[list(data.keys())[0]]
    def Load(self):
        ...

    def ReLoad(self):
        logger.debug(f'Reload Config {self.cfg_path}')
        self.Load()

    def GetItemDict(self):
        return self.item_info_dict

    def GetItemInfo(self, idx: int):
        if idx not in self.item_info_dict:
            return None

        return self.item_info_dict[idx]
    def EventOnModify(self):
        modified_time = os.path.getmtime(self.cfg_path)
        if modified_time <= self.modify_time: return

        self.modify_time = modified_time
        self.ReLoad()
