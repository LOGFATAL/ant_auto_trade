from .cfg_base import *


class MixSigConfig(BaseConfig):
    def __init__(self):
        super().__init__('MixSig.xml')
        self.Load()
    def Load(self):
        cfg = self.GetConfigData()
        self.item_info_dict.clear()
        self.itv: str = GetVal(cfg.get('@itv'))
        self.ins_flag: int = GetVal(cfg.get('@ins_flag'))
        self.ins_rate: float = GetVal(cfg.get('@ins_rate'))
        self.ins_offset: float = GetVal(cfg.get('@ins_offset'))
        self.lose_delay: int = GetVal(cfg.get('@lose_delay'))
        self.correct_rules: str = GetVal(cfg.get('@correct_rules'))
        self.item_info_dict = GenerateClass(self.MixSigClass, cfg.get('MixSig', []))

    class MixSigClass:        
        def __init__(self, cfg: dict):
            self.id: int = GetVal(cfg.get('@id'))
            self.lv: int = GetVal(cfg.get('@lv'))
            self.sid: int = GetVal(cfg.get('@sid'))
            self.offset: float = GetVal(cfg.get('@offset'))
            self.profit: float = GetVal(cfg.get('@profit'))
            self.stop: float = GetVal(cfg.get('@stop'))
            self.prot_stop: float = GetVal(cfg.get('@prot_stop'))
            self.ind_cls: dict[int, MixSigConfig.MixSigClass.IndClass] = GenerateClass(self.IndClass, cfg.get('Ind', []))

        class IndClass:                
            def __init__(self, cfg: dict):
                self.id: int = GetVal(cfg.get('@id'))
                self.name: str = GetVal(cfg.get('@name'))
                self.arg: int = GetVal(cfg.get('@arg'))
                self.up: int = GetVal(cfg.get('@up'))
                self.dn: int = GetVal(cfg.get('@dn'))