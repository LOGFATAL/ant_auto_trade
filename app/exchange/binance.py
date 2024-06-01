from account import User
from common import logger

from .client import Client


class Binance:

    def __init__(self, user_list: list[User]) -> None:
        self.clients: dict[int, Client] = {}

        for user in user_list:
            self.clients[user.uid] = Client(user)
            
    def GetClient(self, uid: int) -> Client:
        if uid not in self.clients:
            logger.error(f'Error uid {uid} not found')
            return None
        
        return self.clients[uid]
    
    def GetUserData(self, uid: int) -> dict:
        client = self.GetClient(uid)
        if client is None: return None
        
        res = self.clients[uid].GetUserData()
        
    def GetKlines(self, uid: int) -> list:
        client = self.GetClient(uid)
        if client is None: return None
        
        res = self.clients[uid].GetKlines()