import os
import time

from common import logger
from common import Singleton
from binance.error import ClientError, ServerError


class ErrorHandler(metaclass=Singleton):
    
    def __init__(self, app) -> None:
        from app import AntAutoTrade
        self.app: AntAutoTrade = app
        
        self.err_dict: dict = {}
        self.err_expir: int = int(os.getenv('ERR_EXPIR', 60))
        
        
    def Handle(self, func_name, err, *args) -> None:
        if err is None: return
        
        if isinstance(err, ClientError):
            logger.error(f'{func_name}: ClientError {err.status_code}, ecode: {err.error_code}, emsg: {err.error_message}')
            res = self.HandleClientError(err, *args)
        elif isinstance(err, ServerError):
            logger.error(f'{func_name}: ServerError {err.status_code}, eargs: {err.args}, emsg: {err.message}')
            res = self.HandleServerError(err, *args)
        else:
            logger.error(f'{func_name}: OtherError {err}')
            res = self.HandleOtherError(err, *args)
            
        if res: return
        if hasattr(err, 'error_code'):
            now_time = int(time.time())
            if err.error_code in self.err_dict and now_time - self.err_dict[err.error_code]:
                return
                
            self.err_dict[err.error_code] = int(time.time())
        
        # 推送错误信息
        self.app.pushplat.PushErrorMessage(self.app.trader, err)


    def HandleClientError(self, e: ClientError, *args) -> bool:
        if e.error_code == -2021:
            self.app.trader.ReverseOpenOrder(args[1])
            return True
        elif e.error_code == -1021:
            logger.error(f'known error: {e.error_code}, {e.error_message}')
            return True
        else:
            logger.error(f'Unhandled error: {e.error_code}, {e.error_message}')
            return False
    
    
    def HandleServerError(self, e: ServerError, *args) -> bool:
        return False
    
        
    def HandleOtherError(self, e, *args) -> bool:
        return False
    