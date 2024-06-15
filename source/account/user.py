from common import logger


class User:
    def __init__(self, api_key: str, api_secret: str) -> None:
        self.active: bool = False
        
        self.api_key: str = api_key
        self.api_secret: str = api_secret

        # data
        self.alias: str = ''
        self.balance: float = 0.0
        self.available_balance: float = 0.0
        
    def SetData(self, data: dict) -> None:
        if len(data) == 0:
            logger.error(f'user get data error')
            return
        
        self.active = True
        self.alias = data['accountAlias']
        self.balance = float(data['balance'])
        self.available_balance = float(data['availableBalance'])
        