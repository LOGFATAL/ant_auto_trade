from common import logger


class UserBase:
    
    def __init__(self, cfg: dict) -> None:
        self.active: bool = False
        
        self.uid: int = cfg['uid']
        self.api_key: str = cfg['api_key']
        self.api_secret: str = cfg['api_secret']

        # data
        self._alias:str = ''
        self._balance: float = 0.0
        self._available_balance: float = 0.0
        
    def SetData(self, data: dict) -> None:
        self.active = True
        
        self._alias = data['alias']
        self._balance = data['balance']
        self._available_balance = data['available_balance']
        
    @property
    def alias(self) -> str:
        return self._alias
    
    @property
    def balance(self) -> float:
        return self._balance
    
    @property
    def available_balance(self) -> float:
        return self._available_balance