import os

from common import logger

from account import User
from exchange import Client
from config import UserConfig, MixSigConfig

class App:
    
    def __init__(self) -> None:
        self.user: User = None
        self.client: Client = None
        
    def Init(self) -> None:
        api_key: str = os.getenv('API_KEY')
        api_secret: str = os.getenv('API_SECRET')
        self.user = User(api_key, api_secret)
        
        kwargs: dict = {}
        if os.getenv("TEST_MODE"): kwargs["base_url"] = os.getenv("TEST_URL")
        self.client = Client(api_key, api_secret, **kwargs)
    
    def Run(self) -> None:
        logger.info(f'============Ant Auto Trade Started!!!============')
        
        while True:
            self.client.InitUser()
            