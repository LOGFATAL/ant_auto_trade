from .ind_base import *
from config import MixSigConfig
from common.defines import eind

CfgType = MixSigConfig.MixSigClass.IndClass


class IndCalc:
    
    def __init__(self, lv: int, cfg: list[CfgType]) -> None:
        self.lv: int = lv
        self.ind_dict: dict[int, IndBase] = {}
        
        for elem in cfg:
            if elem.name == eind.td.name:
                self.ind_dict[elem.id] = IndTd(elem.name, {})
            elif elem.name == eind.rsi.name:
                self.ind_dict[elem.id] = IndRsi(elem.name, {'len': elem.arg, 'std': 2})
            elif elem.name == eind.kdj.name:
                self.ind_dict[elem.id] = IndKdj(elem.name, {'len': elem.arg, 'up' : 70, 'low': 30})
            elif elem.name == eind.boll.name:
                self.ind_dict[elem.id] = IndBbands(elem.name, {'len': elem.arg, 'sig': 2, 'up' : 80, 'low': 20})
                
    def Calc(self, df_list: list) -> tuple[int, int]:
        sig_dict: dict[int, int] = {}
        for key, elem in self.ind_dict.items():
            sig_dict[key] = elem.Run(df_list)
            
        bullish = abs(sum(val for val in sig_dict.values() if val > 0))
        bearish = abs(sum(val for val in sig_dict.values() if val < 0))
        if bullish == bearish: return 0, 0
        
        level, signal = (bullish, 1) if bullish > bearish else (bearish, -1)
        level = int(2 * level - 4)
        if level < 1: return 0, 0
        
        return level, signal
            
        