from .cfg_base import *


class DtBotConfig(BaseConfig):
    def __init__(self):
        super().__init__('DtBot.xml')
        self.Load()
    def Load(self):
        cfg = self.GetConfigData()
        self.item_info_dict.clear()
        self.domain: str = GetVal(cfg.get('@domain'))
        self.item_info_dict = GenerateClass(self.BotClass, cfg.get('Bot', []))

    class BotClass:        
        def __init__(self, cfg: dict):
            self.id: int = GetVal(cfg.get('@id'))
            self.name: str = GetVal(cfg.get('@name'))
            self.secret: str = GetVal(cfg.get('@secret'))
            self.webhook: str = GetVal(cfg.get('@webhook'))