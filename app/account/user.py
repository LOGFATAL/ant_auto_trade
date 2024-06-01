

class User:
    def __init__(self, cfg: dict) -> None:
        self.uid: int = cfg['uid']
        self.api_key: str = cfg['api_key']
        self.api_secret: str = cfg['api_secret']

        self.balance: float = 0.0

    def SetData(self, data: dict) -> None:
        self.balance = data['balance']
        