from .user import User
from common import utils

class UserManager:
    
    def __init__(self) -> None:
        self.user_dict: dict[int, User] = {}
        
        config: dict = utils.GetConfigPath('user')
        for uid in config: