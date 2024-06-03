import os

from common import logger
from account import User
from exchange import Client
from order import Order
from config import MixSigConfig
from indicator import IndCalc


class Trader:
    
    def __init__(self, cfg: MixSigConfig.MixSigClass) -> None:
        self.lv: int = 0
        self.order: Order = None
        self.ind_calc: IndCalc = None
        
        self.lv = cfg.lv
        
        
    def Calc(self, df_list: list) -> bool:
        pass


class AntAutoTrade:
    
    def __init__(self) -> None:
        self.user: User = None
        self.client: Client = None
        self.traders: dict[int, Trader] = {}
        
    def Init(self) -> None:
        api_key: str = os.getenv('API_KEY')
        api_secret: str = os.getenv('API_SECRET')
        self.user = User(api_key, api_secret)
        
        kwargs: dict = {}
        if os.getenv("TEST_MODE"): kwargs["base_url"] = os.getenv("TEST_URL")
        self.client = Client(api_key, api_secret, **kwargs)
        
        mix_sig_cfg: dict[int, MixSigConfig.MixSigClass] = MixSigConfig().GetItemDict()
        for cfg in mix_sig_cfg.values():
            self.traders[cfg.lv] = Trader(cfg)