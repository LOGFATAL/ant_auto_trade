from .cfg_base import *


class UserConfig(BaseConfig):
    def __init__(self):
        super().__init__('User.xml')
        self.Load()
    def Load(self):
        cfg = self.GetConfigData()
        self.item_info_dict.clear()
        self.item_info_dict = GenerateClass(self.UserClass, cfg.get('User', []))

    class UserClass:        
        def __init__(self, cfg: dict):
            self.id: int = GetVal(cfg.get('@id'))
            self.key: str = GetVal(cfg.get('@key'))
            self.secret: str = GetVal(cfg.get('@secret'))