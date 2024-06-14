from .ind_base import *
from config import MixSigConfig
from common.defines import eind

CfgType = MixSigConfig.MixSigClass.IndClass


class IndCalc:
    
    def __init__(self, lv: int, cfg: dict[int,CfgType]) -> None:
        self.lv: int = lv
        self.ind_dict: dict[int, IndBase] = {}
        
        for elem in cfg.values():
            if elem.name == eind.td.name:
                self.ind_dict[elem.name] = IndTd({})
            elif elem.name == eind.rsi.name:
                self.ind_dict[elem.name] = IndBbands({'len': elem.arg, 'std': 2})
            elif elem.name == eind.kdj.name:
                self.ind_dict[elem.name] = IndRsi({'len': elem.arg, 'up' : 70, 'low': 30})
            elif elem.name == eind.boll.name:
                self.ind_dict[elem.name] = IndKdj({'len': elem.arg, 'sig': 2, 'up' : 80, 'low': 20})
                
    def Calc(self, df_list: list) -> tuple[int, int]:
        sig_dict: dict[int, int] = {}
        for key, elem in self.ind_dict.items():
            sig_dict[key] = elem.Run(df_list)

        if eind.td not in sig_dict:
            return 0, 0
        
        bullish = abs(sum(val for val in sig_dict.values() if val > 0))
        bearish = abs(sum(val for val in sig_dict.values() if val < 0))
        if bullish == bearish: return 0, 0
        
        level, signal = (bullish, 1) if bullish > bearish else (bearish, -1)
        if level < 3: return 0, 0
        
        level = int(level - 2)
        return level, signal
            
        