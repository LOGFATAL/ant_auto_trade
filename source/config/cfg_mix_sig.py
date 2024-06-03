from .cfg_base import *


class MixSigConfig(BaseConfig):
    def __init__(self):
        super().__init__('MixSig.xml')
        self.Load()
    def Load(self):
        cfg = self.GetConfigData()
        self.item_info_dict.clear()
        self.item_info_dict = GenerateClass(self.MixSigClass, cfg.get('MixSig', []))

    class MixSigClass:        
        def __init__(self, cfg: dict):
            self.id: int = GetVal(cfg.get('@id'))
            self.lv: int = GetVal(cfg.get('@lv'))
            self.pos_count: int = GetVal(cfg.get('@pos_count'))
            self.offset: float = GetVal(cfg.get('@offset'))
            self.profit: float = GetVal(cfg.get('@profit'))
            self.ind_cls: dict[int, MixSigConfig.MixSigClass.IndClass] = GenerateClass(self.IndClass, cfg.get('Ind', []))

        class IndClass:                
            def __init__(self, cfg: dict):
                self.id: int = GetVal(cfg.get('@id'))
                self.name: str = GetVal(cfg.get('@name'))
                self.arg: int = GetVal(cfg.get('@arg'))